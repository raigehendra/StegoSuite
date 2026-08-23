from fastapi import APIRouter, File, Form, UploadFile

from database.models import MessageEvaluationRequest
from services.evaluation_services import (
    evaluate_audio_quality,
    evaluate_image_quality,
    evaluate_image_vs_baseline,
    evaluate_message_recovery,
)

router = APIRouter(prefix="/evaluate", tags=["Performance Evaluation"])


@router.post("/image")
async def evaluate_image(
    original_image: UploadFile = File(...),
    stego_image: UploadFile = File(...),
):
    """MSE + PSNR between a cover image and its DWT stego image."""
    return await evaluate_image_quality(original_image, stego_image)


@router.post("/image/compare")
async def evaluate_image_comparison(
    original_image: UploadFile = File(...),
    dwt_stego_image: UploadFile = File(...),
    message: str = Form(...),
):
    """DWT stego image vs. a plain-LSB baseline of the same message/cover."""
    return await evaluate_image_vs_baseline(original_image, dwt_stego_image, message)


@router.post("/audio")
async def evaluate_audio(
    original_audio: UploadFile = File(...),
    stego_audio: UploadFile = File(...),
):
    """MSE + SNR between a cover audio file and its LSB stego audio file."""
    return await evaluate_audio_quality(original_audio, stego_audio)


@router.post("/message")
async def evaluate_message(payload: MessageEvaluationRequest):
    """Bit Error Rate between the embedded message and the extracted one."""
    return await evaluate_message_recovery(
        payload.original_message, payload.extracted_message
    )