"""
AI Gaming Clips Studio - File Manager
"""
import os
import shutil
import uuid
from pathlib import Path
from utils.logging_config import logger

BASE_DIR = Path(__file__).parent.parent
UPLOADS_DIR = BASE_DIR / "uploads"
OUTPUTS_DIR = BASE_DIR / "outputs"
TEMP_DIR = BASE_DIR / "temp"

def ensure_directories():
    for _d in [UPLOADS_DIR, OUTPUTS_DIR, TEMP_DIR]:
        _d.mkdir(parents=True, exist_ok=True)

ensure_directories()


def generate_job_id() -> str:
    return str(uuid.uuid4()).replace("-", "")[:12]


def get_upload_path(job_id: str, filename: str) -> Path:
    job_dir = UPLOADS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    return job_dir / filename


def get_output_dir(job_id: str) -> Path:
    out = OUTPUTS_DIR / job_id
    out.mkdir(parents=True, exist_ok=True)
    return out


def get_temp_dir(job_id: str) -> Path:
    tmp = TEMP_DIR / job_id
    tmp.mkdir(parents=True, exist_ok=True)
    return tmp


def cleanup_temp(job_id: str):
    tmp = TEMP_DIR / job_id
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
        logger.info(f"Cleaned temp for job {job_id}")


def cleanup_job(job_id: str):
    cleanup_temp(job_id)
    up = UPLOADS_DIR / job_id
    if up.exists():
        shutil.rmtree(up, ignore_errors=True)


def get_disk_free_gb(path: str = "E:\\") -> float:
    try:
        usage = shutil.disk_usage(path)
        return round(usage.free / (1024 ** 3), 2)
    except Exception:
        try:
            usage = shutil.disk_usage("C:\\")
            return round(usage.free / (1024 ** 3), 2)
        except Exception:
            return 0.0


def validate_video_file(filepath: str) -> tuple:
    path = Path(filepath)
    if not path.exists():
        return False, "File does not exist"
    suffix = path.suffix.lower()
    if suffix not in [".mp4", ".mov", ".mkv", ".avi"]:
        return False, f"Unsupported format: {suffix}"
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb < 1:
        return False, "File too small (< 1 MB)"
    if size_mb > 50 * 1024:
        return False, "File too large (> 50 GB)"
    return True, "OK"
