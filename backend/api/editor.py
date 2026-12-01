"""
AI Gaming Clips Studio - Editor API
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from services.analysis_pipeline import get_job
from services.video_renderer import render_clip
from services.sound_effects import SFXLibrary
from models.schemas import ClipEdit
from utils.logging_config import logger

router = APIRouter(prefix="/api/editor", tags=["editor"])


@router.get("/{job_id}/{clip_index}")
async def get_clip_for_editing(job_id: str, clip_index: int):
    """Get full clip data for the editor."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    result = {}
    if clip_index < len(job.candidates):
        result["candidate"] = job.candidates[clip_index].model_dump()
    if clip_index < len(job.selected_clips):
        result["edit"] = job.selected_clips[clip_index].model_dump()
    if clip_index < len(job.rendered_clips):
        result["rendered"] = job.rendered_clips[clip_index].model_dump()

    return result


@router.post("/{job_id}/{clip_index}/re-render")
async def re_render_single_clip(job_id: str, clip_index: int):
    """Re-render a single clip with current edit settings."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if clip_index >= len(job.selected_clips):
        raise HTTPException(404, "Clip not found")

    # Find matching candidate
    candidate_id = job.selected_clips[clip_index].candidate_id
    candidate = next((c for c in job.candidates if c.id == candidate_id), None)
    if not candidate:
        raise HTTPException(404, "Candidate not found")

    sfx_library = SFXLibrary()
    rendered = render_clip(
        candidate=candidate,
        clip_edit=job.selected_clips[clip_index],
        video_path=job.video_path,
        job_id=job_id,
        clip_index=clip_index
    )

    if rendered:
        if clip_index < len(job.rendered_clips):
            job.rendered_clips[clip_index] = rendered
        else:
            job.rendered_clips.append(rendered)
        return {"message": "Clip re-rendered", "clip": rendered.model_dump()}
    else:
        raise HTTPException(500, "Re-render failed")


@router.get("/{job_id}/sfx-library")
async def get_sfx_library(job_id: str):
    """Get available sound effects."""
    sfx_library = SFXLibrary()
    return {"effects": sfx_library.list_all()}
