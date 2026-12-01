"""
AI Gaming Clips Studio - Upload API
"""
import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from utils.file_manager import generate_job_id, get_upload_path, validate_video_file
from utils.logging_config import logger

router = APIRouter(prefix="/api/upload", tags=["upload"])

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi"}
MAX_FILE_SIZE_GB = 20


@router.post("")
async def upload_video(file: UploadFile = File(...)):
    """Upload a gameplay video and return a job_id."""
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {suffix}. Use MP4, MOV, MKV, or AVI.")

    job_id = generate_job_id()
    # Sanitise filename
    safe_name = Path(file.filename).name
    dest_path = get_upload_path(job_id, safe_name)

    logger.info(f"Uploading {safe_name} → job {job_id}")
    total_bytes = 0

    try:
        with open(dest_path, "wb") as out:
            while chunk := await file.read(1024 * 1024):  # 1 MB chunks
                total_bytes += len(chunk)
                if total_bytes > MAX_FILE_SIZE_GB * 1024 * 1024 * 1024:
                    dest_path.unlink(missing_ok=True)
                    raise HTTPException(413, "File too large (max 20 GB)")
                out.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(500, f"Upload failed: {e}")

    size_mb = total_bytes / (1024 * 1024)
    logger.info(f"Upload complete: {size_mb:.1f} MB, job_id={job_id}")

    return {
        "job_id": job_id,
        "filename": safe_name,
        "size_mb": round(size_mb, 2),
        "filepath": str(dest_path),
        "message": "Upload successful"
    }
