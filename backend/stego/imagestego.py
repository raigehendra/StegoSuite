# import io
# import bcrypt
# import numpy as np
# import pywt
# import cv2
# from fastapi import UploadFile
# from fastapi.responses import StreamingResponse, JSONResponse
# from configuration import image_collection
# from stego.aes_crypto import aes_encrypt

# STEP = 8
# WAVELET = "haar"
# CHANNEL = 0  # 0=Blue, 1=Green, 2=Red (OpenCV is BGR) - embed in one channel only


# def _bytes_to_bits(data: bytes) -> str:
#     return ''.join(format(b, '08b') for b in data)


# async def image_stego(image: UploadFile, message: str, password: str):
#     raw = await image.read()
#     arr = np.frombuffer(raw, dtype=np.uint8)
#     img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)

#     if img is None:
#         return JSONResponse({"error": "Invalid or unsupported image file."}, status_code=400)

#     is_color = img.ndim == 3
#     if is_color:
#         channel = img[:, :, CHANNEL].astype(np.float64)
#     else:
#         channel = img.astype(np.float64)

#     LL, (LH, HL, HH) = pywt.dwt2(channel, WAVELET)

#     # AES-256-GCM encrypt the message BEFORE embedding - a hacker who
#     # extracts the raw bits still can't read the message without the password.
#     encrypted = aes_encrypt(message, password)
#     bits = _bytes_to_bits(encrypted)

#     flat_LL = LL.flatten()
#     if len(bits) > flat_LL.size:
#         max_chars = (flat_LL.size // 8) - 32  # rough: minus AES header/nonce/tag overhead
#         return JSONResponse(
#             {"error": f"Message too long for this image. Max ~{max(max_chars, 0)} characters."},
#             status_code=400,
#         )

#     for i, bit in enumerate(bits):
#         q = round(flat_LL[i] / STEP)
#         want = int(bit)
#         if q % 2 != want:
#             q += 1
#         flat_LL[i] = q * STEP

#     LL_stego = flat_LL.reshape(LL.shape)
#     stego_channel = pywt.idwt2((LL_stego, (LH, HL, HH)), WAVELET)
#     stego_channel = np.clip(stego_channel, 0, 255).astype(np.uint8)
#     # Haar DWT pads odd dimensions internally; idwt2 can return a size
#     # 1px larger than the original. Crop back to match.
#     stego_channel = stego_channel[:channel.shape[0], :channel.shape[1]]

#     if is_color:
#         out = img.copy()
#         out[:, :, CHANNEL] = stego_channel
#     else:
#         out = stego_channel

#     ok, buf = cv2.imencode(".png", out)  # PNG only - lossless, JPEG would destroy the data
#     if not ok:
#         return JSONResponse({"error": "Failed to build stego image."}, status_code=500)

#     # Log metadata + hashed password - never store raw password or message
#     password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
#     image_collection.insert_one({
#         "filename": image.filename,
#         "password_hash": password_hash.decode("utf-8"),
#     })

#     return StreamingResponse(
#         io.BytesIO(buf.tobytes()),
#         media_type="image/png",
#         headers={"Content-Disposition": "attachment; filename=stego_image.png"},
#     )
import io
import hashlib
from datetime import datetime, timezone
import numpy as np
import pywt
import cv2
from fastapi import UploadFile
from fastapi.responses import StreamingResponse, JSONResponse
from configuration import image_collection
from stego import media_store
from stego.history_logger import log_history

DELIM = "#####"
STEP = 8
WAVELET = "haar"
CHANNEL = 0  # 0=Blue, 1=Green, 2=Red (OpenCV is BGR) - embed in one channel only

# Sub-band to embed in. The proposal (Fig 3.1 "Embed In HH/LH - Modify coeff."
# and Fig 3.3, which labels HH as "Embedded Secret / Diagonal detail") embeds
# in the HH (diagonal-detail) sub-band, so this implementation matches that.


def _keystream(password: str, length: int) -> bytes:
    """Deterministic keystream derived from password (SHA256 chain)."""
    out = bytearray()
    block = password.encode("utf-8")
    while len(out) < length:
        block = hashlib.sha256(block).digest()
        out.extend(block)
    return bytes(out[:length])


