"""
AI Gaming Clips Studio - Configuration
"""
import os
from pathlib import Path
try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseModel as BaseSettings

# Base paths
BASE_DIR = Path(__file__).parent
UPLOADS_DIR = BASE_DIR / "uploads"
OUTPUTS_DIR = BASE_DIR / "outputs"
TEMP_DIR = BASE_DIR / "temp"
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
SFX_DIR = ASSETS_DIR / "sound_effects"
FFMPEG_DIR = ASSETS_DIR / "ffmpeg"

# FFmpeg paths
FFMPEG_PATH = str(FFMPEG_DIR / "ffmpeg.exe")
FFPROBE_PATH = str(FFMPEG_DIR / "ffprobe.exe")

# Ensure dirs exist
for d in [UPLOADS_DIR, OUTPUTS_DIR, TEMP_DIR, FONTS_DIR, SFX_DIR]:
    d.mkdir(parents=True, exist_ok=True)

class Settings(BaseSettings):
    # API
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = True

    # GPU
    prefer_gpu: bool = True
    max_vram_mb: int = 3500   # leave headroom on 4GB card
    gpu_fallback_to_cpu: bool = True

    # Whisper
    whisper_model: str = "small.en"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"

    # Ollama
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "moondream"
    ollama_timeout: int = 60

    # Analysis
    frame_sample_rate: float = 2.0        # seconds between sampled frames
    min_clip_duration: int = 30
    max_clip_duration: int = 45
    target_clip_duration: int = 38
    max_clips: int = 5

    # Output
    output_width: int = 1080
    output_height: int = 1920
    output_fps: int = 30
    output_video_codec: str = "libx264"
    output_audio_codec: str = "aac"
    output_crf: int = 23

    # Sound effects
    sfx_enabled: bool = True
    sfx_volume: float = 0.4
    original_audio_volume: float = 1.0

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
