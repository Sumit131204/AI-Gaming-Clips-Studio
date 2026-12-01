"""
AI Gaming Clips Studio - Highlight Detector
Two-pass detection system for finding entertaining gameplay moments.
"""
import uuid
from typing import List, Tuple, Optional, Callable
import numpy as np
from utils.logging_config import logger
from models.schemas import (
    HighlightCandidate, HighlightCategory,
    AudioSegment, TranscriptSegment, SceneChange, FrameAnalysis
)
from services.audio_analyzer import get_audio_intensity_at


# Minimum gap between highlights (seconds)
MIN_HIGHLIGHT_GAP = 15.0
# Context to add before and after a detected moment
CONTEXT_BEFORE = 8.0
CONTEXT_AFTER = 10.0


def detect_highlights(
    duration: float,
    audio_segments: List[AudioSegment],
    audio_peaks: List[float],
    transcript: List[TranscriptSegment],
    scene_changes: List[SceneChange],
    frame_analyses: List[FrameAnalysis],
    min_clip_duration: int = 30,
    max_clip_duration: int = 45,
    callback: Optional[Callable[[float], None]] = None
) -> List[HighlightCandidate]:
    """
    Two-pass highlight detection algorithm.
    Pass 1: Gather candidate timestamps from all signals.
    Pass 2: Merge overlapping candidates and generate final candidates.
    """
    logger.info("Starting two-pass highlight detection")

    # ── PASS 1: Collect candidate moments ─────────────────────────────────
    candidate_timestamps: List[Tuple[float, str, float]] = []  # (time, reason, raw_score)

    # 1a. Audio peaks
    for t in audio_peaks:
        if 5.0 < t < duration - 5.0:
            intensity = get_audio_intensity_at(audio_segments, t)
            candidate_timestamps.append((t, "audio_peak", intensity * 60))

    # 1b. Scene changes (rapid scene changes = potential action)
    if scene_changes:
        # Cluster scene changes — many rapid changes = exciting section
        sc_times = [sc.timestamp for sc in scene_changes]
        for i in range(len(sc_times) - 1):
            gap = sc_times[i + 1] - sc_times[i]
            if gap < 3.0 and 5.0 < sc_times[i] < duration - 5.0:
                candidate_timestamps.append((sc_times[i], "rapid_scene_change", 55))

    # 1c. Visual frame analysis
    for frame in frame_analyses:
        t = frame.timestamp
        if t < 5.0 or t > duration - 5.0:
            continue
        frame_score = 0.0
        reason = "visual"
        if frame.explosion:
            frame_score = 85
            reason = "explosion_detected"
        elif frame.vehicle_crash:
            frame_score = 75
            reason = "vehicle_crash"
        elif frame.action_detected and frame.police_present:
            frame_score = 70
            reason = "police_action"
        elif frame.funny_moment:
            frame_score = 65
            reason = "funny_moment"
        elif frame.action_detected:
            frame_score = 55
            reason = "action_detected"
        elif frame.unusual_event:
            frame_score = 50
            reason = "unusual_event"
        elif frame.motion_score > 0.6:
            frame_score = 40
            reason = "high_motion"

        if frame_score > 0:
            candidate_timestamps.append((t, reason, frame_score))

    # 1d. Interesting speech
    interesting_words = [
        "what", "oh no", "oh my", "bro", "dude", "crazy", "insane",
        "unbelievable", "help", "run", "police", "explosion", "crash"
    ]
    for seg in transcript:
        low = seg.text.lower()
        if any(w in low for w in interesting_words):
            score = 50
            if "!" in seg.text:
                score += 15
            if any(c.isupper() for c in seg.text[1:]):
                score += 10
            candidate_timestamps.append((seg.start, "interesting_speech", score))

    if callback:
        callback(40)

    logger.info(f"Pass 1 found {len(candidate_timestamps)} raw candidates")

    # ── PASS 2: Merge, score, and build candidates ─────────────────────────
    if not candidate_timestamps:
        logger.warning("No candidates found — generating fallback candidates from audio peaks")
        candidate_timestamps = _generate_fallback_candidates(duration, audio_segments)

    candidates = _merge_and_build(
        candidate_timestamps, duration,
        audio_segments, transcript, frame_analyses,
        min_clip_duration, max_clip_duration
    )

    if callback:
        callback(100)

    logger.info(f"Pass 2 built {len(candidates)} highlight candidates")
    return candidates


