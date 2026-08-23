"""
Performance evaluation utilities for the multimedia steganography system.

Implements the quantitative quality metrics described in the project
proposal (Chapter 3.6 - Performance Evaluation, and Chapter 4 - Expected
Results):

    * Mean Squared Error (MSE)          -> image distortion            (Eq. 3.1)
    * Peak Signal-to-Noise Ratio (PSNR) -> image imperceptibility       (Eq. 3.2)
    * Signal-to-Noise Ratio (SNR)       -> audio imperceptibility
    * Bit Error Rate (BER)              -> message recovery accuracy
    * Plain-LSB baseline embedding      -> DWT vs. LSB comparison (Ch. 4)

Design note
-----------
Every function here operates on plain NumPy arrays / Python strings. There
is *no* dependency on how the cover media was decoded (OpenCV, the `wave`
module, etc.) or on how embedding/extraction was implemented. That keeps
this module fully decoupled from the DWT (image) and LSB (audio) modules
your teammates are building, so it keeps working unchanged once those are
finished - it never needs to know how a stego file was produced, only what
it looks like compared to the original.
"""

from __future__ import annotations

import numpy as np

# --------------------------------------------------------------------------- #
# Image metrics
# --------------------------------------------------------------------------- #


def mse(original: np.ndarray, stego: np.ndarray) -> float:
    """
    Mean Squared Error between two equally-shaped arrays (Eq. 3.1).

    Works for images (2D/3D uint8 arrays) and audio sample arrays (1D)
    alike, since both are just numeric arrays being compared pointwise.
    """
    if original.shape != stego.shape:
        raise ValueError(
            f"Shape mismatch: original {original.shape} vs stego {stego.shape}. "
            "Both arrays must have identical dimensions before comparison."
        )

    # Cast to float64 first: source arrays are typically uint8/int16, and
    # subtracting unsigned integers directly wraps around instead of going
    # negative, which would silently corrupt the result.
    diff = original.astype(np.float64) - stego.astype(np.float64)
    return float(np.mean(diff ** 2))


def psnr(original: np.ndarray, stego: np.ndarray, max_pixel: float = 255.0) -> float:
    """
    Peak Signal-to-Noise Ratio in dB (Eq. 3.2).

    Returns float('inf') when the two images are pixel-identical
    (MSE == 0) instead of raising a division-by-zero error, since
    "infinite PSNR" correctly represents "no distortion at all".
    """
    error = mse(original, stego)

    if error == 0:
        return float("inf")

    return float(10 * np.log10((max_pixel ** 2) / error))


def rate_image_quality(psnr_value: float) -> str:
    """
    Qualitative label for a PSNR value, using thresholds commonly cited
    in steganography/watermarking literature (e.g. Cheddad et al. [3],
    Kadhim et al. [4] as referenced in the proposal's literature review).
    """
    if psnr_value == float("inf"):
        return "Identical (no distortion)"
    if psnr_value >= 40:
        return "Excellent (visually imperceptible)"
    if psnr_value >= 30:
        return "Good"
    if psnr_value >= 20:
        return "Acceptable"
    return "Poor (visible distortion)"


def ssim(original: np.ndarray, stego: np.ndarray, win_size: int = 7) -> float:
    """
    Structural Similarity Index (SSIM) between two equally-shaped images.

    MSE/PSNR only measure raw pixel-value differences; SSIM additionally
    captures *structural* changes (luminance, contrast, structure) which
    correlates more closely with how a human actually perceives distortion.
    It's the standard third metric alongside MSE/PSNR in steganography and
    watermarking quality evaluation (as surveyed in Cheddad et al. [3]).

    Computed on grayscale using a sliding-window (box-filter) approximation
    of the standard windowed SSIM formula - implemented with cv2.boxFilter
    only, so it needs no dependency beyond OpenCV/NumPy, which the project
    already requires.

    Returns a value in [-1, 1]; 1.0 means pixel-for-pixel identical.
    """
    import cv2

    if original.shape != stego.shape:
        raise ValueError(
            f"Shape mismatch: original {original.shape} vs stego {stego.shape}."
        )

    if original.ndim == 3:
        o = cv2.cvtColor(original.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float64)
        s = cv2.cvtColor(stego.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float64)
    else:
        o = original.astype(np.float64)
        s = stego.astype(np.float64)

    L = 255.0
    C1 = (0.01 * L) ** 2
    C2 = (0.03 * L) ** 2
    k = (win_size, win_size)

    mu_o = cv2.boxFilter(o, -1, k)
    mu_s = cv2.boxFilter(s, -1, k)
    mu_o_sq, mu_s_sq, mu_os = mu_o * mu_o, mu_s * mu_s, mu_o * mu_s

    sigma_o_sq = cv2.boxFilter(o * o, -1, k) - mu_o_sq
    sigma_s_sq = cv2.boxFilter(s * s, -1, k) - mu_s_sq
    sigma_os = cv2.boxFilter(o * s, -1, k) - mu_os

    numerator = (2 * mu_os + C1) * (2 * sigma_os + C2)
    denominator = (mu_o_sq + mu_s_sq + C1) * (sigma_o_sq + sigma_s_sq + C2)

    return float(np.mean(numerator / denominator))


