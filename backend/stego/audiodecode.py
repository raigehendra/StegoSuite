# import io
# import wave
# import numpy as np
# from fastapi import UploadFile
# from fastapi.responses import JSONResponse
# from stego.aes_crypto import aes_decrypt, parse_header, header_length


# def _bits_to_bytes(bits: np.ndarray) -> bytes:
#     n_bytes = len(bits) // 8
#     bits = bits[: n_bytes * 8].reshape(n_bytes, 8)
#     weights = (1 << np.arange(7, -1, -1)).astype(np.uint8)
#     return (bits * weights).sum(axis=1).astype(np.uint8).tobytes()


# async def audio_decode(audio: UploadFile, password: str):
#     raw = await audio.read()

#     try:
#         wav_in = wave.open(io.BytesIO(raw), "rb")
#     except Exception as e:
#         return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

#     n_frames = wav_in.getnframes()
#     sample_width = wav_in.getsampwidth()
#     frames = wav_in.readframes(n_frames)
#     wav_in.close()

#     if sample_width != 2:
#         return JSONResponse(
#             {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
#         )

#     capacity_bits = len(frames) // 2
#     header_bits_needed = header_length() * 8
#     if capacity_bits < header_bits_needed:
#         return JSONResponse({"error": "Audio too short to contain hidden data."}, status_code=400)

#     frames_arr = np.frombuffer(frames, dtype=np.uint8)

#     # Step 1: read the 4-byte length header (not encrypted, just tells us how
#     # many more bytes of AES payload follow).
#     header_bit_positions = np.arange(header_bits_needed) * 2
#     header_bits = (frames_arr[header_bit_positions] & 1).astype(np.uint8)
#     header_bytes = _bits_to_bytes(header_bits)

#     try:
#         payload_len = parse_header(header_bytes)
#     except Exception:
#         return JSONResponse(
#             {"error": "No hidden message found - this audio has no valid embedded header."},
#             status_code=400,
#         )

#     total_bits_needed = header_bits_needed + payload_len * 8
#     if payload_len <= 0 or total_bits_needed > capacity_bits:
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this audio has no hidden data."},
#             status_code=400,
#         )

#     # Step 2: read the AES payload (nonce + ciphertext + tag).
#     payload_bit_positions = np.arange(header_bits_needed, total_bits_needed) * 2
#     payload_bits = (frames_arr[payload_bit_positions] & 1).astype(np.uint8)
#     payload_bytes = _bits_to_bytes(payload_bits)

#     try:
#         message = aes_decrypt(payload_bytes, password)
#     except Exception:
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this audio has no hidden data."},
#             status_code=400,
#         )

#     return JSONResponse({"message": message})
# import io
# import wave
# import numpy as np
# from fastapi import UploadFile
# from fastapi.responses import JSONResponse
# from stego.aes_crypto import aes_decrypt, parse_header, header_length
# from stego.history_logger import log_history


# def _bits_to_bytes(bits: np.ndarray) -> bytes:
#     n_bytes = len(bits) // 8
#     bits = bits[: n_bytes * 8].reshape(n_bytes, 8)
#     weights = (1 << np.arange(7, -1, -1)).astype(np.uint8)
#     return (bits * weights).sum(axis=1).astype(np.uint8).tobytes()


# async def audio_decode(audio: UploadFile, password: str, user_id: str = ""):
#     raw = await audio.read()
#     size = len(raw)

#     try:
#         wav_in = wave.open(io.BytesIO(raw), "rb")
#     except Exception as e:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, f"Invalid WAV file: {e}")
#         return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

#     n_frames = wav_in.getnframes()
#     sample_width = wav_in.getsampwidth()
#     frames = wav_in.readframes(n_frames)
#     wav_in.close()

#     if sample_width != 2:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, "Only 16-bit PCM WAV files are supported.")
#         return JSONResponse(
#             {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
#         )

#     capacity_bits = len(frames) // 2
#     header_bits_needed = header_length() * 8
#     if capacity_bits < header_bits_needed:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, "Audio too short to contain hidden data.")
#         return JSONResponse({"error": "Audio too short to contain hidden data."}, status_code=400)

#     frames_arr = np.frombuffer(frames, dtype=np.uint8)

