"""
AI Gaming Clips Studio - FFmpeg Utilities
"""
import subprocess
import json
import shutil
from pathlib import Path
from typing import Optional, List
from utils.logging_config import logger


def _find_ffmpeg() -> tuple:
    """Find ffmpeg/ffprobe — bundled first, imageio_ffmpeg, then PATH."""
    base = Path(__file__).parent.parent / "assets" / "ffmpeg"
    bundled_ff = base / "ffmpeg.exe"
    bundled_fp = base / "ffprobe.exe"
    
    ff = str(bundled_ff) if bundled_ff.exists() else None
    fp = str(bundled_fp) if bundled_fp.exists() else None

    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            pass

    if not ff:
        ff = shutil.which("ffmpeg") or "ffmpeg"
    if not fp:
        # Check beside ffmpeg
        ff_path = Path(ff)
        candidate_fp = ff_path.parent / "ffprobe.exe"
        if candidate_fp.exists():
            fp = str(candidate_fp)
        else:
            fp = shutil.which("ffprobe") or "ffprobe"

    return str(ff), str(fp)


FFMPEG, FFPROBE = _find_ffmpeg()


def ffmpeg_available() -> bool:
    try:
        result = subprocess.run(
            [FFMPEG, "-version"], capture_output=True, timeout=10
        )
        return result.returncode == 0
    except Exception:
        return False


def ffprobe_available() -> bool:
    try:
        result = subprocess.run(
            [FFPROBE, "-version"], capture_output=True, timeout=10
        )
        return result.returncode == 0
    except Exception:
        return False


def run_ffmpeg(args: List[str], timeout: int = 300) -> tuple:
    cmd = [FFMPEG, "-y"] + args
    logger.debug(f"FFmpeg cmd: {' '.join(str(a) for a in cmd)}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr[-2000:]}")
            return False, result.stderr
        return True, result.stderr
    except subprocess.TimeoutExpired:
        return False, "FFmpeg timed out"
    except Exception as e:
        return False, str(e)


def get_video_info(filepath: str) -> Optional[dict]:
    cmd = [
        FFPROBE, "-v", "quiet", "-print_format", "json",
        "-show_streams", "-show_format", filepath
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
    except Exception as e:
        logger.warning(f"ffprobe execution failed, trying OpenCV fallback: {e}")

    # Fallback to OpenCV VideoCapture
    try:
        import cv2
        cap = cv2.VideoCapture(filepath)
        if not cap.isOpened():
            return None
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        fc = float(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = fc / fps if fps > 0 else 0.0
        cap.release()

        return {
            "format": {
                "duration": str(duration),
                "size": str(Path(filepath).stat().st_size)
            },
            "streams": [
                {
                    "codec_type": "video",
                    "codec_name": "h264",
                    "width": w,
                    "height": h,
                    "r_frame_rate": f"{int(fps)}/1",
                    "duration": str(duration)
                },
                {
                    "codec_type": "audio",
                    "codec_name": "aac"
                }
            ]
        }
    except Exception as cv_err:
        logger.error(f"OpenCV metadata fallback error: {cv_err}")
        return None


def extract_audio(video_path: str, audio_path: str, sample_rate: int = 16000) -> bool:
    success, _ = run_ffmpeg([
        "-i", video_path,
        "-vn", "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        "-ac", "1",
        audio_path
    ])
    return success


def extract_frame(video_path: str, timestamp: float, output_path: str, width: int = 640) -> bool:
    success, _ = run_ffmpeg([
        "-ss", str(timestamp),
        "-i", video_path,
        "-vframes", "1",
        "-vf", f"scale={width}:-1",
        output_path
    ])
    return success


def trim_video(video_path: str, start: float, duration: float, output_path: str) -> bool:
    success, _ = run_ffmpeg([
        "-ss", str(start),
        "-i", video_path,
        "-t", str(duration),
        "-c", "copy",
        output_path
    ])
    return success


def get_thumbnail(video_path: str, timestamp: float, output_path: str) -> bool:
    return extract_frame(video_path, timestamp, output_path, width=480)