def _xor(data: bytes, password: str) -> bytes:
    ks = _keystream(password, len(data))
    return bytes(b ^ k for b, k in zip(data, ks))


def _bytes_to_bits(data: bytes) -> str:
    return ''.join(format(b, '08b') for b in data)


async def image_stego(image: UploadFile, message: str, password: str, user_id: str = ""):
    raw = await image.read()
    size = len(raw)
    arr = np.frombuffer(raw, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)

    if img is None:
        log_history(user_id, image.filename, "hide", "image", "failed", size, "Invalid or unsupported image file.")
        return JSONResponse({"error": "Invalid or unsupported image file."}, status_code=400)

    is_color = img.ndim == 3
    if is_color:
        channel = img[:, :, CHANNEL].astype(np.float64)
    else:
        channel = img.astype(np.float64)

    LL, (LH, HL, HH) = pywt.dwt2(channel, WAVELET)

    encrypted = _xor((message + DELIM).encode("utf-8"), password)
    bits = _bytes_to_bits(encrypted)

    # Embed into the HH (diagonal-detail) sub-band, per proposal Fig 3.1/3.3.
    flat_target = HH.flatten()
    if len(bits) > flat_target.size:
        max_chars = flat_target.size // 8
        log_history(user_id, image.filename, "hide", "image", "failed", size, "Message too long for this image.")
        return JSONResponse(
            {"error": f"Message too long for this image. Max ~{max_chars} characters."},
            status_code=400,
        )

    for i, bit in enumerate(bits):
        q = round(flat_target[i] / STEP)
        want = int(bit)
        if q % 2 != want:
            q += 1
        flat_target[i] = q * STEP

    HH_stego = flat_target.reshape(HH.shape)
    stego_channel = pywt.idwt2((LL, (LH, HL, HH_stego)), WAVELET)
    stego_channel = np.clip(stego_channel, 0, 255).astype(np.uint8)
    # Haar DWT pads odd dimensions internally; idwt2 can return a size
    # 1px larger than the original. Crop back to match.
    stego_channel = stego_channel[:channel.shape[0], :channel.shape[1]]

    if is_color:
        out = img.copy()
        out[:, :, CHANNEL] = stego_channel
    else:
        out = stego_channel

    ok, buf = cv2.imencode(".png", out)  # PNG only - lossless, JPEG would destroy the data
    if not ok:
        log_history(user_id, image.filename, "hide", "image", "failed", size, "Failed to build stego image.")
        return JSONResponse({"error": "Failed to build stego image."}, status_code=500)

    stego_bytes = buf.tobytes()

    # Store both cover and stego bytes on disk (content-hashed), and just the
    # hashes/paths in Mongo, so imagedecode.py can later recognize this exact
    # stego file and auto-run the same quality comparison shown on the manual
    # /evaluate/image page - no re-upload needed. Wrapped in try/except: this
    # is a bonus feature, never allowed to block the actual embed/download
    # the user is waiting on.
    try:
        original_hash = hashlib.sha256(raw).hexdigest()
        stego_hash = hashlib.sha256(stego_bytes).hexdigest()
        original_path = media_store.save("images", original_hash, raw, ".png", image.filename)
        stego_path = media_store.save("images", stego_hash, stego_bytes, ".png", "stego_image.png")

        image_collection.insert_one({
            "filename": image.filename,
            "created_at": datetime.now(timezone.utc),
            "width": int(channel.shape[1]),
            "height": int(channel.shape[0]),
            "original_hash": original_hash,
            "stego_hash": stego_hash,
            "original_path": original_path,
            "stego_path": stego_path,
        })
    except Exception:
        pass  # Mongo/disk unavailable, etc. - embedding itself still succeeds.

    log_history(user_id, image.filename, "hide", "image", "success", size)

    return StreamingResponse(
        io.BytesIO(stego_bytes),
        media_type="image/png",
        headers={"Content-Disposition": "attachment; filename=stego_image.png"},
    )