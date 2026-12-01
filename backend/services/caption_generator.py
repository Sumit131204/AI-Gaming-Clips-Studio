"""
AI Gaming Clips Studio - Caption Generator
Converts transcript segments into styled subtitles using FFmpeg drawtext.
"""
import os
import re
from typing import List
from pathlib import Path
from utils.logging_config import logger
from utils.file_manager import get_temp_dir
from utils.ffmpeg_utils import run_ffmpeg
from models.schemas import Caption, CaptionStyle, ClipEdit


# Caption style configurations
STYLES = {
    CaptionStyle.VIRAL_GAMING: {
        "fontsize": 72,
        "fontcolor": "white",
        "outline_color": "black",
        "outline_width": 4,
        "bold": True,
        "y_pos": "h-h*0.18",
        "shadow": True,
    },
    CaptionStyle.BOLD_MEME: {
        "fontsize": 80,
        "fontcolor": "yellow",
        "outline_color": "black",
        "outline_width": 5,
        "bold": True,
        "y_pos": "h-h*0.15",
        "shadow": True,
    },
    CaptionStyle.CLEAN_MINIMAL: {
        "fontsize": 56,
        "fontcolor": "white",
        "outline_color": "black",
        "outline_width": 2,
        "bold": False,
        "y_pos": "h-h*0.12",
        "shadow": False,
    },
    CaptionStyle.CINEMATIC: {
        "fontsize": 60,
        "fontcolor": "white",
        "outline_color": "black",
        "outline_width": 3,
        "bold": False,
        "y_pos": "h-h*0.15",
        "shadow": True,
    },
}


def build_srt(captions: List[Caption], output_path: str) -> bool:
    """Write captions as SRT file."""
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            for i, cap in enumerate(captions, 1):
                f.write(f"{i}\n")
                f.write(f"{_format_time(cap.start)} --> {_format_time(cap.end)}\n")
                f.write(f"{cap.text}\n\n")
        return True
    except Exception as e:
        logger.error(f"SRT write error: {e}")
        return False


def _format_time(seconds: float) -> str:
    """Format seconds as SRT timestamp HH:MM:SS,mmm."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def add_captions_to_video(
    input_path: str,
    output_path: str,
    captions: List[Caption],
    style: CaptionStyle,
    job_id: str
) -> bool:
    """
    Add styled captions to a video using FFmpeg subtitles filter.
    Uses SRT + subtitles filter for maximum compatibility.
    """
    if not captions:
        logger.info("No captions to add, copying video")
        import shutil
        shutil.copy2(input_path, output_path)
        return True

    temp_dir = get_temp_dir(job_id)
    srt_path = str(temp_dir / f"captions_{Path(input_path).stem}.srt")
    build_srt(captions, srt_path)

    cfg = STYLES.get(style, STYLES[CaptionStyle.VIRAL_GAMING])
    fontsize = cfg["fontsize"]
    fontcolor = cfg["fontcolor"]

    # Use subtitles filter with style overrides via ASS styling embedded
    # Build an ASS subtitle file for richer styling
    ass_path = str(temp_dir / f"captions_{Path(input_path).stem}.ass")
    _build_ass(captions, ass_path, cfg)

    # Escape the path for FFmpeg on Windows
    ass_escaped = ass_path.replace("\\", "/").replace(":", "\\:")

    args = [
        "-i", input_path,
        "-vf", f"ass={ass_escaped}",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "copy",
        "-movflags", "+faststart",
        output_path
    ]
    success, err = run_ffmpeg(args, timeout=300)
    if not success:
        logger.error(f"Caption render failed: {err[-500:]}")
        # Fallback: copy without captions
        import shutil
        shutil.copy2(input_path, output_path)
        return False
    return True


def _build_ass(captions: List[Caption], output_path: str, style_cfg: dict):
    """Build an ASS subtitle file for rich styling."""
    bold = "1" if style_cfg.get("bold") else "0"
    fontsize = style_cfg["fontsize"]
    fontcolor = _color_to_ass(style_cfg["fontcolor"])
    outline_color = _color_to_ass(style_cfg["outline_color"])
    outline_w = style_cfg["outline_width"]
    shadow = "2" if style_cfg.get("shadow") else "0"

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{fontsize},{fontcolor},&H000000FF,{outline_color},&H80000000,{bold},0,0,0,100,100,0,0,1,{outline_w},{shadow},2,30,30,80,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = ""
    for cap in captions:
        start = _ass_time(cap.start)
        end = _ass_time(cap.end)
        text = cap.text.replace("\n", "\\N")
        # Highlight important words in yellow
        for hw in cap.highlighted_words:
            text = text.replace(hw, f"{{\\c&H00FFFF&}}{hw}{{\\c&HFFFFFF&}}")
        events += f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header + events)


def _ass_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int((seconds % 1) * 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _color_to_ass(color: str) -> str:
    """Convert color name to ASS &HAABBGGRR format."""
    colors = {
        "white": "&H00FFFFFF",
        "black": "&H00000000",
        "yellow": "&H0000FFFF",
        "red": "&H000000FF",
        "blue": "&H00FF0000",
    }
    return colors.get(color.lower(), "&H00FFFFFF")