#     # Step 1: read the 4-byte length header (not encrypted, just tells us how
#     # many more bytes of AES payload follow).
#     header_bit_positions = np.arange(header_bits_needed) * 2
#     header_bits = (frames_arr[header_bit_positions] & 1).astype(np.uint8)
#     header_bytes = _bits_to_bytes(header_bits)

#     try:
#         payload_len = parse_header(header_bytes)
#     except Exception:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, "No valid embedded header.")
#         return JSONResponse(
#             {"error": "No hidden message found - this audio has no valid embedded header."},
#             status_code=400,
#         )

#     total_bits_needed = header_bits_needed + payload_len * 8
#     if payload_len <= 0 or total_bits_needed > capacity_bits:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, "Wrong password or no hidden data.")
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this audio has no hidden data."},
#             status_code=400,
#         )

#     # Step 2: read the AES payload (nonce + ciphertext + tag).
#     payload_bit_positions = np.arange(header_bits_needed, total_bits_needed) * 2
#     payload_bits = (frames_arr[payload_bit_positions] & 1).astype(np.uint8)
#     payload_bytes = _bits_to_bytes(payload_bits)

#     try:
#         message = aes_decrypt(payload_bytes, password)
#     except Exception:
#         log_history(user_id, audio.filename, "extract", "audio", "failed", size, "Wrong password or no hidden data.")
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this audio has no hidden data."},
#             status_code=400,
#         )

#     log_history(user_id, audio.filename, "extract", "audio", "success", size)
#     return JSONResponse({"message": message})
# import io
# import wave
# import hashlib
# import codecs
# import numpy as np
# from fastapi import UploadFile
# from fastapi.responses import JSONResponse

# from stego.evaluation import align_audio_samples, audio_snr, mse, rate_audio_quality
# from stego import media_store

# try:
#     from configuration import audio_collection, evaluation_collection
# except ImportError:
#     audio_collection = None
#     evaluation_collection = None

# DELIM = "#####"
# MAX_SEARCH_CHARS = 20000  # safety cap - never scan whole huge audio file


# def _keystream(password: str, length: int) -> bytes:
#     out = bytearray()
#     block = password.encode("utf-8")
#     while len(out) < length:
#         block = hashlib.sha256(block).digest()
#         out.extend(block)
#     return bytes(out[:length])


# async def audio_decode(audio: UploadFile, password: str):
#     raw = await audio.read()

#     try:
#         wav_in = wave.open(io.BytesIO(raw), "rb")
#     except Exception as e:
#         return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

#     n_frames = wav_in.getnframes()
#     sample_width = wav_in.getsampwidth()
#     frames = wav_in.readframes(n_frames)
#     wav_in.close()

#     if sample_width != 2:
#         return JSONResponse(
#             {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
#         )

#     max_bits = min(len(frames) // 2, MAX_SEARCH_CHARS * 8)
#     n_bytes = max_bits // 8

#     bit_chars = [str(frames[i * 2] & 1) for i in range(n_bytes * 8)]
#     encrypted_bytes = bytes(
#         int(''.join(bit_chars[i:i + 8]), 2) for i in range(0, n_bytes * 8, 8)
#     )

#     keystream = _keystream(password, n_bytes)
#     decrypted_full = bytes(b ^ k for b, k in zip(encrypted_bytes, keystream))

#     decoder = codecs.getincrementaldecoder("utf-8")(errors="ignore")
#     text_so_far = ""
#     recovered_message = None
#     for b in decrypted_full:
#         text_so_far += decoder.decode(bytes([b]))
#         if text_so_far.endswith(DELIM):
#             recovered_message = text_so_far[:-len(DELIM)]
#             break

#     if recovered_message is None:
#         return JSONResponse(
#             {"error": "No hidden message found - wrong password or this audio has no hidden data."},
#             status_code=400,
#         )

#     response = {"message": recovered_message}

#     capacity_bits = len(frames) // 2  # true full capacity, not the MAX_SEARCH_CHARS-capped search
#     bits_used = len((recovered_message + DELIM).encode("utf-8")) * 8

#     quality_evaluation = _auto_evaluate_audio(raw, frames, sample_width, capacity_bits, bits_used)
#     if quality_evaluation is not None:
#         response["quality_evaluation"] = quality_evaluation

