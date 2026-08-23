# import numpy as np
# import pywt
# import cv2
# from fastapi import UploadFile
# from fastapi.responses import JSONResponse
# from stego.aes_crypto import aes_decrypt, parse_header, header_length

# STEP = 8
# WAVELET = "haar"
# CHANNEL = 0  # must match the channel used in imagestego.py


# def _bits_to_bytes(bits: np.ndarray) -> bytes:
#     n_bytes = len(bits) // 8
#     bits = bits[: n_bytes * 8].reshape(n_bytes, 8)
#     weights = (1 << np.arange(7, -1, -1)).astype(np.uint8)
#     return (bits * weights).sum(axis=1).astype(np.uint8).tobytes()


# async def image_decode(image: UploadFile, password: str):
#     raw = await image.read()
#     arr = np.frombuffer(raw, dtype=np.uint8)
#     img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)

#     if img is None:
#         return JSONResponse({"error": "Invalid or unsupported image file."}, status_code=400)

#     if img.ndim == 3:
#         channel = img[:, :, CHANNEL].astype(np.float64)
#     else:
#         channel = img.astype(np.float64)

#     LL, _ = pywt.dwt2(channel, WAVELET)
#     flat_LL = LL.flatten()

#     header_bits_needed = header_length() * 8
#     if flat_LL.size < header_bits_needed:
#         return JSONResponse({"error": "Image too small to contain hidden data."}, status_code=400)

#     # Step 1: read the 4-byte length header (not encrypted, just tells us how
#     # many more bytes of AES payload follow).
#     header_coeffs = flat_LL[:header_bits_needed]
#     header_bits = (np.round(header_coeffs / STEP).astype(np.int64) % 2).astype(np.uint8)
#     header_bytes = _bits_to_bytes(header_bits)

#     try:
#         payload_len = parse_header(header_bytes)
#     except Exception:
#         return JSONResponse(
#             {"error": "No hidden message found - this image has no valid embedded header."},
#             status_code=400,
#         )

#     total_bits_needed = header_bits_needed + payload_len * 8
#     if payload_len <= 0 or total_bits_needed > flat_LL.size:
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this image has no hidden data."},
#             status_code=400,
#         )

#     # Step 2: read the AES payload (nonce + ciphertext + tag).
#     payload_coeffs = flat_LL[header_bits_needed:total_bits_needed]
#     payload_bits = (np.round(payload_coeffs / STEP).astype(np.int64) % 2).astype(np.uint8)
#     payload_bytes = _bits_to_bytes(payload_bits)

#     try:
#         message = aes_decrypt(payload_bytes, password)
#     except Exception:
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this image has no hidden data."},
#             status_code=400,
#         )

#     return JSONResponse({"message": message})

import hashlib
import codecs
import numpy as np
import pywt
import cv2
from fastapi import UploadFile
from fastapi.responses import JSONResponse

from stego.evaluation import align_image_shapes, mse, psnr, rate_image_quality, rate_ssim, ssim
from stego import media_store
from stego.history_logger import log_history

# configuration.py is machine-specific/gitignored - auto-evaluation is a bonus
# feature, so its absence must never break plain decoding.
try:
    from configuration import image_collection, evaluation_collection
except ImportError:
    image_collection = None
    evaluation_collection = None

DELIM = "#####"
STEP = 8
WAVELET = "haar"
CHANNEL = 0  # must match the channel used in imagestego.py
MAX_SEARCH_CHARS = 20000  # safety cap - messages are short, never search millions of coeffs


def _keystream(password: str, length: int) -> bytes:
    out = bytearray()
    block = password.encode("utf-8")
    while len(out) < length:
        block = hashlib.sha256(block).digest()
        out.extend(block)
    return bytes(out[:length])


