# import io
# import wave
# import bcrypt
# from fastapi import UploadFile
# from fastapi.responses import StreamingResponse, JSONResponse
# from configuration import audio_collection
# from stego.aes_crypto import aes_encrypt


# def _bytes_to_bits(data: bytes) -> str:
#     return ''.join(format(b, '08b') for b in data)


# async def audio_stego(audio: UploadFile, message: str, password: str):
#     raw = await audio.read()

#     try:
#         wav_in = wave.open(io.BytesIO(raw), "rb")
#     except Exception as e:
#         return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

#     params = wav_in.getparams()
#     n_frames = wav_in.getnframes()
#     sample_width = wav_in.getsampwidth()
#     n_channels = wav_in.getnchannels()

#     frames = bytearray(wav_in.readframes(n_frames))
#     wav_in.close()

#     if sample_width != 2:
#         return JSONResponse(
#             {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
#         )

#     # AES-256-GCM encrypt the message BEFORE embedding - a hacker who
#     # extracts the raw bits still can't read the message without the password.
#     encrypted = aes_encrypt(message, password)
#     bits = _bytes_to_bits(encrypted)

#     # 1 bit per sample byte (use the low byte of each 16-bit sample -> every 2nd byte)
#     capacity_bits = len(frames) // 2
#     if len(bits) > capacity_bits:
#         max_chars = (capacity_bits // 8) - 32  # rough: minus AES header/nonce/tag overhead
#         return JSONResponse(
#             {"error": f"Message too long for this audio file. Max ~{max(max_chars, 0)} characters."},
#             status_code=400,
#         )

#     for i, bit in enumerate(bits):
#         byte_index = i * 2  # low byte of each 16-bit little-endian sample
#         frames[byte_index] = (frames[byte_index] & 0xFE) | int(bit)

#     out_buf = io.BytesIO()
#     wav_out = wave.open(out_buf, "wb")
#     wav_out.setnchannels(n_channels)
#     wav_out.setsampwidth(sample_width)
#     wav_out.setframerate(params.framerate)
#     wav_out.writeframes(bytes(frames))
#     wav_out.close()
#     out_buf.seek(0)

#     # Log metadata + hashed password - never store raw password or message
#     password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
#     audio_collection.insert_one({
#         "filename": audio.filename,
#         "password_hash": password_hash.decode("utf-8"),
#     })

#     return StreamingResponse(
#         out_buf,
#         media_type="audio/wav",
#         headers={"Content-Disposition": "attachment; filename=stego_audio.wav"},
#     )
# import io
# import wave
# import bcrypt
# from fastapi import UploadFile
# from fastapi.responses import StreamingResponse, JSONResponse
# from configuration import audio_collection
# from stego.aes_crypto import aes_encrypt
# from stego.history_logger import log_history


# def _bytes_to_bits(data: bytes) -> str:
#     return ''.join(format(b, '08b') for b in data)


# async def audio_stego(audio: UploadFile, message: str, password: str, user_id: str = ""):
#     raw = await audio.read()
#     size = len(raw)

#     try:
#         wav_in = wave.open(io.BytesIO(raw), "rb")
#     except Exception as e:
#         log_history(user_id, audio.filename, "hide", "audio", "failed", size, f"Invalid WAV file: {e}")
#         return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

#     params = wav_in.getparams()
#     n_frames = wav_in.getnframes()
#     sample_width = wav_in.getsampwidth()
#     n_channels = wav_in.getnchannels()

#     frames = bytearray(wav_in.readframes(n_frames))
#     wav_in.close()

#     if sample_width != 2:
#         log_history(user_id, audio.filename, "hide", "audio", "failed", size, "Only 16-bit PCM WAV files are supported.")
#         return JSONResponse(
#             {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
#         )

#     # AES-256-GCM encrypt the message BEFORE embedding - a hacker who
#     # extracts the raw bits still can't read the message without the password.
#     encrypted = aes_encrypt(message, password)
#     bits = _bytes_to_bits(encrypted)

#     # 1 bit per sample byte (use the low byte of each 16-bit sample -> every 2nd byte)
#     capacity_bits = len(frames) // 2
#     if len(bits) > capacity_bits:
#         max_chars = (capacity_bits // 8) - 32  # rough: minus AES header/nonce/tag overhead
#         log_history(user_id, audio.filename, "hide", "audio", "failed", size, "Message too long for this audio file.")
#         return JSONResponse(
#             {"error": f"Message too long for this audio file. Max ~{max(max_chars, 0)} characters."},
#             status_code=400,
#         )

