"""
AI Gaming Clips Studio - Sound Effects Library
Manages local SFX assets and auto-generates synthetic sounds when files missing.
"""
import os
import struct
import wave
import math
from pathlib import Path
from typing import List, Tuple, Optional
from utils.logging_config import logger
from models.schemas import HighlightCategory

SFX_DIR = Path(__file__).parent.parent / "assets" / "sound_effects"
SFX_DIR.mkdir(parents=True, exist_ok=True)


class SFXLibrary:
    """Manages sound effect files."""

    def __init__(self):
        self.sfx_map: dict = {}
        self._ensure_synth_sfx()
        self._scan_library()

    def _ensure_synth_sfx(self):
        """Generate synthetic sound effects as WAV files if no real SFX present."""
        effects_to_generate = {
            "whoosh": self._gen_whoosh,
            "impact": self._gen_impact,
            "comedic_boing": self._gen_boing,
            "dramatic_hit": self._gen_dramatic,
            "pop": self._gen_pop,
            "bass_hit": self._gen_bass,
            "glitch": self._gen_glitch,
        }
        for name, gen_fn in effects_to_generate.items():
            path = SFX_DIR / f"{name}.wav"
            if not path.exists():
                try:
                    gen_fn(str(path))
                    logger.info(f"Generated synthetic SFX: {name}.wav")
                except Exception as e:
                    logger.warning(f"Failed to generate {name}: {e}")

    def _write_wav(self, filepath: str, samples: List[float], sample_rate: int = 44100):
        """Write samples (floats -1 to 1) as a 16-bit mono WAV."""
        with wave.open(filepath, 'w') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            data = b""
            for s in samples:
                val = int(max(-32767, min(32767, s * 32767)))
                data += struct.pack('<h', val)
            wf.writeframes(data)

    def _gen_whoosh(self, path: str, sr: int = 44100):
        dur = 0.4
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = math.sin(math.pi * t / dur)
            freq = 200 + 2000 * (t / dur)
            noise = (hash(i) % 1000) / 1000.0 - 0.5
            samples.append(env * noise * 0.6 + env * 0.2 * math.sin(2 * math.pi * freq * t))
        self._write_wav(path, samples, sr)

    def _gen_impact(self, path: str, sr: int = 44100):
        dur = 0.5
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 10)
            noise = (hash(i * 7 + 13) % 1000) / 1000.0 - 0.5
            bass = math.sin(2 * math.pi * 60 * t) * math.exp(-t * 8)
            samples.append(env * noise * 0.5 + bass * 0.5)
        self._write_wav(path, samples, sr)

    def _gen_boing(self, path: str, sr: int = 44100):
        dur = 0.6
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            freq = 400 * math.exp(-t * 2)
            env = math.exp(-t * 4)
            samples.append(env * math.sin(2 * math.pi * freq * t))
        self._write_wav(path, samples, sr)

    def _gen_dramatic(self, path: str, sr: int = 44100):
        dur = 0.8
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = math.sin(math.pi * t / dur) * math.exp(-t * 2)
            bass = math.sin(2 * math.pi * 80 * t) * 0.4
            mid = math.sin(2 * math.pi * 160 * t) * 0.3
            noise = (hash(i * 11) % 1000) / 1000.0 - 0.5
            samples.append(env * (bass + mid + noise * 0.2))
        self._write_wav(path, samples, sr)

    def _gen_pop(self, path: str, sr: int = 44100):
        dur = 0.15
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 30)
            samples.append(env * math.sin(2 * math.pi * 800 * t))
        self._write_wav(path, samples, sr)

    def _gen_bass(self, path: str, sr: int = 44100):
        dur = 0.6
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 5)
            samples.append(env * math.sin(2 * math.pi * 50 * t) * 0.8)
        self._write_wav(path, samples, sr)

    def _gen_glitch(self, path: str, sr: int = 44100):
        dur = 0.3
        n = int(sr * dur)
        samples = []
        for i in range(n):
            t = i / sr
            env = 1.0 if (i // (sr // 20)) % 2 == 0 else 0.3
            noise = (hash(i * 3 + 7) % 1000) / 1000.0 - 0.5
            samples.append(env * noise)
        self._write_wav(path, samples, sr)

    def _scan_library(self):
        """Scan SFX directory and build name → path map."""
        self.sfx_map = {}
        for f in SFX_DIR.glob("*.wav"):
            self.sfx_map[f.stem] = str(f)
        for f in SFX_DIR.glob("*.mp3"):
            self.sfx_map[f.stem] = str(f)
        logger.info(f"SFX library: {len(self.sfx_map)} effects loaded")

    def get(self, name: str) -> Optional[str]:
        return self.sfx_map.get(name)

    def list_all(self) -> List[str]:
        return list(self.sfx_map.keys())


def get_sfx_for_category(
    category: HighlightCategory,
    library: SFXLibrary
) -> List[Tuple[str, str, float, str]]:
    """
    Returns [(sfx_name, sfx_path, trigger_offset_secs, effect_type), ...]
    for a given highlight category.
    """
    sfx_plans = {
        HighlightCategory.ACTION: [
            ("whoosh", 0.0, "whoosh"),
            ("impact", 2.0, "impact"),
        ],
        HighlightCategory.FUNNY: [
            ("comedic_boing", 0.5, "comedic"),
            ("pop", 0.0, "pop"),
        ],
        HighlightCategory.UNEXPECTED: [
            ("dramatic_hit", 0.0, "dramatic"),
            ("whoosh", -0.3, "whoosh"),
        ],
        HighlightCategory.SUSPENSE: [
            ("bass_hit", 0.0, "bass"),
            ("dramatic_hit", 1.0, "dramatic"),
        ],
        HighlightCategory.CINEMATIC: [
            ("whoosh", 0.0, "whoosh"),
        ],
    }

    plan = sfx_plans.get(category, [("impact", 0.0, "impact")])
    result = []
    for sfx_name, offset, effect_type in plan:
        path = library.get(sfx_name)
        if path:
            result.append((sfx_name, path, offset, effect_type))
    return result
