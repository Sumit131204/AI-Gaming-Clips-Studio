"""
AI Gaming Clips Studio - Analysis API
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from services.analysis_pipeline import start_analysis, get_job, get_all_jobs
from utils.logging_config import logger

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/start/{job_id}")
async def start_analysis_route(job_id: str):
    """Start the AI analysis pipeline for an uploaded video."""
    # Find the uploaded file
    from utils.file_manager import UPLOADS_DIR
    job_dir = UPLOADS_DIR / job_id
    if not job_dir.exists():
        raise HTTPException(404, f"Job {job_id} not found")

    video_files = list(job_dir.glob("*.mp4")) + list(job_dir.glob("*.mov")) + \
                  list(job_dir.glob("*.mkv")) + list(job_dir.glob("*.avi"))
    if not video_files:
        raise HTTPException(404, "No video file found for this job")

    video_path = str(video_files[0])

    # Check if already running
    existing = get_job(job_id)
    if existing and existing.status.value in ["running", "completed"]:
        return {"job_id": job_id, "status": existing.status.value, "message": "Job already exists"}

    logger.info(f"Starting analysis for job {job_id}: {video_path}")
    job = start_analysis(job_id, video_path)

    return {
        "job_id": job_id,
        "status": job.status.value,
        "message": "Analysis started"
    }


@router.get("/status/{job_id}")
async def get_analysis_status(job_id: str):
    """Get current progress of an analysis job."""
    job = get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job {job_id} not found")

    return {
        "job_id": job_id,
        "status": job.status.value,
        "stage": job.progress.stage.value,
        "stage_progress": job.progress.stage_progress,
        "overall_progress": job.progress.overall_progress,
        "message": job.progress.message,
        "error": job.progress.error,
        "candidates_count": len(job.candidates),
        "rendered_clips_count": len(job.rendered_clips),
    }


@router.get("/jobs")
async def list_jobs():
    """List all analysis jobs."""
    jobs = get_all_jobs()
    return [
        {
            "job_id": jid,
            "status": j.status.value,
            "overall_progress": j.progress.overall_progress,
            "filename": Path(j.video_path).name if j.video_path else "",
            "clips_count": len(j.rendered_clips),
        }
        for jid, j in jobs.items()
    ]
