import io
import wave

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile

from stego.evaluation import (
    align_audio_samples,
    align_image_shapes,
    audio_snr,
    bit_error_rate,
    embed_lsb_baseline,
    mse,
    psnr,
    rate_audio_quality,
    rate_image_quality,
    rate_ssim,
    ssim,
)

# configuration.py is machine-specific and gitignored (see backend/.gitignore).
# Evaluation still works without it - results just won't be persisted to Mongo.
# To enable logging, add `evaluation_collection = db["evaluations"]` there,
# the same way `users_collection` / `image_collection` are defined.
try:
    from configuration import evaluation_collection
except ImportError:
    evaluation_collection = None


# --------------------------------------------------------------------------- #
# File decoding helpers
# --------------------------------------------------------------------------- #


async def _read_image(file: UploadFile) -> np.ndarray:
    raw = await file.read()
    array = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_UNCHANGED)

    if image is None:
        raise HTTPException(
            status_code=400,
            detail=f"Could not decode image file: {file.filename}. "
            "Make sure it is a valid PNG or BMP file.",
        )
    return image


def _align_image_shapes(original: np.ndarray, stego: np.ndarray):
    """Thin wrapper: shared align_image_shapes() raises ValueError, this
    route-facing layer converts that into the HTTPException callers here expect."""
    try:
        return align_image_shapes(original, stego)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


async def _read_audio_samples(file: UploadFile) -> np.ndarray:
    raw = await file.read()

    try:
        with wave.open(io.BytesIO(raw), "rb") as wav_file:
            n_frames = wav_file.getnframes()
            sample_width = wav_file.getsampwidth()
            frames = wav_file.readframes(n_frames)
    except wave.Error as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read WAV file: {file.filename} ({exc})",
        )

    dtype_map = {1: np.uint8, 2: np.int16, 4: np.int32}
    dtype = dtype_map.get(sample_width)
    if dtype is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported WAV sample width: {sample_width} bytes",
        )

    return np.frombuffer(frames, dtype=dtype)


# --------------------------------------------------------------------------- #
# Public service functions (called by routes/evaluation.py)
# --------------------------------------------------------------------------- #


async def evaluate_image_quality(original_file: UploadFile, stego_file: UploadFile) -> dict:
    """MSE + PSNR between a cover image and its DWT stego image (Eq. 3.1, 3.2)."""
    original = await _read_image(original_file)
    stego = await _read_image(stego_file)

    original, stego, was_cropped = _align_image_shapes(original, stego)

    error = mse(original, stego)
    quality = psnr(original, stego)
    structural_similarity = ssim(original, stego)

    result = {
        "mse": round(error, 6),
        "psnr_db": "inf" if quality == float("inf") else round(quality, 4),
        "quality_rating": rate_image_quality(quality),
        "ssim": round(structural_similarity, 6),
        "ssim_rating": rate_ssim(structural_similarity),
        "dimensions_evaluated": {"height": int(original.shape[0]), "width": int(original.shape[1])},
        "cropped_for_comparison": was_cropped,
    }

    if evaluation_collection is not None:
        evaluation_collection.insert_one({
            "type": "image",
            "original_filename": original_file.filename,
            "stego_filename": stego_file.filename,
            "mse": result["mse"],
            "psnr_db": result["psnr_db"],
            "ssim": result["ssim"],
            "quality_rating": result["quality_rating"],
        })

    return result


async def evaluate_image_vs_baseline(
    original_file: UploadFile, dwt_stego_file: UploadFile, message: str
) -> dict:
    """
    Side-by-side comparison of the DWT stego image against a plain-LSB
    baseline embedding of the same message into the same cover image, as
    called for in the proposal's Expected Results (Chapter 4).
    """
    original = await _read_image(original_file)
    dwt_stego = await _read_image(dwt_stego_file)

    original_aligned, dwt_aligned, was_cropped = _align_image_shapes(original, dwt_stego)

    dwt_mse = mse(original_aligned, dwt_aligned)
    dwt_psnr = psnr(original_aligned, dwt_aligned)
    dwt_ssim = ssim(original_aligned, dwt_aligned)

    try:
        baseline_stego = embed_lsb_baseline(original, message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    baseline_mse = mse(original, baseline_stego)
    baseline_psnr = psnr(original, baseline_stego)
    baseline_ssim = ssim(original, baseline_stego)

    result = {
        "dwt": {
            "mse": round(dwt_mse, 6),
            "psnr_db": "inf" if dwt_psnr == float("inf") else round(dwt_psnr, 4),
            "quality_rating": rate_image_quality(dwt_psnr),
            "ssim": round(dwt_ssim, 6),
            "ssim_rating": rate_ssim(dwt_ssim),
        },
        "plain_lsb_baseline": {
            "mse": round(baseline_mse, 6),
            "psnr_db": "inf" if baseline_psnr == float("inf") else round(baseline_psnr, 4),
            "quality_rating": rate_image_quality(baseline_psnr),
            "ssim": round(baseline_ssim, 6),
            "ssim_rating": rate_ssim(baseline_ssim),
        },
        "cropped_for_comparison": was_cropped,
    }

    if evaluation_collection is not None:
        evaluation_collection.insert_one({"type": "image_comparison", **result})

    return result


async def evaluate_audio_quality(original_file: UploadFile, stego_file: UploadFile) -> dict:
    """MSE + SNR between a cover audio file and its LSB stego audio file."""
    original = await _read_audio_samples(original_file)
    stego = await _read_audio_samples(stego_file)

    min_len = min(len(original), len(stego))
    trimmed = len(original) != len(stego)
    if trimmed:
        original = original[:min_len]
        stego = stego[:min_len]

    error = mse(original, stego)
    snr_value = audio_snr(original, stego)

    if snr_value == float("inf"):
        snr_display = "inf"
    elif snr_value == float("-inf"):
        snr_display = "-inf"
    else:
        snr_display = round(snr_value, 4)

    result = {
        "mse": round(error, 6),
        "snr_db": snr_display,
        "quality_rating": rate_audio_quality(snr_value),
        "samples_compared": int(min_len),
        "trimmed_for_comparison": trimmed,
    }

    if evaluation_collection is not None:
        evaluation_collection.insert_one({
            "type": "audio",
            "original_filename": original_file.filename,
            "stego_filename": stego_file.filename,
            "mse": result["mse"],
            "snr_db": result["snr_db"],
            "quality_rating": result["quality_rating"],
        })

    return result


async def evaluate_message_recovery(original_message: str, extracted_message: str) -> dict:
    """Bit Error Rate between the embedded message and the extracted one."""
    result = bit_error_rate(original_message, extracted_message)

    if evaluation_collection is not None:
        evaluation_collection.insert_one({"type": "message", **result})

    return result