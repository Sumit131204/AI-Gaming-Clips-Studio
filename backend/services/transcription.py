"""
AI Gaming Clips Studio - Speech Transcription
Uses faster-whisper for English transcription with word-level timestamps.
"""
from typing import List, Optional, Callable
from utils.logging_config import logger
from models.schemas import TranscriptSegment, TranscriptWord


class TranscriptionService:
    def __init__(self):
        self._model = None
        self._model_name = None
        self._device = "cpu"
        self._compute_type = "int8"

    def _load_model(self, model_name: str = "small.en", device: str = "cpu"):
        """Lazy-load the Whisper model."""
        if self._model is not None and self._model_name == model_name:
            return
        try:
            from faster_whisper import WhisperModel
            logger.info(f"Loading Whisper model: {model_name} on {device}")
            self._model = WhisperModel(
                model_name,
                device=device,
                compute_type="int8"
            )
            self._model_name = model_name
            self._device = device
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper {model_name}: {e}")
            if model_name != "base.en":
                logger.info("Falling back to base.en model")
                try:
                    from faster_whisper import WhisperModel
                    self._model = WhisperModel("base.en", device="cpu", compute_type="int8")
                    self._model_name = "base.en"
                except Exception as e2:
                    logger.error(f"Whisper base.en also failed: {e2}")
                    self._model = None

    def transcribe(
        self,
        audio_path: str,
        model_name: str = "small.en",
        device: str = "cpu",
        callback: Optional[Callable[[float], None]] = None
    ) -> List[TranscriptSegment]:
        """
        Transcribe audio file and return segments with word timestamps.
        """
        self._load_model(model_name, device)
        if self._model is None:
            logger.error("No Whisper model available")
            return []

        logger.info(f"Transcribing: {audio_path}")
        try:
            segments, info = self._model.transcribe(
                audio_path,
                word_timestamps=True,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )

            results: List[TranscriptSegment] = []
            for i, seg in enumerate(segments):
                words: List[TranscriptWord] = []
                if seg.words:
                    for w in seg.words:
                        words.append(TranscriptWord(
                            word=w.word.strip(),
                            start=w.start,
                            end=w.end,
                            probability=w.probability
                        ))
                results.append(TranscriptSegment(
                    text=seg.text.strip(),
                    start=seg.start,
                    end=seg.end,
                    words=words
                ))
                if callback and i % 10 == 0:
                    callback(min(90, (i / max(1, len(results) + 1)) * 90))

            if callback:
                callback(100)

            logger.info(f"Transcription complete: {len(results)} segments")
            return results

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return []

    def get_text_at(
        self, segments: List[TranscriptSegment], start: float, end: float
    ) -> str:
        """Get all transcript text within a time range."""
        texts = []
        for seg in segments:
            if seg.end >= start and seg.start <= end:
                texts.append(seg.text)
        return " ".join(texts).strip()

    def find_interesting_speech(
        self, segments: List[TranscriptSegment]
    ) -> List[float]:
        """Find timestamps where interesting speech occurs (exclamations, etc.)."""
        interesting_words = [
            "what", "oh", "no", "yes", "wow", "wait", "stop", "go",
            "help", "run", "police", "crash", "explosion", "dead",
            "kill", "bro", "dude", "crazy", "insane", "unbelievable"
        ]
        timestamps = []
        for seg in segments:
            low = seg.text.lower()
            if any(w in low for w in interesting_words):
                if seg.text.endswith("!") or any(c.isupper() for c in seg.text):
                    timestamps.append(seg.start)
        return timestamps

    def unload(self):
        self._model = None
        self._model_name = None


transcription_service = TranscriptionService()