def rate_ssim(ssim_value: float) -> str:
    """Qualitative label for an SSIM value (standard thresholds)."""
    if ssim_value >= 0.99:
        return "Identical (no perceptible structural change)"
    if ssim_value >= 0.95:
        return "Excellent structural similarity"
    if ssim_value >= 0.90:
        return "Good structural similarity"
    if ssim_value >= 0.80:
        return "Acceptable structural similarity"
    return "Poor structural similarity (visible distortion)"


def align_image_shapes(original: np.ndarray, stego: np.ndarray):
    """
    DWT decomposition/reconstruction can shift image dimensions by a pixel
    or two when the cover image size isn't a multiple of the wavelet block
    size. Rather than hard-failing on that, crop both images to their
    shared top-left region so a valid comparison can still be made, and
    tell the caller that a crop happened.

    Shared by both the manual /evaluate/image endpoint and the automatic
    post-decode evaluation, so the two paths can never disagree on how
    misaligned dimensions are handled.

    Raises ValueError (not HTTPException, so this stays usable from
    non-route code) if the images have incompatible channel counts.
    """
    if original.shape == stego.shape:
        return original, stego, False

    min_h = min(original.shape[0], stego.shape[0])
    min_w = min(original.shape[1], stego.shape[1])
    original_c = original[:min_h, :min_w]
    stego_c = stego[:min_h, :min_w]

    if original_c.shape != stego_c.shape:
        raise ValueError(
            "Original and stego images have incompatible shapes "
            "(different number of colour channels). Cannot evaluate."
        )

    return original_c, stego_c, True


def align_audio_samples(original: np.ndarray, stego: np.ndarray):
    """Trim two sample arrays to the same length. Returns (orig, stego, was_trimmed)."""
    min_len = min(len(original), len(stego))
    trimmed = len(original) != len(stego)
    if trimmed:
        original = original[:min_len]
        stego = stego[:min_len]
    return original, stego, trimmed


# --------------------------------------------------------------------------- #
# Audio metrics
# --------------------------------------------------------------------------- #


def audio_snr(original: np.ndarray, stego: np.ndarray) -> float:
    """
    Signal-to-Noise Ratio in dB between original and stego audio samples.

    This is the audio-domain counterpart of PSNR: instead of comparing
    against a fixed maximum amplitude, it compares the power of the
    original signal against the power of the embedding-induced noise
    (original - stego). Higher SNR = less audible distortion.
    """
    if original.shape != stego.shape:
        raise ValueError(
            f"Shape mismatch: original has {original.shape[0]} samples, "
            f"stego has {stego.shape[0]} samples. Trim both to equal "
            "length before evaluating."
        )

    original = original.astype(np.float64)
    stego = stego.astype(np.float64)

    signal_power = float(np.mean(original ** 2))
    noise_power = float(np.mean((original - stego) ** 2))

    if noise_power == 0:
        return float("inf")
    if signal_power == 0:
        # Silent cover audio: SNR is undefined, not "perfect quality".
        return float("-inf")

    return float(10 * np.log10(signal_power / noise_power))