#     return JSONResponse(response)


# def _auto_evaluate_audio(stego_raw: bytes, stego_frames: bytes, sample_width: int,
#                           capacity_bits: int, bits_used: int):
#     """
#     Same idea as imagedecode.py's auto-evaluation: if this exact stego wav
#     was produced by audiostego.py in this system, its cover was stored
#     content-addressed by hash - fetch it back and compute the same MSE/SNR
#     comparison the manual /evaluate/audio page does, no re-upload needed.
#     Returns None silently on any missing DB, no match, or read error.
#     """
#     if audio_collection is None:
#         return None

#     try:
#         stego_hash = hashlib.sha256(stego_raw).hexdigest()
#         record = audio_collection.find_one(
#             {"stego_hash": stego_hash}, sort=[("created_at", -1)]
#         )
#         if record is None:
#             return None

#         original_raw = media_store.load(record["original_path"])
#         if original_raw is None:
#             return None  # file missing from disk (moved/deleted media_store dir)
#         with wave.open(io.BytesIO(original_raw), "rb") as wav_orig:
#             if wav_orig.getsampwidth() != sample_width:
#                 return None
#             original_frames = wav_orig.readframes(wav_orig.getnframes())

#         dtype = np.int16 if sample_width == 2 else np.uint8
#         original_samples = np.frombuffer(original_frames, dtype=dtype)
#         stego_samples = np.frombuffer(stego_frames, dtype=dtype)

#         original_aligned, stego_aligned, was_trimmed = align_audio_samples(
#             original_samples, stego_samples
#         )

#         error = mse(original_aligned, stego_aligned)
#         snr_value = audio_snr(original_aligned, stego_aligned)

#         if snr_value == float("inf"):
#             snr_display = "inf"
#         elif snr_value == float("-inf"):
#             snr_display = "-inf"
#         else:
#             snr_display = round(snr_value, 4)

#         result = {
#             "auto_detected": True,
#             "matched_original_filename": record.get("filename"),
#             "mse": round(error, 6),
#             "snr_db": snr_display,
#             "quality_rating": rate_audio_quality(snr_value),
#             "samples_compared": int(len(original_aligned)),
#             "trimmed_for_comparison": was_trimmed,
#             "capacity_bits": int(capacity_bits),
#             "bits_used": bits_used,
#             "capacity_used_percent": round(bits_used / capacity_bits * 100, 4) if capacity_bits else None,
#         }

#         if evaluation_collection is not None:
#             try:
#                 evaluation_collection.insert_one({"type": "audio_auto", **result})
#             except Exception:
#                 pass

#         return result
#     except Exception:
#         return None
import io
import wave
import hashlib
import codecs
import numpy as np
from fastapi import UploadFile
from fastapi.responses import JSONResponse

from stego.evaluation import align_audio_samples, audio_snr, mse, rate_audio_quality
from stego import media_store
from stego.history_logger import log_history

try:
    from configuration import audio_collection, evaluation_collection
except ImportError:
    audio_collection = None
    evaluation_collection = None

DELIM = "#####"
MAX_SEARCH_CHARS = 20000  # safety cap - never scan whole huge audio file


def _keystream(password: str, length: int) -> bytes:
    out = bytearray()
    block = password.encode("utf-8")
    while len(out) < length:
        block = hashlib.sha256(block).digest()
        out.extend(block)
    return bytes(out[:length])