#     for i, bit in enumerate(bits):
#         byte_index = i * 2  # low byte of each 16-bit little-endian sample
#         frames[byte_index] = (frames[byte_index] & 0xFE) | int(bit)

#     out_buf = io.BytesIO()
#     wav_out = wave.open(out_buf, "wb")
#     wav_out.setnchannels(n_channels)
#     wav_out.setsampwidth(sample_width)
#     wav_out.setframerate(params.framerate)
#     wav_out.writeframes(bytes(frames))
#     wav_out.close()
#     out_buf.seek(0)

#     # Log metadata + hashed password - never store raw password or message
#     password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
#     audio_collection.insert_one({
#         "filename": audio.filename,
#         "password_hash": password_hash.decode("utf-8"),
#     })
#     log_history(user_id, audio.filename, "hide", "audio", "success", size)

#     return StreamingResponse(
#         out_buf,
#         media_type="audio/wav",
#         headers={"Content-Disposition": "attachment; filename=stego_audio.wav"},
#     )
import io
import wave
import hashlib
from datetime import datetime, timezone
from fastapi import UploadFile
from fastapi.responses import StreamingResponse, JSONResponse
from stego import media_store
from stego.history_logger import log_history

try:
    from configuration import audio_collection
except ImportError:
    audio_collection = None

DELIM = "#####"


def _keystream(password: str, length: int) -> bytes:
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


async def audio_stego(audio: UploadFile, message: str, password: str, user_id: str = ""):
    raw = await audio.read()
    size = len(raw)

    try:
        wav_in = wave.open(io.BytesIO(raw), "rb")
    except Exception as e:
        log_history(user_id, audio.filename, "hide", "audio", "failed", size, f"Invalid WAV file: {e}")
        return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

    params = wav_in.getparams()
    n_frames = wav_in.getnframes()
    sample_width = wav_in.getsampwidth()
    n_channels = wav_in.getnchannels()

    frames = bytearray(wav_in.readframes(n_frames))
    wav_in.close()

    if sample_width != 2:
        log_history(user_id, audio.filename, "hide", "audio", "failed", size, "Only 16-bit PCM WAV files are supported.")
        return JSONResponse(
            {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
        )

    encrypted = _xor((message + DELIM).encode("utf-8"), password)
    bits = _bytes_to_bits(encrypted)

    # 1 bit per sample byte (use the low byte of each 16-bit sample -> every 2nd byte)
    capacity_bits = len(frames) // 2
    if len(bits) > capacity_bits:
        max_chars = capacity_bits // 8
        log_history(user_id, audio.filename, "hide", "audio", "failed", size, "Message too long for this audio file.")
        return JSONResponse(
            {"error": f"Message too long for this audio file. Max ~{max_chars} characters."},
            status_code=400,
        )

    for i, bit in enumerate(bits):
        byte_index = i * 2  # low byte of each 16-bit little-endian sample
        frames[byte_index] = (frames[byte_index] & 0xFE) | int(bit)

    out_buf = io.BytesIO()
    wav_out = wave.open(out_buf, "wb")
    wav_out.setnchannels(n_channels)
    wav_out.setsampwidth(sample_width)
    wav_out.setframerate(params.framerate)
    wav_out.writeframes(bytes(frames))
    wav_out.close()
    out_buf.seek(0)
    stego_bytes = out_buf.getvalue()

    if audio_collection is not None:
        try:
            original_hash = hashlib.sha256(raw).hexdigest()
            stego_hash = hashlib.sha256(stego_bytes).hexdigest()
            original_path = media_store.save("audio", original_hash, raw, ".wav", audio.filename)
            stego_path = media_store.save("audio", stego_hash, stego_bytes, ".wav", "stego_audio.wav")

            audio_collection.insert_one({
                "filename": audio.filename,
                "created_at": datetime.now(timezone.utc),
                "original_hash": original_hash,
                "stego_hash": stego_hash,
                "original_path": original_path,
                "stego_path": stego_path,
            })
        except Exception:
            pass  # bonus feature only - never block returning the stego audio

    log_history(user_id, audio.filename, "hide", "audio", "success", size)

    return StreamingResponse(
        io.BytesIO(stego_bytes),
        media_type="audio/wav",
        headers={"Content-Disposition": "attachment; filename=stego_audio.wav"},
    )