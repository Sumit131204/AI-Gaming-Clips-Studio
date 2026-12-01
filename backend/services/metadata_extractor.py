"""
AI Gaming Clips Studio - Metadata Extractor
"""
from pathlib import Path
from typing import Optional
from utils.ffmpeg_utils import get_video_info, get_thumbnail
from utils.file_manager import get_temp_dir
from models.schemas import VideoMetadata
from utils.logging_config import logger


def extract_metadata(video_path: str, job_id: str) -> Optional[VideoMetadata]:
    info = get_video_info(video_path)
    if not info:
        return None

    streams = info.get("streams", [])
    fmt = info.get("format", {})

    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if not video_stream:
        logger.error("No video stream found in file")
        return None

    duration = float(fmt.get("duration", 0))
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    fps_str = video_stream.get("r_frame_rate", "30/1")
    try:
        num, den = fps_str.split("/")
        fps = float(num) / float(den)
    except Exception:
        fps = 30.0

    file_size = Path(video_path).stat().st_size / (1024 * 1024)
    video_codec = video_stream.get("codec_name", "")
    audio_codec = audio_stream.get("codec_name", "") if audio_stream else ""

    # Generate thumbnail at 10% of video duration
    thumb_time = max(1.0, duration * 0.1)
    temp_dir = get_temp_dir(job_id)
    thumb_path = str(temp_dir / "thumbnail.jpg")
    success = get_thumbnail(video_path, thumb_time, thumb_path)

    return VideoMetadata(
        filename=Path(video_path).name,
        filepath=video_path,
        duration=duration,
        width=width,
        height=height,
        fps=fps,
        file_size_mb=round(file_size, 2),
        video_codec=video_codec,
        audio_codec=audio_codec,
        has_audio=audio_stream is not None,
        thumbnail_path=thumb_path if success and Path(thumb_path).exists() else None
    )