async def image_decode(image: UploadFile, password: str, user_id: str = ""):
    raw = await image.read()
    size = len(raw)
    arr = np.frombuffer(raw, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)

    if img is None:
        log_history(user_id, image.filename, "extract", "image", "failed", size, "Invalid or unsupported image file.")
        return JSONResponse({"error": "Invalid or unsupported image file."}, status_code=400)

    if img.ndim == 3:
        channel = img[:, :, CHANNEL].astype(np.float64)
    else:
        channel = img.astype(np.float64)

    # Must decompose the same way imagestego.py did and read from the same
    # sub-band (HH - diagonal detail, per proposal Fig 3.1/3.3).
    _, (_, _, HH) = pywt.dwt2(channel, WAVELET)
    flat_target = HH.flatten()

    # Only scan up to MAX_SEARCH_CHARS worth of bits - vectorized, no python loop
    max_bits = min(flat_target.size, MAX_SEARCH_CHARS * 8)
    coeffs = flat_target[:max_bits]
    bits_arr = (np.round(coeffs / STEP).astype(np.int64) % 2).astype(np.uint8)

    n_bytes = len(bits_arr) // 8
    bits_arr = bits_arr[: n_bytes * 8].reshape(n_bytes, 8)
    weights = (1 << np.arange(7, -1, -1)).astype(np.uint8)
    encrypted_bytes = (bits_arr * weights).sum(axis=1).astype(np.uint8).tobytes()

    # Compute keystream ONCE for the full search range - no O(n^2) recompute
    keystream = _keystream(password, n_bytes)
    decrypted_full = bytes(b ^ k for b, k in zip(encrypted_bytes, keystream))

    # Scan for delimiter using a true incremental UTF-8 decoder - O(n) total,
    # not O(n^2). Handles multi-byte UTF-8 chars split across the boundary too.
    decoder = codecs.getincrementaldecoder("utf-8")(errors="ignore")
    text_so_far = ""
    recovered_message = None
    for b in decrypted_full:
        text_so_far += decoder.decode(bytes([b]))
        if text_so_far.endswith(DELIM):
            recovered_message = text_so_far[:-len(DELIM)]
            break

    if recovered_message is None:
        log_history(user_id, image.filename, "extract", "image", "failed", size, "No hidden message found - wrong password or this image has no hidden data.")
        return JSONResponse(
            {"error": "No hidden message found - wrong password or this image has no hidden data."},
            status_code=400,
        )

    response = {"message": recovered_message}

    capacity_bits = int(flat_target.size)
    bits_used = len((recovered_message + DELIM).encode("utf-8")) * 8

    quality_evaluation = _auto_evaluate_image(raw, img, capacity_bits, bits_used)
    if quality_evaluation is not None:
        response["quality_evaluation"] = quality_evaluation

    log_history(user_id, image.filename, "extract", "image", "success", size)
    return JSONResponse(response)


def _auto_evaluate_image(stego_raw: bytes, stego_img: np.ndarray, capacity_bits: int, bits_used: int):
    """
    Automatic evaluation: this system already stored the cover image at
    embed time (imagestego.py), content-addressed by a hash of the exact
    stego bytes it produced. If the file just decoded here matches one of
    those hashes, fetch the matching cover back and run the same MSE/PSNR/
    SSIM comparison the manual /evaluate/image page does - no re-upload
    needed. Returns None (silently) if there's no DB, no match, or any
    read error - this is a bonus on top of decoding, never a requirement
    for it.
    """
    if image_collection is None:
        return None

    try:
        stego_hash = hashlib.sha256(stego_raw).hexdigest()
        record = image_collection.find_one(
            {"stego_hash": stego_hash}, sort=[("created_at", -1)]
        )
        if record is None:
            return None

        original_raw = media_store.load(record["original_path"])
        if original_raw is None:
            return None  # file missing from disk (moved/deleted media_store dir)
        original_arr = np.frombuffer(original_raw, dtype=np.uint8)
        original_img = cv2.imdecode(original_arr, cv2.IMREAD_UNCHANGED)
        if original_img is None:
            return None

        original_aligned, stego_aligned, was_cropped = align_image_shapes(original_img, stego_img)

        error = mse(original_aligned, stego_aligned)
        quality = psnr(original_aligned, stego_aligned)
        structural_similarity = ssim(original_aligned, stego_aligned)

        result = {
            "auto_detected": True,
            "matched_original_filename": record.get("filename"),
            "mse": round(error, 6),
            "psnr_db": "inf" if quality == float("inf") else round(quality, 4),
            "quality_rating": rate_image_quality(quality),
            "ssim": round(structural_similarity, 6),
            "ssim_rating": rate_ssim(structural_similarity),
            "dimensions_evaluated": {
                "height": int(original_aligned.shape[0]),
                "width": int(original_aligned.shape[1]),
            },
            "cropped_for_comparison": was_cropped,
            "capacity_bits": capacity_bits,
            "bits_used": bits_used,
            "capacity_used_percent": round(bits_used / capacity_bits * 100, 4) if capacity_bits else None,
        }

        if evaluation_collection is not None:
            try:
                evaluation_collection.insert_one({"type": "image_auto", **result})
            except Exception:
                pass

        return result
    except Exception:
        return None