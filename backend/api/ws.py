"""
AI Gaming Clips Studio - WebSocket Progress API
"""
import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.analysis_pipeline import get_job
from utils.logging_config import logger

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/progress/{job_id}")
async def websocket_progress(websocket: WebSocket, job_id: str):
    """
    WebSocket endpoint that streams job progress updates.
    Sends updates every second until job is complete or failed.
    """
    await websocket.accept()
    logger.info(f"WebSocket connected for job {job_id}")

    try:
        last_progress = -1
        while True:
            job = get_job(job_id)
            if not job:
                await websocket.send_json({
                    "error": f"Job {job_id} not found",
                    "status": "not_found"
                })
                break

            progress_data = {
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

            # Only send if progress changed
            current_progress = job.progress.overall_progress
            if current_progress != last_progress:
                await websocket.send_json(progress_data)
                last_progress = current_progress

            if job.status.value in ["completed", "failed", "cancelled"]:
                # Send final update and close
                await websocket.send_json({**progress_data, "final": True})
                break

            await asyncio.sleep(0.5)

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for job {job_id}")
    except Exception as e:
        logger.error(f"WebSocket error for job {job_id}: {e}")
        try:
            await websocket.send_json({"error": str(e)})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