def _generate_fallback_candidates(
    duration: float, audio_segments: List[AudioSegment]
) -> List[Tuple[float, str, float]]:
    """When no signals fire, divide video into sections and score by audio."""
    section_count = min(10, int(duration / 60))
    if section_count < 1:
        section_count = 3
    step = duration / section_count
    result = []
    for i in range(section_count):
        t = step * i + step * 0.4
        intensity = get_audio_intensity_at(audio_segments, t) if audio_segments else 0.3
        result.append((t, "fallback_section", 30 + intensity * 30))
    return result


def _merge_and_build(
    raw: List[Tuple[float, str, float]],
    duration: float,
    audio_segments: List[AudioSegment],
    transcript: List[TranscriptSegment],
    frame_analyses: List[FrameAnalysis],
    min_dur: int,
    max_dur: int
) -> List[HighlightCandidate]:
    """Cluster nearby raw candidates and build HighlightCandidate objects."""

    # Sort by time
    raw_sorted = sorted(raw, key=lambda x: x[0])

    # Cluster timestamps within 15s of each other
    clusters: List[List[Tuple[float, str, float]]] = []
    for item in raw_sorted:
        t, reason, score = item
        placed = False
        for cluster in clusters:
            cluster_center = np.mean([x[0] for x in cluster])
            if abs(t - cluster_center) < MIN_HIGHLIGHT_GAP:
                cluster.append(item)
                placed = True
                break
        if not placed:
            clusters.append([item])

    candidates = []
    for cluster in clusters:
        # Best timestamp in cluster
        best = max(cluster, key=lambda x: x[2])
        center_time = best[0]
        top_reason = best[1]
        raw_score = best[2]

        # Determine start/end with context
        start = max(0.0, center_time - CONTEXT_BEFORE)
        end = min(duration, center_time + CONTEXT_AFTER)

        # Clamp to clip duration limits
        clip_dur = end - start
        if clip_dur < min_dur:
            end = min(duration, start + min_dur)
        if end - start > max_dur:
            end = start + max_dur

        # Determine category
        category = _classify_category(top_reason, cluster)

        # Build multi-signal score
        audio_score = get_audio_intensity_at(audio_segments, center_time) * 100
        visual_score = _get_visual_score(frame_analyses, center_time) * 100
        speech_score = _get_speech_score(transcript, center_time) * 100

        # Category-based bonus
        category_bonus = {
            HighlightCategory.ACTION: 10,
            HighlightCategory.FUNNY: 12,
            HighlightCategory.UNEXPECTED: 8,
            HighlightCategory.SUSPENSE: 6,
            HighlightCategory.CINEMATIC: 4,
        }.get(category, 0)

        # Weighted composite score
        composite = (
            raw_score * 0.35 +
            audio_score * 0.20 +
            visual_score * 0.25 +
            speech_score * 0.10 +
            category_bonus * 0.10
        )
        composite = min(100.0, max(0.0, composite))

        # Description and hook
        description = _build_description(top_reason, category)
        hook = _generate_hook(category, top_reason)

        # Transcript text for this clip
        transcript_text = " ".join(
            seg.text for seg in transcript
            if seg.end >= start and seg.start <= end
        ).strip()

        candidate = HighlightCandidate(
            id=str(uuid.uuid4())[:8],
            start_time=round(start, 2),
            end_time=round(end, 2),
            duration=round(end - start, 2),
            category=category,
            score=round(composite, 1),
            entertainment_score=round(composite, 1),
            action_score=round(audio_score * 0.5 + visual_score * 0.5, 1),
            audio_score=round(audio_score, 1),
            visual_score=round(visual_score, 1),
            speech_score=round(speech_score, 1),
            unexpectedness_score=round(raw_score, 1),
            description=description,
            reason=_format_reason(top_reason),
            hook_text=hook,
            frames_analyzed=sum(1 for f in frame_analyses if start <= f.timestamp <= end),
            transcript_text=transcript_text
        )
        candidates.append(candidate)

    return candidates


