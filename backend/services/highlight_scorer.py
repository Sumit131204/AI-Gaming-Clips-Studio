"""
AI Gaming Clips Studio - Highlight Scorer
Ranks and selects the best distinct highlight candidates.
"""
from typing import List
import numpy as np
from utils.logging_config import logger
from models.schemas import HighlightCandidate, HighlightCategory


def score_and_select(
    candidates: List[HighlightCandidate],
    max_clips: int = 5,
    min_overlap_gap: float = 20.0
) -> List[HighlightCandidate]:
    """
    Rank candidates by composite score, enforce diversity, and select top N.
    """
    if not candidates:
        return []

    # Sort by score descending
    ranked = sorted(candidates, key=lambda c: c.score, reverse=True)

    selected: List[HighlightCandidate] = []
    category_counts: dict = {}

    for candidate in ranked:
        if len(selected) >= max_clips:
            break

        # Check temporal overlap with already selected clips
        overlaps = _check_overlap(candidate, selected, min_overlap_gap)
        if overlaps:
            logger.debug(f"Skipping candidate {candidate.id} (overlaps with selected)")
            continue

        # Enforce category diversity: max 2 clips per category
        cat_count = category_counts.get(candidate.category, 0)
        if cat_count >= 2 and len(selected) < max_clips - 1:
            # Allow if we don't have enough clips yet
            if len(selected) < 3:
                pass  # still allow
            else:
                logger.debug(f"Skipping {candidate.category} (already have {cat_count})")
                continue

        selected.append(candidate)
        category_counts[candidate.category] = cat_count + 1

    # Sort selected by start time (chronological order)
    selected.sort(key=lambda c: c.start_time)

    logger.info(f"Selected {len(selected)} clips from {len(candidates)} candidates")
    for clip in selected:
        logger.info(
            f"  [{clip.category.value}] {clip.start_time:.1f}s–{clip.end_time:.1f}s "
            f"score={clip.score:.1f} reason={clip.reason}"
        )

    return selected


def _check_overlap(
    candidate: HighlightCandidate,
    selected: List[HighlightCandidate],
    min_gap: float
) -> bool:
    """Return True if candidate overlaps too closely with any selected clip."""
    for sel in selected:
        # Check temporal overlap or closeness
        if candidate.start_time < sel.end_time + min_gap and candidate.end_time > sel.start_time - min_gap:
            return True
    return False


def refine_scores(candidates: List[HighlightCandidate]) -> List[HighlightCandidate]:
    """
    Apply additional scoring refinements:
    - Penalty for very short clips
    - Bonus for clips with both visual and audio signals
    - Penalty for clips without description
    """
    for c in candidates:
        # Duration penalty
        if c.duration < 25:
            c.score = max(0, c.score - 10)
        elif c.duration >= 35:
            c.score = min(100, c.score + 3)

        # Multi-signal bonus
        if c.audio_score > 50 and c.visual_score > 50:
            c.score = min(100, c.score + 5)

        # Description quality bonus
        if c.description and len(c.description) > 20:
            c.score = min(100, c.score + 2)

        # Category-specific adjustments
        if c.category == HighlightCategory.FUNNY:
            c.score = min(100, c.score + 5)  # Funny gets priority for YT Shorts

    return candidates
