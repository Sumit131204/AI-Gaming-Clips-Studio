"""
AI Gaming Clips Studio - Analysis Pipeline Orchestrator
Runs all processing stages in sequence, updating job progress.
"""
import asyncio
import time
import threading
from pathlib import Path
from typing import Dict, Callable, Optional
from utils.logging_config import logger
from utils.file_manager import get_temp_dir, get_output_dir
from utils.ffmpeg_utils import extract_audio
from models.schemas import (
    AnalysisJob, JobStatus, ProcessingStage, ProcessingProgress,
    HighlightCandidate
)
from services.metadata_extractor import extract_metadata
from services.audio_analyzer import analyze_audio
from services.transcription import transcription_service
from services.scene_detector import detect_scenes
from services.frame_extractor import extract_frames_at_intervals
from services.visual_analyzer import analyze_frames
from services.highlight_detector import detect_highlights
from services.highlight_scorer import score_and_select, refine_scores
from services.clip_selector import build_clip_edits
from services.sound_effects import SFXLibrary
from services.video_renderer import render_clip
from services.gpu_manager import gpu_manager

# Global job store (in-memory; persists while backend is running)
_jobs: Dict[str, AnalysisJob] = {}
_job_lock = threading.Lock()


def get_job(job_id: str) -> Optional[AnalysisJob]:
    return _jobs.get(job_id)


def get_all_jobs() -> Dict[str, AnalysisJob]:
    return dict(_jobs)


def _update_progress(job: AnalysisJob, stage: ProcessingStage, pct: float, msg: str):
    stage_weights = {
        ProcessingStage.METADATA: 5,
        ProcessingStage.AUDIO_EXTRACT: 5,
        ProcessingStage.TRANSCRIPTION: 15,
        ProcessingStage.SCENE_DETECT: 10,
        ProcessingStage.FRAME_EXTRACT: 10,
        ProcessingStage.VISUAL_ANALYSIS: 20,
        ProcessingStage.HIGHLIGHT_RANK: 10,
        ProcessingStage.CLIP_SELECT: 5,
        ProcessingStage.CAPTION_GEN: 5,
        ProcessingStage.SFX_PLACE: 5,
        ProcessingStage.RENDER: 10,
    }
    stages_order = list(stage_weights.keys())
    try:
        stage_idx = stages_order.index(stage)
    except ValueError:
        stage_idx = 0

    completed_weight = sum(stage_weights[s] for s in stages_order[:stage_idx])
    current_weight = stage_weights.get(stage, 5) * (pct / 100)
    overall = min(99, completed_weight + current_weight)

    job.progress.stage = stage
    job.progress.stage_progress = pct
    job.progress.overall_progress = overall
    job.progress.message = msg
    job.progress.updated_at = time.time()
    logger.info(f"[{job.job_id}] {stage.value} {pct:.0f}% — {msg}")


