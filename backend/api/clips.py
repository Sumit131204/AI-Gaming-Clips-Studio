"""
AI Gaming Clips Studio - Clips API
"""
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from services.analysis_pipeline import get_job
from models.schemas import ClipEdit, CaptionStyle
from utils.logging_config import logger

router = APIRouter(prefix="/api/clips", tags=["clips"])


@router.get("/{job_id}")
async def get_clips(job_id: str):
    """Get all generated clips for a job."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")

    return {
        "job_id": job_id,
        "candidates": [c.model_dump() for c in job.candidates],
        "selected_clips": [c.model_dump() for c in job.selected_clips],
        "rendered_clips": [c.model_dump() for c in job.rendered_clips],
    }


@router.get("/{job_id}/rendered")
async def get_rendered_clips(job_id: str):
    """Get rendered clips with metadata."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")
    return [c.model_dump() for c in job.rendered_clips]


@router.get("/{job_id}/thumbnail/{clip_index}")
async def get_clip_thumbnail(job_id: str, clip_index: int):
    """Serve a clip thumbnail."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if clip_index >= len(job.rendered_clips):
        raise HTTPException(404, "Clip not found")

    thumb = job.rendered_clips[clip_index].thumbnail_path
    if not thumb or not Path(thumb).exists():
        # Try candidate thumbnail
        if clip_index < len(job.candidates):
            thumb = job.candidates[clip_index].thumbnail_path

    if not thumb or not Path(thumb).exists():
        raise HTTPException(404, "Thumbnail not found")

    return FileResponse(thumb, media_type="image/jpeg")


@router.get("/{job_id}/video/{clip_index}")
async def stream_clip_video(job_id: str, clip_index: int):
    """Stream a rendered clip for preview."""
    job = get_job(job_id)
    if not job or clip_index >= len(job.rendered_clips):
        raise HTTPException(404, "Clip not found")

    clip_path = job.rendered_clips[clip_index].output_path
    if not Path(clip_path).exists():
        raise HTTPException(404, "Video file not found")

    return FileResponse(clip_path, media_type="video/mp4")


@router.put("/{job_id}/edit/{clip_index}")
async def update_clip_edit(job_id: str, clip_index: int, edit: ClipEdit):
    """Update clip edit parameters (captions, SFX, timing)."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if clip_index >= len(job.selected_clips):
        raise HTTPException(404, "Clip not found")

    job.selected_clips[clip_index] = edit
    logger.info(f"Updated clip edit {clip_index} for job {job_id}")
    return {"message": "Clip edit updated", "clip_index": clip_index}