async def audio_decode(audio: UploadFile, password: str, user_id: str = ""):
    raw = await audio.read()
    size = len(raw)

    try:
        wav_in = wave.open(io.BytesIO(raw), "rb")
    except Exception as e:
        log_history(user_id, audio.filename, "extract", "audio", "failed", size, f"Invalid WAV file: {e}")
        return JSONResponse({"error": f"Invalid WAV file: {e}"}, status_code=400)

    n_frames = wav_in.getnframes()
    sample_width = wav_in.getsampwidth()
    frames = wav_in.readframes(n_frames)
    wav_in.close()

    if sample_width != 2:
        log_history(user_id, audio.filename, "extract", "audio", "failed", size, "Only 16-bit PCM WAV files are supported.")
        return JSONResponse(
            {"error": "Only 16-bit PCM WAV files are supported."}, status_code=400
        )

    max_bits = min(len(frames) // 2, MAX_SEARCH_CHARS * 8)
    n_bytes = max_bits // 8

    bit_chars = [str(frames[i * 2] & 1) for i in range(n_bytes * 8)]
    encrypted_bytes = bytes(
        int(''.join(bit_chars[i:i + 8]), 2) for i in range(0, n_bytes * 8, 8)
    )

    keystream = _keystream(password, n_bytes)
    decrypted_full = bytes(b ^ k for b, k in zip(encrypted_bytes, keystream))

    decoder = codecs.getincrementaldecoder("utf-8")(errors="ignore")
    text_so_far = ""
    recovered_message = None
    for b in decrypted_full:
        text_so_far += decoder.decode(bytes([b]))
        if text_so_far.endswith(DELIM):
            recovered_message = text_so_far[:-len(DELIM)]
            break

    if recovered_message is None:
        log_history(user_id, audio.filename, "extract", "audio", "failed", size, "No hidden message found - wrong password or this audio has no hidden data.")
        return JSONResponse(
            {"error": "No hidden message found - wrong password or this audio has no hidden data."},
            status_code=400,
        )

    response = {"message": recovered_message}

    capacity_bits = len(frames) // 2  # true full capacity, not the MAX_SEARCH_CHARS-capped search
    bits_used = len((recovered_message + DELIM).encode("utf-8")) * 8

    quality_evaluation = _auto_evaluate_audio(raw, frames, sample_width, capacity_bits, bits_used)
    if quality_evaluation is not None:
        response["quality_evaluation"] = quality_evaluation

    log_history(user_id, audio.filename, "extract", "audio", "success", size)
    return JSONResponse(response)


def _auto_evaluate_audio(stego_raw: bytes, stego_frames: bytes, sample_width: int,
                          capacity_bits: int, bits_used: int):
    """
    Same idea as imagedecode.py's auto-evaluation: if this exact stego wav
    was produced by audiostego.py in this system, its cover was stored
    content-addressed by hash - fetch it back and compute the same MSE/SNR
    comparison the manual /evaluate/audio page does, no re-upload needed.
    Returns None silently on any missing DB, no match, or read error.
    """
    if audio_collection is None:
        return None

    try:
        stego_hash = hashlib.sha256(stego_raw).hexdigest()
        record = audio_collection.find_one(
            {"stego_hash": stego_hash}, sort=[("created_at", -1)]
        )
        if record is None:
            return None

        original_raw = media_store.load(record["original_path"])
        if original_raw is None:
            return None  # file missing from disk (moved/deleted media_store dir)
        with wave.open(io.BytesIO(original_raw), "rb") as wav_orig:
            if wav_orig.getsampwidth() != sample_width:
                return None
            original_frames = wav_orig.readframes(wav_orig.getnframes())

        dtype = np.int16 if sample_width == 2 else np.uint8
        original_samples = np.frombuffer(original_frames, dtype=dtype)
        stego_samples = np.frombuffer(stego_frames, dtype=dtype)

        original_aligned, stego_aligned, was_trimmed = align_audio_samples(
            original_samples, stego_samples
        )

        error = mse(original_aligned, stego_aligned)
        snr_value = audio_snr(original_aligned, stego_aligned)

        if snr_value == float("inf"):
            snr_display = "inf"
        elif snr_value == float("-inf"):
            snr_display = "-inf"
        else:
            snr_display = round(snr_value, 4)

        result = {
            "auto_detected": True,
            "matched_original_filename": record.get("filename"),
            "mse": round(error, 6),
            "snr_db": snr_display,
            "quality_rating": rate_audio_quality(snr_value),
            "samples_compared": int(len(original_aligned)),
            "trimmed_for_comparison": was_trimmed,
            "capacity_bits": int(capacity_bits),
            "bits_used": bits_used,
            "capacity_used_percent": round(bits_used / capacity_bits * 100, 4) if capacity_bits else None,
        }

        if evaluation_collection is not None:
            try:
                evaluation_collection.insert_one({"type": "audio_auto", **result})
            except Exception:
                pass

        return result
    except Exception:
        return None