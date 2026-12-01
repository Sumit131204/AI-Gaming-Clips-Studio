"""
AI Gaming Clips Studio - Audio Analyzer
Uses librosa to detect audio peaks, RMS energy, and spectral features.
"""
import numpy as np
from pathlib import Path
from typing import List, Tuple, Callable, Optional
from utils.logging_config import logger
from models.schemas import AudioSegment


def analyze_audio(
    audio_path: str,
    callback: Optional[Callable[[float], None]] = None
) -> Tuple[List[AudioSegment], List[float]]:
    """
    Analyze audio file and return segments with energy data plus peak timestamps.
    Returns: (segments, peak_timestamps)
    """
    try:
        import librosa
    except ImportError:
        logger.error("librosa not installed")
        return [], []

    logger.info(f"Analyzing audio: {audio_path}")

    try:
        # Load audio (mono, 16kHz for efficiency)
        y, sr = librosa.load(audio_path, sr=16000, mono=True)
        duration = len(y) / sr
        logger.info(f"Audio loaded: {duration:.1f}s at {sr}Hz")

        if callback:
            callback(20)

        # Compute RMS energy in 0.5s windows
        hop_length = int(sr * 0.5)
        frame_length = int(sr * 1.0)
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
        rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop_length)

        if callback:
            callback(50)

        # Spectral centroid for timbral richness
        spec_centroid = librosa.feature.spectral_centroid(
            y=y, sr=sr, hop_length=hop_length
        )[0]

        # Normalize RMS
        rms_norm = rms / (rms.max() + 1e-8)

        # Find peaks: frames above 70th percentile
        threshold = float(np.percentile(rms_norm, 70))
        is_peak_arr = rms_norm > threshold

        segments: List[AudioSegment] = []
        for i, (t, energy, centroid, peak) in enumerate(
            zip(rms_times, rms_norm, spec_centroid, is_peak_arr)
        ):
            segments.append(AudioSegment(
                start=float(t),
                end=float(min(t + 0.5, duration)),
                rms_energy=float(energy),
                is_peak=bool(peak),
                spectral_centroid=float(centroid)
            ))

        # Detect sudden energy spikes (potential exciting moments)
        peak_timestamps = _detect_spikes(rms_norm, rms_times, threshold_factor=1.5)

        if callback:
            callback(100)

        logger.info(f"Audio analysis: {len(segments)} segments, {len(peak_timestamps)} spikes")
        return segments, peak_timestamps

    except Exception as e:
        logger.error(f"Audio analysis failed: {e}")
        return [], []


def _detect_spikes(rms_norm: np.ndarray, times: np.ndarray, threshold_factor: float = 1.5) -> List[float]:
    """Detect sudden jumps in RMS energy (potential action moments)."""
    peaks = []
    mean_rms = float(np.mean(rms_norm))
    threshold = mean_rms * threshold_factor

    in_peak = False
    for i in range(1, len(rms_norm)):
        if rms_norm[i] > threshold and not in_peak:
            in_peak = True
            peaks.append(float(times[i]))
        elif rms_norm[i] <= mean_rms:
            in_peak = False

    # Also look for rapid changes (derivative spikes)
    diff = np.diff(rms_norm)
    diff_threshold = float(np.std(diff) * 2.5)
    for i, d in enumerate(diff):
        if abs(d) > diff_threshold and i < len(times):
            t = float(times[i])
            if not any(abs(t - p) < 2.0 for p in peaks):
                peaks.append(t)

    return sorted(peaks)


def get_audio_intensity_at(
    segments: List[AudioSegment], timestamp: float, window: float = 2.0
) -> float:
    """Get average RMS energy around a timestamp."""
    nearby = [
        s.rms_energy for s in segments
        if abs((s.start + s.end) / 2 - timestamp) <= window
    ]
    return float(np.mean(nearby)) if nearby else 0.0
