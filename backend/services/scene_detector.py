"""
AI Gaming Clips Studio - Scene Detector
Uses PySceneDetect to find scene boundaries.
"""
from typing import List, Optional, Callable
from pathlib import Path
from utils.logging_config import logger
from models.schemas import SceneChange


def detect_scenes(
    video_path: str,
    threshold: float = 27.0,
    callback: Optional[Callable[[float], None]] = None
) -> List[SceneChange]:
    """
    Detect scene changes using PySceneDetect ContentDetector.
    Returns list of SceneChange objects with timestamps.
    """
    try:
        from scenedetect import open_video, SceneManager
        from scenedetect.detectors import ContentDetector
    except ImportError:
        logger.error("PySceneDetect not installed")
        return []

    logger.info(f"Detecting scenes in: {video_path}")

    try:
        video = open_video(video_path)
        scene_manager = SceneManager()
        scene_manager.add_detector(ContentDetector(threshold=threshold))

        scene_manager.detect_scenes(
            video,
            show_progress=False
        )

        scene_list = scene_manager.get_scene_list()
        changes: List[SceneChange] = []

        for i, (start, end) in enumerate(scene_list):
            changes.append(SceneChange(
                timestamp=start.get_seconds(),
                frame_number=start.get_frames(),
                score=0.0
            ))
            if callback:
                callback(min(95, (i / max(1, len(scene_list))) * 95))

        if callback:
            callback(100)

        logger.info(f"Found {len(changes)} scene changes")
        return changes

    except Exception as e:
        logger.error(f"Scene detection failed: {e}")
        return []