def _classify_category(reason: str, cluster: List) -> HighlightCategory:
    if "explosion" in reason or "crash" in reason or "police" in reason or "action" in reason:
        return HighlightCategory.ACTION
    if "funny" in reason or "unusual" in reason or "glitch" in reason:
        return HighlightCategory.FUNNY
    if "speech" in reason:
        return HighlightCategory.UNEXPECTED
    if "scene_change" in reason:
        return HighlightCategory.SUSPENSE
    if "audio" in reason:
        return HighlightCategory.ACTION
    return HighlightCategory.CINEMATIC


def _get_visual_score(frames: List[FrameAnalysis], timestamp: float, window: float = 5.0) -> float:
    nearby = [f for f in frames if abs(f.timestamp - timestamp) <= window]
    if not nearby:
        return 0.3
    scores = []
    for f in nearby:
        s = f.visual_intensity * 0.4 + f.motion_score * 0.4
        if f.action_detected:
            s += 0.1
        if f.explosion or f.vehicle_crash:
            s += 0.2
        if f.funny_moment:
            s += 0.15
        scores.append(min(1.0, s))
    import numpy as np
    return float(np.mean(scores))


def _get_speech_score(transcript: List[TranscriptSegment], timestamp: float, window: float = 5.0) -> float:
    interesting_words = ["what", "oh", "no", "bro", "crazy", "insane", "police", "help", "run"]
    nearby = [
        seg for seg in transcript
        if abs(seg.start - timestamp) <= window
    ]
    if not nearby:
        return 0.0
    score = 0.0
    for seg in nearby:
        low = seg.text.lower()
        if any(w in low for w in interesting_words):
            score += 0.3
        if "!" in seg.text:
            score += 0.2
    return min(1.0, score)


def _build_description(reason: str, category: HighlightCategory) -> str:
    descriptions = {
        "explosion_detected": "An explosion or large blast was detected in this scene",
        "vehicle_crash": "A vehicle crash or collision was identified",
        "police_action": "Police pursuit or police presence detected with high action",
        "funny_moment": "A funny or unexpected NPC/gameplay interaction was spotted",
        "action_detected": "High-action gameplay sequence detected",
        "unusual_event": "An unusual or unexpected gameplay event occurred",
        "high_motion": "Significant on-screen motion and activity detected",
        "rapid_scene_change": "Rapid scene changes indicating intense gameplay",
        "audio_peak": "Audio spike indicating an exciting moment",
        "interesting_speech": "Interesting player speech or commentary detected",
        "fallback_section": "Highest energy section of the video",
    }
    return descriptions.get(reason, f"Interesting {category.value} moment detected")


def _format_reason(reason: str) -> str:
    return reason.replace("_", " ").title()


def _generate_hook(category: HighlightCategory, reason: str) -> str:
    hooks = {
        HighlightCategory.ACTION: [
            "THIS ESCALATED QUICKLY 🔥",
            "GTA CHAOS AT ITS FINEST",
            "THEY DID NOT EXPECT THIS",
        ],
        HighlightCategory.FUNNY: [
            "BRO WHAT JUST HAPPENED? 💀",
            "GTA NPCs ARE UNHINGED",
            "WHAT IS THIS NPC DOING? 😭",
        ],
        HighlightCategory.UNEXPECTED: [
            "I WAS NOT EXPECTING THIS 😱",
            "THIS CAME OUT OF NOWHERE",
            "WAIT WHAT?! 🤯",
        ],
        HighlightCategory.SUSPENSE: [
            "WILL THEY MAKE IT? 😰",
            "THIS COULD GO EITHER WAY",
            "THE TENSION IS REAL",
        ],
        HighlightCategory.CINEMATIC: [
            "GTA 6 LOOKS INSANE",
            "PEAK OPEN WORLD MOMENT",
            "THE DETAIL IN THIS GAME 🤯",
        ],
    }
    import random
    options = hooks.get(category, ["MUST WATCH MOMENT"])
    return random.choice(options)
