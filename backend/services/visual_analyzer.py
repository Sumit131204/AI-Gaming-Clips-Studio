"""
AI Gaming Clips Studio - Visual Analyzer
Analyses extracted frames using Moondream via Ollama.
Falls back to OpenCV-based heuristics if Ollama unavailable.
"""
from typing import List, Tuple, Optional, Callable
from pathlib import Path
import numpy as np
from utils.logging_config import logger
from models.schemas import FrameAnalysis
from services.ollama_manager import ollama_manager


GTA_ACTION_KEYWORDS = [
    "crash", "explosion", "fire", "police", "chase", "shoot", "shooting",
    "gun", "fight", "vehicle", "car", "truck", "helicopter", "plane",
    "wanted", "stars", "escape", "running"
]
GTA_FUNNY_KEYWORDS = [
    "funny", "unusual", "unexpected", "weird", "glitch", "bug", "ragdoll",
    "flying", "spinning", "fall", "bounce", "stuck", "floating", "weird behavior"
]


def analyze_frames(
    frames: List[Tuple[float, str]],
    use_ollama: bool = True,
    callback: Optional[Callable[[float], None]] = None
) -> List[FrameAnalysis]:
    """
    Analyze a list of (timestamp, frame_path) tuples.
    Uses Moondream if Ollama is available, otherwise OpenCV heuristics.
    """
    results: List[FrameAnalysis] = []
    ollama_ready = use_ollama and ollama_manager.is_ready()

    if ollama_ready:
        logger.info(f"Analyzing {len(frames)} frames with Moondream")
    else:
        logger.info(f"Analyzing {len(frames)} frames with OpenCV heuristics (Ollama not available)")

    for i, (timestamp, frame_path) in enumerate(frames):
        if callback:
            callback(min(95, (i / max(1, len(frames))) * 95))

        analysis = _analyze_single_frame(timestamp, frame_path, ollama_ready)
        results.append(analysis)

    if callback:
        callback(100)

    return results


def _analyze_single_frame(
    timestamp: float, frame_path: str, use_ollama: bool
) -> FrameAnalysis:
    """Analyze one frame, using Ollama or OpenCV fallback."""

    # Always do OpenCV motion/brightness heuristic
    motion_score, visual_intensity = _opencv_heuristics(frame_path)

    base = FrameAnalysis(
        timestamp=timestamp,
        frame_path=frame_path,
        motion_score=motion_score,
        visual_intensity=visual_intensity
    )

    if not use_ollama:
        # Heuristic: high motion = action
        base.action_detected = motion_score > 0.4
        return base

    # Use Moondream
    try:
        result = ollama_manager.describe_scene(frame_path)
        if result.get("available"):
            description = result.get("description", "")
            low = description.lower()

            base.description = description
            base.action_detected = result.get("has_action", False)
            base.police_present = result.get("has_police", False)
            base.is_intense = result.get("is_intense", False) if hasattr(base, 'is_intense') else False
            base.funny_moment = result.get("has_funny", False)
            base.vehicle_crash = any(w in low for w in ["crash", "collision", "accident"])
            base.explosion = any(w in low for w in ["explosion", "explode", "blast", "fire"])
            base.unusual_event = any(w in low for w in ["unusual", "unexpected", "weird", "glitch"])
            base.visual_intensity = max(visual_intensity, 0.7 if result.get("is_intense") else 0.0)
        else:
            # Ollama failed for this frame, use heuristics
            base.action_detected = motion_score > 0.4
    except Exception as e:
        logger.warning(f"Frame analysis error at {timestamp:.1f}s: {e}")
        base.action_detected = motion_score > 0.4

    return base


def _opencv_heuristics(frame_path: str) -> Tuple[float, float]:
    """
    Use OpenCV to estimate motion (via edge density) and visual intensity.
    Returns (motion_score, visual_intensity) in 0–1.
    """
    try:
        import cv2
        frame = cv2.imread(frame_path)
        if frame is None:
            return 0.0, 0.0

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Edge density as proxy for visual complexity/motion
        edges = cv2.Canny(gray, 50, 150)
        edge_density = float(np.sum(edges > 0)) / (edges.shape[0] * edges.shape[1])
        motion_score = min(1.0, edge_density * 5.0)

        # Brightness variation as intensity proxy
        std_dev = float(np.std(gray)) / 128.0
        visual_intensity = min(1.0, std_dev)

        return motion_score, visual_intensity
    except Exception:
        return 0.0, 0.0


def get_frame_at_timestamp(
    frames: List[FrameAnalysis], timestamp: float, window: float = 3.0
) -> Optional[FrameAnalysis]:
    """Find the closest frame analysis to a given timestamp."""
    candidates = [f for f in frames if abs(f.timestamp - timestamp) <= window]
    if not candidates:
        return None
    return min(candidates, key=lambda f: abs(f.timestamp - timestamp))
