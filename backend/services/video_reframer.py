"""
AI Gaming Clips Studio - Video Reframer
Converts landscape gameplay to vertical 9:16 (1080x1920) format.
Uses motion-aware cropping with blurred background fallback.
"""
import os
from pathlib import Path
from typing import Optional
from utils.logging_config import logger
from utils.ffmpeg_utils import run_ffmpeg, FFMPEG


def reframe_to_vertical(
    input_path: str,
    output_path: str,
    start_time: float,
    duration: float,
    crop_x_offset: int = 0,
    output_width: int = 1080,
    output_height: int = 1920,
    crf: int = 23
) -> bool:
    """
    Trim and convert gameplay video to 9:16 vertical format.
    Strategy:
      1. If source is already tall (9:16-ish), just scale.
      2. If landscape (16:9), use blur+overlay approach:
         - Background: blurred, scaled to fill 1080x1920
         - Foreground: original scaled to fit width (1080), centered vertically
    """
    try:
        import subprocess
        result = subprocess.run(
            [FFMPEG, "-i", input_path],
            capture_output=True, text=True, timeout=15
        )
        # Parse dimensions from stderr
        width, height = _parse_dimensions(result.stderr)
        if width == 0:
            logger.warning("Could not parse video dimensions, assuming 1920x1080")
            width, height = 1920, 1080
    except Exception:
        width, height = 1920, 1080

    aspect = width / max(1, height)
    logger.info(f"Source: {width}x{height} aspect={aspect:.2f}")

    is_landscape = aspect > 1.2
    is_portrait = aspect < 0.9

    if is_portrait:
        # Already portrait — scale to 1080x1920
        success = _scale_portrait(
            input_path, output_path, start_time, duration,
            output_width, output_height, crf
        )
    else:
        # Landscape (most common for GTA) — blur background + game overlay
        success = _blur_overlay(
            input_path, output_path, start_time, duration,
            width, height, crop_x_offset,
            output_width, output_height, crf
        )

    return success


def _parse_dimensions(ffmpeg_stderr: str) -> tuple:
    """Extract width x height from ffmpeg stderr output."""
    import re
    match = re.search(r"(\d{3,5})x(\d{3,5})", ffmpeg_stderr)
    if match:
        return int(match.group(1)), int(match.group(2))
    return 0, 0


def _scale_portrait(
    input_path: str, output_path: str,
    start_time: float, duration: float,
    out_w: int, out_h: int, crf: int
) -> bool:
    vf = (
        f"scale={out_w}:{out_h}:force_original_aspect_ratio=decrease,"
        f"pad={out_w}:{out_h}:(ow-iw)/2:(oh-ih)/2:color=black"
    )
    args = [
        "-ss", str(start_time),
        "-i", input_path,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", str(crf),
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_path
    ]
    success, err = run_ffmpeg(args, timeout=600)
    if not success:
        logger.error(f"Portrait scale failed: {err[-500:]}")
    return success


def _blur_overlay(
    input_path: str, output_path: str,
    start_time: float, duration: float,
    src_w: int, src_h: int, crop_x_offset: int,
    out_w: int, out_h: int, crf: int
) -> bool:
    """
    Blur+overlay filter:
    - Background: source stretched/cropped to fill 1080x1920 with heavy blur
    - Foreground: source scaled to fit 1080 wide, letterboxed, centered
    """
    # Foreground: scale to fit 1080 width, preserve aspect
    fg_height = int(src_h * out_w / src_w)
    fg_y = (out_h - fg_height) // 2  # vertically center

    # Background: scale to cover 1080x1920 then crop
    bg_scale_h = out_h
    bg_scale_w = int(src_w * out_h / src_h)
    bg_x = (bg_scale_w - out_w) // 2  # center crop

    vf = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={bg_scale_w}:{bg_scale_h},"
        f"crop={out_w}:{out_h}:{bg_x}:0,"
        f"boxblur=20:5[blurbg];"
        f"[fg]scale={out_w}:{fg_height}[fgscaled];"
        f"[blurbg][fgscaled]overlay=0:{fg_y}"
    )

    args = [
        "-ss", str(start_time),
        "-i", input_path,
        "-t", str(duration),
        "-filter_complex", vf,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", str(crf),
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_path
    ]
    success, err = run_ffmpeg(args, timeout=600)
    if not success:
        logger.error(f"Blur overlay failed: {err[-500:]}")
        # Fallback: simple letterbox
        logger.info("Trying simple letterbox fallback")
        success = _letterbox_fallback(input_path, output_path, start_time, duration, out_w, out_h, crf)
    return success


def _letterbox_fallback(
    input_path: str, output_path: str,
    start_time: float, duration: float,
    out_w: int, out_h: int, crf: int
) -> bool:
    vf = (
        f"scale={out_w}:{out_h}:force_original_aspect_ratio=decrease,"
        f"pad={out_w}:{out_h}:(ow-iw)/2:(oh-ih)/2:color=black"
    )
    args = [
        "-ss", str(start_time),
        "-i", input_path,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", str(crf),
        "-c:a", "aac",
        "-b:a", "192k",
        output_path
    ]
    success, err = run_ffmpeg(args, timeout=600)
    return success