def rate_audio_quality(snr_value: float) -> str:
    """Qualitative label for an audio SNR value."""
    if snr_value == float("inf"):
        return "Identical (no distortion)"
    if snr_value == float("-inf"):
        return "Undefined (silent cover audio)"
    if snr_value >= 35:
        return "Excellent (inaudible distortion)"
    if snr_value >= 25:
        return "Good"
    if snr_value >= 15:
        return "Acceptable"
    return "Poor (audible distortion)"


# --------------------------------------------------------------------------- #
# Message-recovery metrics
# --------------------------------------------------------------------------- #


def text_to_bits(text: str) -> str:
    """UTF-8 encode text and return it as a string of '0'/'1' characters."""
    data = text.encode("utf-8")
    return "".join(format(byte, "08b") for byte in data)


def bit_error_rate(original_message: str, extracted_message: str) -> dict:
    """
    Compare the originally embedded message against the message recovered
    by the extraction module, at the bit level.

    Any length mismatch (e.g. extraction truncated/corrupted the message)
    is counted as additional bit errors rather than silently ignored, so
    the reported BER never looks better than it actually is.
    """
    original_bits = text_to_bits(original_message)
    extracted_bits = text_to_bits(extracted_message)

    compare_len = min(len(original_bits), len(extracted_bits))
    length_diff = abs(len(original_bits) - len(extracted_bits))

    mismatches = sum(
        1
        for a, b in zip(original_bits[:compare_len], extracted_bits[:compare_len])
        if a != b
    )
    errors = mismatches + length_diff
    total = max(len(original_bits), len(extracted_bits), 1)

    ber = errors / total

    return {
        "bit_error_rate": round(ber, 6),
        "accuracy_percent": round((1 - ber) * 100, 4),
        "total_bits_compared": total,
        "bit_errors": errors,
        "exact_match": original_message == extracted_message,
    }


# --------------------------------------------------------------------------- #
# Plain-LSB baseline embedding (benchmarking only)
# --------------------------------------------------------------------------- #
#
# The proposal's Expected Results (Chapter 4) calls for "a comparison
# between DWT-based image steganography and image LSB steganography ...
# to analyze differences in image quality after data embedding." Since
# that plain-LSB baseline is only ever needed to generate a number for
# this comparison (never shipped as an actual embedding feature), it is
# implemented here rather than depending on the DWT module.

_HEADER_BITS = 32  # bits used to store the message length (in bytes)


def embed_lsb_baseline(image: np.ndarray, message: str) -> np.ndarray:
    """
    Minimal spatial-domain LSB embedding: overwrites the least-significant
    bit of each byte in raster order with a 32-bit length header followed
    by the message bits. Used ONLY as a baseline for benchmarking against
    the project's DWT-based embedding - not used for actual message
    delivery anywhere in the system.
    """
    flat = image.astype(np.uint8).flatten().copy()

    message_bytes = message.encode("utf-8")
    header = format(len(message_bytes), f"0{_HEADER_BITS}b")
    bits = header + text_to_bits(message)

    if len(bits) > flat.size:
        raise ValueError(
            f"Message too large for this cover image: needs {len(bits)} bits, "
            f"image only has capacity for {flat.size} bits."
        )

    bit_array = np.array([int(b) for b in bits], dtype=np.uint8)
    flat[: len(bit_array)] = (flat[: len(bit_array)] & 0xFE) | bit_array

    return flat.reshape(image.shape)


def extract_lsb_baseline(image: np.ndarray) -> str:
    """Inverse of embed_lsb_baseline - recovers the embedded message."""
    flat = image.astype(np.uint8).flatten()

    if flat.size < _HEADER_BITS:
        raise ValueError("Image too small to contain a valid LSB header.")

    header_bits = "".join(str(flat[i] & 1) for i in range(_HEADER_BITS))
    message_byte_len = int(header_bits, 2)
    total_bits_needed = message_byte_len * 8

    start, end = _HEADER_BITS, _HEADER_BITS + total_bits_needed
    if end > flat.size:
        raise ValueError("Corrupted stego image or invalid LSB header.")

    message_bits = "".join(str(flat[i] & 1) for i in range(start, end))
    raw_bytes = bytearray(
        int(message_bits[i : i + 8], 2) for i in range(0, len(message_bits), 8)
    )
    return raw_bytes.decode("utf-8", errors="replace")