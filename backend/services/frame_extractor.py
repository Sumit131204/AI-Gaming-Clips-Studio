"""
AI Gaming Clips Studio - Frame Extractor
Uses OpenCV for frame extraction and motion analysis.
"""
import os
from pathlib import Path
from typing import List, Optional, Callable, Tuple
import numpy as np
from utils.logging_config import logger
from utils.file_manager import get_temp_dir


def extract_frames_at_intervals(
    video_path: str,
    job_id: str,
    interval_seconds: float = 2.0,
    max_width: int = 640,
    callback: Optional[Callable[[float], None]] = None
) -> List[Tuple[float, str]]:
    """
    Extract frames at regular intervals using OpenCV.
    Returns list of (timestamp, frame_path) tuples.
    """
    try:
        import cv2
    except ImportError:
        logger.error("OpenCV not installed")
        return []

    frames_dir = get_temp_dir(job_id) / "frames"
    frames_dir.mkdir(exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logger.error(f"Cannot open video: {video_path}")
        return []

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps
    interval_frames = int(fps * interval_seconds)

    results: List[Tuple[float, str]] = []
    frame_count = 0
    saved_count = 0
    max_frames = int(duration / interval_seconds) + 1

    logger.info(f"Extracting frames every {interval_seconds}s from {duration:.1f}s video")

    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_count)
        ret, frame = cap.read()
        if not ret:
            break

        timestamp = frame_count / fps

        # Resize if needed
        h, w = frame.shape[:2]
        if w > max_width:
            scale = max_width / w
            new_h = int(h * scale)
            frame = cv2.resize(frame, (max_width, new_h))

        frame_path = str(frames_dir / f"frame_{saved_count:06d}_{timestamp:.2f}.jpg")
        cv2.imwrite(frame_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        results.append((timestamp, frame_path))
        saved_count += 1

        if callback:
            progress = min(95, (timestamp / max(1, duration)) * 95)
            callback(progress)

        frame_count += interval_frames

    cap.release()

    if callback:
        callback(100)

    logger.info(f"Extracted {len(results)} frames")
    return results


def compute_motion_score(
    video_path: str,
    start_time: float,
    end_time: float,
    sample_frames: int = 10
) -> float:
    """
    Compute average optical flow / frame difference score for a time range.
    Returns 0.0–1.0 score.
    """
    try:
        import cv2
    except ImportError:
        return 0.0

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return 0.0

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    duration = end_time - start_time
    if duration <= 0:
        cap.release()
        return 0.0

    step = duration / max(1, sample_frames - 1)
    timestamps = [start_time + i * step for i in range(sample_frames)]

    diffs = []
    prev_gray = None

    for ts in timestamps:
        cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
        ret, frame = cap.read()
        if not ret:
            continue
        gray = cv2.cvtColor(
            cv2.resize(frame, (320, 180)), cv2.COLOR_BGR2GRAY
        )
        if prev_gray is not None:
            diff = cv2.absdiff(gray, prev_gray)
            diffs.append(float(np.mean(diff)) / 255.0)
        prev_gray = gray

    cap.release()

    if not diffs:
        return 0.0

    return min(1.0, float(np.mean(diffs)) * 5.0)  # scale up for usability
