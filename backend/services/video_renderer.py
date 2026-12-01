"""
AI Gaming Clips Studio - Video Renderer
Final rendering pipeline: trim → reframe → captions → SFX mix → export.
"""
import os
import shutil
import uuid
from pathlib import Path
from typing import List, Optional, Callable
from utils.logging_config import logger
from utils.file_manager import get_temp_dir, get_output_dir
from utils.ffmpeg_utils import run_ffmpeg, FFMPEG
from models.schemas import ClipEdit, RenderedClip, HighlightCandidate
from services.video_reframer import reframe_to_vertical
from services.caption_generator import add_captions_to_video


def render_clip(
    candidate: HighlightCandidate,
    clip_edit: ClipEdit,
    video_path: str,
    job_id: str,
    clip_index: int,
    callback: Optional[Callable[[float], None]] = None
) -> Optional[RenderedClip]:
    """
    Full rendering pipeline for one clip.
    Steps:
      1. Reframe to 9:16 vertical (includes trim)
      2. Add captions
      3. Mix sound effects
      4. Final output
    """
    temp_dir = get_temp_dir(job_id)
    output_dir = get_output_dir(job_id)

    clip_id = str(uuid.uuid4())[:8]
    stage1 = str(temp_dir / f"stage1_{clip_index}.mp4")
    stage2 = str(temp_dir / f"stage2_{clip_index}.mp4")
    final_name = f"clip_{clip_index + 1:02d}_{candidate.category.value}.mp4"
    final_path = str(output_dir / final_name)

    duration = clip_edit.end_time - clip_edit.start_time

    # ── STAGE 1: Reframe to vertical ──────────────────────────────────────
    logger.info(f"[Clip {clip_index+1}] Stage 1: Reframe to 9:16")
    if callback:
        callback(10)
    success = reframe_to_vertical(
        input_path=video_path,
        output_path=stage1,
        start_time=clip_edit.start_time,
        duration=duration,
        crop_x_offset=clip_edit.crop_x,
    )
    if not success or not Path(stage1).exists():
        logger.error(f"[Clip {clip_index+1}] Reframe failed")
        return None

    if callback:
        callback(40)

    # ── STAGE 2: Add captions ──────────────────────────────────────────────
    logger.info(f"[Clip {clip_index+1}] Stage 2: Add captions ({len(clip_edit.captions)} segments)")
    success = add_captions_to_video(
        input_path=stage1,
        output_path=stage2,
        captions=clip_edit.captions,
        style=clip_edit.caption_style,
        job_id=job_id
    )
    if not success or not Path(stage2).exists():
        logger.warning(f"[Clip {clip_index+1}] Caption stage failed, using stage1")
        shutil.copy2(stage1, stage2)

    if callback:
        callback(70)

    # ── STAGE 3: Mix sound effects ─────────────────────────────────────────
    if clip_edit.sfx_enabled and clip_edit.sound_effects:
        logger.info(f"[Clip {clip_index+1}] Stage 3: Mixing {len(clip_edit.sound_effects)} SFX")
        sfx_success = _mix_sound_effects(
            input_path=stage2,
            output_path=final_path,
            sound_effects=clip_edit.sound_effects,
            sfx_volume=clip_edit.sfx_volume,
            original_audio_volume=clip_edit.original_audio_volume
        )
        if not sfx_success:
            logger.warning(f"[Clip {clip_index+1}] SFX mix failed, using captioned video")
            shutil.copy2(stage2, final_path)
    else:
        logger.info(f"[Clip {clip_index+1}] Stage 3: No SFX, copying")
        shutil.copy2(stage2, final_path)

    if callback:
        callback(95)

    # Clean stage files
    for f in [stage1, stage2]:
        if Path(f).exists():
            try:
                os.remove(f)
            except Exception:
                pass

    if not Path(final_path).exists():
        logger.error(f"[Clip {clip_index+1}] Final output not created")
        return None

    file_size = Path(final_path).stat().st_size / (1024 * 1024)

    # Generate thumbnail for rendered clip
    thumb_path = str(output_dir / f"thumb_{clip_index + 1:02d}.jpg")
    _extract_thumbnail(final_path, thumb_path)

    # Generate metadata
    title, description, hashtags = _generate_metadata(candidate)

    if callback:
        callback(100)

    logger.info(f"[Clip {clip_index+1}] Rendered: {final_path} ({file_size:.1f} MB)")

    return RenderedClip(
        id=clip_id,
        candidate_id=candidate.id,
        output_path=final_path,
        thumbnail_path=thumb_path if Path(thumb_path).exists() else None,
        duration=duration,
        file_size_mb=round(file_size, 2),
        title_suggestion=title,
        description_suggestion=description,
        hashtags=hashtags,
        pinned_comment="🎮 Drop a like if this made you laugh! Subscribe for more GTA moments!"
    )