def run_analysis_pipeline(job_id: str, video_path: str):
    """
    Main analysis pipeline — runs in a background thread.
    """
    with _job_lock:
        job = _jobs.get(job_id)
        if not job:
            return

    job.status = JobStatus.RUNNING
    temp_dir = get_temp_dir(job_id)
    sfx_library = SFXLibrary()

    try:
        # ── STAGE 1: Metadata ──────────────────────────────────────────────
        _update_progress(job, ProcessingStage.METADATA, 50, "Extracting video metadata...")
        metadata = extract_metadata(video_path, job_id)
        if not metadata:
            raise RuntimeError("Failed to extract video metadata. Is FFmpeg installed?")
        job.metadata = metadata
        _update_progress(job, ProcessingStage.METADATA, 100,
                         f"Video: {metadata.width}x{metadata.height} {metadata.duration:.1f}s")

        # ── STAGE 2: Audio Extraction ──────────────────────────────────────
        _update_progress(job, ProcessingStage.AUDIO_EXTRACT, 10, "Extracting audio track...")
        audio_path = str(temp_dir / "audio.wav")
        if metadata.has_audio:
            success = extract_audio(video_path, audio_path)
            if not success:
                logger.warning("Audio extraction failed — continuing without audio analysis")
                audio_path = None
        else:
            audio_path = None
        _update_progress(job, ProcessingStage.AUDIO_EXTRACT, 100,
                         "Audio extracted" if audio_path else "No audio track found")

        # ── STAGE 3: Transcription ─────────────────────────────────────────
        transcript = []
        if audio_path and Path(audio_path).exists():
            _update_progress(job, ProcessingStage.TRANSCRIPTION, 10, "Transcribing speech with Whisper...")
            device = gpu_manager.recommend_device(required_mb=1500)
            transcript = transcription_service.transcribe(
                audio_path=audio_path,
                model_name="small.en",
                device=device,
                callback=lambda p: _update_progress(
                    job, ProcessingStage.TRANSCRIPTION, p, f"Transcribing... {p:.0f}%"
                )
            )
            transcription_service.unload()  # free memory
        _update_progress(job, ProcessingStage.TRANSCRIPTION, 100,
                         f"Transcription: {len(transcript)} segments")

        # ── STAGE 4: Scene Detection ───────────────────────────────────────
        _update_progress(job, ProcessingStage.SCENE_DETECT, 10, "Detecting scene changes...")
        scene_changes = detect_scenes(
            video_path=video_path,
            callback=lambda p: _update_progress(
                job, ProcessingStage.SCENE_DETECT, p, f"Scene detection... {p:.0f}%"
            )
        )
        _update_progress(job, ProcessingStage.SCENE_DETECT, 100,
                         f"Found {len(scene_changes)} scene changes")

        # ── STAGE 5: Frame Extraction ──────────────────────────────────────
        _update_progress(job, ProcessingStage.FRAME_EXTRACT, 10, "Extracting sample frames...")
        frames = extract_frames_at_intervals(
            video_path=video_path,
            job_id=job_id,
            interval_seconds=2.0,
            callback=lambda p: _update_progress(
                job, ProcessingStage.FRAME_EXTRACT, p, f"Extracting frames... {p:.0f}%"
            )
        )
        _update_progress(job, ProcessingStage.FRAME_EXTRACT, 100,
                         f"Extracted {len(frames)} frames")

        # ── STAGE 6: Audio Analysis ────────────────────────────────────────
        _update_progress(job, ProcessingStage.VISUAL_ANALYSIS, 5, "Analyzing audio energy...")
        audio_segments, audio_peaks = [], []
        if audio_path and Path(audio_path).exists():
            audio_segments, audio_peaks = analyze_audio(
                audio_path=audio_path,
                callback=lambda p: _update_progress(
                    job, ProcessingStage.VISUAL_ANALYSIS, int(5 + p * 0.2),
                    f"Audio analysis... {p:.0f}%"
                )
            )

        # ── STAGE 6b: Visual Analysis ──────────────────────────────────────
        _update_progress(job, ProcessingStage.VISUAL_ANALYSIS, 25, "Analyzing frames with AI...")
        frame_analyses = analyze_frames(
            frames=frames,
            use_ollama=True,
            callback=lambda p: _update_progress(
                job, ProcessingStage.VISUAL_ANALYSIS, int(25 + p * 0.7),
                f"Visual AI analysis... {p:.0f}%"
            )
        )
        _update_progress(job, ProcessingStage.VISUAL_ANALYSIS, 100,
                         f"Analyzed {len(frame_analyses)} frames")

        # ── STAGE 7: Highlight Detection & Ranking ─────────────────────────
        _update_progress(job, ProcessingStage.HIGHLIGHT_RANK, 10, "Detecting highlights...")
        candidates = detect_highlights(
            duration=metadata.duration,
            audio_segments=audio_segments,
            audio_peaks=audio_peaks,
            transcript=transcript,
            scene_changes=scene_changes,
            frame_analyses=frame_analyses,
            callback=lambda p: _update_progress(
                job, ProcessingStage.HIGHLIGHT_RANK, p, f"Finding highlights... {p:.0f}%"
            )
        )
        candidates = refine_scores(candidates)
        _update_progress(job, ProcessingStage.HIGHLIGHT_RANK, 100,
                         f"Found {len(candidates)} highlight candidates")

        # ── STAGE 8: Clip Selection ────────────────────────────────────────
        _update_progress(job, ProcessingStage.CLIP_SELECT, 50, "Selecting best clips...")
        selected = score_and_select(candidates, max_clips=5)
        job.candidates = candidates
        _update_progress(job, ProcessingStage.CLIP_SELECT, 100,
                         f"Selected {len(selected)} clips")

        if not selected:
            raise RuntimeError("No highlight candidates found in this video")

        # ── STAGE 9: Caption & SFX planning ───────────────────────────────
        _update_progress(job, ProcessingStage.CAPTION_GEN, 50, "Preparing captions and effects...")
        clip_edits = build_clip_edits(
            candidates=selected,
            transcript=transcript,
            video_path=video_path,
            job_id=job_id,
            sfx_library=sfx_library
        )
        job.selected_clips = clip_edits
        _update_progress(job, ProcessingStage.CAPTION_GEN, 100,
                         f"Prepared {len(clip_edits)} clip edits")

        # ── STAGE 10: Rendering ────────────────────────────────────────────
        rendered_clips = []
        total_clips = len(clip_edits)
        for i, (candidate, clip_edit) in enumerate(zip(selected, clip_edits)):
            _update_progress(
                job, ProcessingStage.RENDER,
                int((i / total_clips) * 90),
                f"Rendering clip {i+1}/{total_clips}..."
            )
            rendered = render_clip(
                candidate=candidate,
                clip_edit=clip_edit,
                video_path=video_path,
                job_id=job_id,
                clip_index=i,
                callback=lambda p: None
            )
            if rendered:
                rendered_clips.append(rendered)
                logger.info(f"Clip {i+1} rendered successfully")
            else:
                logger.error(f"Clip {i+1} rendering failed")
                job.error_log.append(f"Clip {i+1} failed to render")

        job.rendered_clips = rendered_clips
        _update_progress(job, ProcessingStage.RENDER, 100,
                         f"Rendered {len(rendered_clips)}/{total_clips} clips")

        # ── DONE ───────────────────────────────────────────────────────────
        job.progress.stage = ProcessingStage.DONE
        job.progress.overall_progress = 100
        job.progress.message = f"Complete! {len(rendered_clips)} clips ready."
        job.status = JobStatus.COMPLETED
        logger.info(f"Job {job_id} completed: {len(rendered_clips)} clips rendered")

    except Exception as e:
        logger.error(f"Pipeline error for job {job_id}: {e}", exc_info=True)
        job.status = JobStatus.FAILED
        job.progress.error = str(e)
        job.progress.message = f"Error: {e}"
        job.error_log.append(str(e))


def start_analysis(job_id: str, video_path: str) -> AnalysisJob:
    """Create and start an analysis job in a background thread."""
    progress = ProcessingProgress(
        job_id=job_id,
        status=JobStatus.PENDING,
        stage=ProcessingStage.METADATA,
        stage_progress=0,
        overall_progress=0,
        message="Starting analysis..."
    )
    job = AnalysisJob(
        job_id=job_id,
        video_path=video_path,
        status=JobStatus.PENDING,
        progress=progress
    )
    with _job_lock:
        _jobs[job_id] = job

    thread = threading.Thread(
        target=run_analysis_pipeline,
        args=(job_id, video_path),
        daemon=True
    )
    thread.start()
    return job
