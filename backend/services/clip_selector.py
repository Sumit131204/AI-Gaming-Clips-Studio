"""
AI Gaming Clips Studio - Clip Selector
Converts HighlightCandidate objects into ClipEdit objects with editing decisions.
"""
import os
from typing import List
from pathlib import Path
from utils.logging_config import logger
from utils.file_manager import get_temp_dir
from utils.ffmpeg_utils import get_thumbnail
from models.schemas import (
    HighlightCandidate, ClipEdit, Caption, SoundEffect,
    CaptionStyle, HighlightCategory, TranscriptSegment
)
from services.sound_effects import get_sfx_for_category, SFXLibrary


def build_clip_edits(
    candidates: List[HighlightCandidate],
    transcript: List[TranscriptSegment],
    video_path: str,
    job_id: str,
    sfx_library: SFXLibrary
) -> List[ClipEdit]:
    """Convert selected candidates into ClipEdit objects with captions and SFX."""
    clips = []
    for candidate in candidates:
        clip = _build_single_clip(candidate, transcript, video_path, job_id, sfx_library)
        clips.append(clip)
    return clips


def _build_single_clip(
    candidate: HighlightCandidate,
    transcript: List[TranscriptSegment],
    video_path: str,
    job_id: str,
    sfx_library: SFXLibrary
) -> ClipEdit:
    """Build a single ClipEdit from a candidate."""

    # Choose caption style based on category
    style_map = {
        HighlightCategory.FUNNY: CaptionStyle.BOLD_MEME,
        HighlightCategory.ACTION: CaptionStyle.VIRAL_GAMING,
        HighlightCategory.UNEXPECTED: CaptionStyle.VIRAL_GAMING,
        HighlightCategory.SUSPENSE: CaptionStyle.CINEMATIC,
        HighlightCategory.CINEMATIC: CaptionStyle.CLEAN_MINIMAL,
    }
    caption_style = style_map.get(candidate.category, CaptionStyle.VIRAL_GAMING)

    # Build captions from transcript
    captions = _build_captions(candidate, transcript, caption_style)

    # Build sound effects
    sound_effects = _build_sound_effects(candidate, sfx_library)

    # Determine crop_x (center by default; could be refined with motion data)
    crop_x = 0

    # Generate thumbnail
    temp_dir = get_temp_dir(job_id)
    thumb_path = str(temp_dir / f"thumb_{candidate.id}.jpg")
    thumb_time = candidate.start_time + (candidate.duration * 0.3)
    get_thumbnail(video_path, thumb_time, thumb_path)
    if Path(thumb_path).exists():
        candidate.thumbnail_path = thumb_path

    return ClipEdit(
        candidate_id=candidate.id,
        start_time=candidate.start_time,
        end_time=candidate.end_time,
        captions=captions,
        sound_effects=sound_effects,
        caption_style=caption_style,
        hook_text=candidate.hook_text,
        crop_x=crop_x,
        sfx_enabled=True,
        sfx_volume=0.4,
        original_audio_volume=1.0
    )


def _build_captions(
    candidate: HighlightCandidate,
    transcript: List[TranscriptSegment],
    style: CaptionStyle
) -> List[Caption]:
    """Build Caption objects from transcript segments within clip range."""
    captions = []
    clip_start = candidate.start_time
    clip_end = candidate.end_time

    for seg in transcript:
        if seg.end < clip_start or seg.start > clip_end:
            continue

        # Adjust timestamps to be relative to clip start
        rel_start = max(0.0, seg.start - clip_start)
        rel_end = min(clip_end - clip_start, seg.end - clip_start)

        # Find highlighted words (important/emotional words)
        highlighted = _find_highlighted_words(seg.text)

        captions.append(Caption(
            text=seg.text.strip(),
            start=round(rel_start, 3),
            end=round(rel_end, 3),
            style=style,
            highlighted_words=highlighted
        ))

    return captions


def _find_highlighted_words(text: str) -> List[str]:
    """Identify words that should be highlighted/emphasized."""
    emphasis_words = {
        "what", "no", "yes", "bro", "wait", "stop", "go", "run",
        "crazy", "insane", "fire", "police", "explosion", "crash",
        "oh", "dude", "wow", "help", "dead", "kill"
    }
    words = text.split()
    return [w for w in words if w.lower().strip("!?,.'\"") in emphasis_words]


def _build_sound_effects(
    candidate: HighlightCandidate,
    sfx_library: SFXLibrary
) -> List[SoundEffect]:
    """Select and place appropriate sound effects."""
    effects = []

    # Get SFX recommendations for this category
    sfx_list = get_sfx_for_category(candidate.category, sfx_library)

    for sfx_name, sfx_path, trigger_offset, effect_type in sfx_list:
        if not Path(sfx_path).exists():
            continue
        trigger_time = max(0.0, (candidate.duration * 0.1) + trigger_offset)
        effects.append(SoundEffect(
            name=sfx_name,
            filepath=sfx_path,
            trigger_time=trigger_time,
            volume=0.35,
            effect_type=effect_type
        ))

    return effects