def _mix_sound_effects(
    input_path: str,
    output_path: str,
    sound_effects: list,
    sfx_volume: float = 0.4,
    original_audio_volume: float = 1.0
) -> bool:
    """Mix sound effects into video using FFmpeg amix/adelay."""
    # Build filter complex
    n_sfx = len(sound_effects)
    inputs = ["-i", input_path]
    for sfx in sound_effects:
        inputs += ["-i", sfx.filepath]

    filter_parts = []
    # Original audio
    filter_parts.append(f"[0:a]volume={original_audio_volume}[orig]")

    # Each SFX with delay
    for i, sfx in enumerate(sound_effects):
        delay_ms = int(sfx.trigger_time * 1000)
        filter_parts.append(
            f"[{i+1}:a]volume={sfx.volume * sfx_volume},adelay={delay_ms}|{delay_ms}[sfx{i}]"
        )

    # Mix all
    mix_inputs = "[orig]" + "".join(f"[sfx{i}]" for i in range(n_sfx))
    filter_parts.append(f"{mix_inputs}amix=inputs={n_sfx + 1}:duration=first:dropout_transition=0[audio_out]")

    filter_complex = ";".join(filter_parts)

    args = inputs + [
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[audio_out]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_path
    ]

    success, err = run_ffmpeg(args, timeout=300)
    if not success:
        logger.error(f"SFX mix error: {err[-500:]}")
    return success


def _extract_thumbnail(video_path: str, output_path: str):
    run_ffmpeg([
        "-ss", "2",
        "-i", video_path,
        "-vframes", "1",
        "-vf", "scale=540:-1",
        output_path
    ], timeout=30)


def _generate_metadata(candidate: HighlightCandidate) -> tuple:
    """Generate YouTube Shorts metadata based on the highlight."""
    category_meta = {
        "action": (
            "GTA 6 CHAOS 🔥 | {hook}",
            "Watch this insane GTA 6 moment! Like and subscribe for more highlights.",
            ["#GTA6", "#GTA6Clips", "#GTAHighlights", "#GamingShorts", "#GTA6Moments"]
        ),
        "funny": (
            "GTA 6 NPCs ARE WILD 😭 | {hook}",
            "GTA 6 never fails to deliver the funniest moments! Subscribe for more!",
            ["#GTA6Funny", "#GTANPCs", "#GamingFails", "#GTA6", "#FunnyGaming"]
        ),
        "unexpected": (
            "DIDN'T SEE THIS COMING 😱 | GTA 6",
            "This unexpected GTA 6 moment will blow your mind! Drop a like!",
            ["#GTA6", "#GamingMoments", "#Unexpected", "#GTA6Clips", "#GamingShorts"]
        ),
        "suspense": (
            "THE MOST TENSE GTA 6 MOMENT 😰",
            "Can't believe this happened in GTA 6! Like for more intense moments!",
            ["#GTA6", "#GTATense", "#GamingShorts", "#GTA6Highlights", "#Gaming"]
        ),
        "cinematic": (
            "GTA 6 IS BEAUTIFUL 🎮",
            "GTA 6's open world never ceases to amaze. Subscribe for more!",
            ["#GTA6", "#GTA6Cinematic", "#GamingShorts", "#OpenWorld", "#GTA6Gameplay"]
        ),
    }

    cat = candidate.category.value
    title_tmpl, desc, hashtags = category_meta.get(cat, category_meta["action"])
    title = title_tmpl.format(hook=candidate.hook_text or "MUST WATCH")
    return title, desc, hashtags
