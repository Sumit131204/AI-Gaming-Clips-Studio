"""
AI Gaming Clips Studio - Settings & Health API
"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from services.gpu_manager import gpu_manager
from services.ollama_manager import ollama_manager
from utils.ffmpeg_utils import ffmpeg_available, ffprobe_available
from utils.file_manager import get_disk_free_gb
from models.schemas import AppHealth
from utils.logging_config import logger

router = APIRouter(prefix="/api", tags=["settings"])


@router.get("/health")
async def health_check():
    """Full application health check."""
    gpu = gpu_manager.get_status()
    ollama = ollama_manager.get_status()

    # Check whisper availability
    whisper_ready = False
    try:
        from faster_whisper import WhisperModel
        whisper_ready = True
    except ImportError:
        pass

    health = AppHealth(
        ffmpeg_available=ffmpeg_available(),
        ffprobe_available=ffprobe_available(),
        ollama_status=ollama,
        gpu_status=gpu,
        whisper_ready=whisper_ready,
        disk_free_gb=get_disk_free_gb(),
        version="1.0.0"
    )
    return health.model_dump()


@router.get("/gpu-status")
async def get_gpu_status():
    """Get current GPU status."""
    return gpu_manager.get_status().model_dump()


@router.get("/ollama-status")
async def get_ollama_status():
    """Get Ollama/Moondream status."""
    return ollama_manager.get_status().model_dump()


@router.get("/settings")
async def get_settings():
    """Get current application settings."""
    from config import settings
    return {
        "whisper_model": settings.whisper_model,
        "whisper_device": settings.whisper_device,
        "ollama_host": settings.ollama_host,
        "ollama_model": settings.ollama_model,
        "frame_sample_rate": settings.frame_sample_rate,
        "min_clip_duration": settings.min_clip_duration,
        "max_clip_duration": settings.max_clip_duration,
        "target_clip_duration": settings.target_clip_duration,
        "max_clips": settings.max_clips,
        "output_width": settings.output_width,
        "output_height": settings.output_height,
        "sfx_enabled": settings.sfx_enabled,
        "sfx_volume": settings.sfx_volume,
    }


@router.post("/settings")
async def update_settings(data: dict):
    """Update application settings."""
    from config import settings
    allowed = [
        "whisper_model", "whisper_device", "ollama_model",
        "frame_sample_rate", "min_clip_duration", "max_clip_duration",
        "max_clips", "sfx_enabled", "sfx_volume"
    ]
    for key, val in data.items():
        if key in allowed:
            setattr(settings, key, val)
    return {"message": "Settings updated", "updated": list(data.keys())}
