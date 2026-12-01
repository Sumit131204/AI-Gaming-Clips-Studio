"""
AI Gaming Clips Studio - Export API
"""
import os
import shutil
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from services.analysis_pipeline import get_job
from services.video_renderer import render_clip
from services.clip_selector import build_clip_edits
from services.sound_effects import SFXLibrary
from utils.logging_config import logger

router = APIRouter(prefix="/api/export", tags=["export"])


@router.post("/{job_id}/render-all")
async def re_render_all(job_id: str):
    """Re-render all clips with current edit settings."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if not job.selected_clips:
        raise HTTPException(400, "No clips selected for export")

    sfx_library = SFXLibrary()
    rendered = []
    for i, (candidate, clip_edit) in enumerate(
        zip(job.candidates[:len(job.selected_clips)], job.selected_clips)
    ):
        result = render_clip(
            candidate=candidate,
            clip_edit=clip_edit,
            video_path=job.video_path,
            job_id=job_id,
            clip_index=i
        )
        if result:
            rendered.append(result)

    job.rendered_clips = rendered
    return {"message": f"Re-rendered {len(rendered)} clips", "count": len(rendered)}


@router.get("/{job_id}/download/{clip_index}")
async def download_clip(job_id: str, clip_index: int):
    """Download a rendered clip."""
    job = get_job(job_id)
    if not job or clip_index >= len(job.rendered_clips):
        raise HTTPException(404, "Clip not found")

    clip = job.rendered_clips[clip_index]
    if not Path(clip.output_path).exists():
        raise HTTPException(404, "Video file not found")

    filename = f"GTA6_Short_{clip_index + 1}.mp4"
    return FileResponse(
        clip.output_path,
        media_type="video/mp4",
        filename=filename
    )


@router.get("/{job_id}/metadata/{clip_index}")
async def get_clip_metadata(job_id: str, clip_index: int):
    """Get YouTube metadata for a clip."""
    job = get_job(job_id)
    if not job or clip_index >= len(job.rendered_clips):
        raise HTTPException(404, "Clip not found")
    clip = job.rendered_clips[clip_index]
    return {
        "title": clip.title_suggestion,
        "description": clip.description_suggestion,
        "hashtags": clip.hashtags,
        "pinned_comment": clip.pinned_comment,
    }


@router.get("/{job_id}/open-folder")
async def open_output_folder(job_id: str):
    """Open the output folder in Windows Explorer."""
    from utils.file_manager import get_output_dir
    output_dir = get_output_dir(job_id)
    if not output_dir.exists():
        raise HTTPException(404, "Output folder not found")
    try:
        os.startfile(str(output_dir))
        return {"message": "Opened output folder", "path": str(output_dir)}
    except Exception as e:
        return {"message": f"Cannot open folder: {e}", "path": str(output_dir)}
