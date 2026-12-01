"""
AI Gaming Clips Studio - Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
import time


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ProcessingStage(str, Enum):
    METADATA = "metadata_extraction"
    AUDIO_EXTRACT = "audio_extraction"
    TRANSCRIPTION = "speech_transcription"
    SCENE_DETECT = "scene_detection"
    FRAME_EXTRACT = "frame_extraction"
    VISUAL_ANALYSIS = "visual_analysis"
    HIGHLIGHT_RANK = "highlight_ranking"
    CLIP_SELECT = "clip_selection"
    CAPTION_GEN = "caption_generation"
    SFX_PLACE = "sound_effect_placement"
    RENDER = "final_rendering"
    DONE = "done"


class HighlightCategory(str, Enum):
    FUNNY = "funny"
    ACTION = "action"
    UNEXPECTED = "unexpected"
    SUSPENSE = "suspense"
    CINEMATIC = "cinematic"


class CaptionStyle(str, Enum):
    VIRAL_GAMING = "viral_gaming"
    BOLD_MEME = "bold_meme"
    CLEAN_MINIMAL = "clean_minimal"
    CINEMATIC = "cinematic"


class VideoMetadata(BaseModel):
    filename: str
    filepath: str
    duration: float
    width: int
    height: int
    fps: float
    file_size_mb: float
    video_codec: str = ""
    audio_codec: str = ""
    has_audio: bool = True
    thumbnail_path: Optional[str] = None


class AudioSegment(BaseModel):
    start: float
    end: float
    rms_energy: float
    is_peak: bool = False
    spectral_centroid: float = 0.0


class TranscriptWord(BaseModel):
    word: str
    start: float
    end: float
    probability: float


class TranscriptSegment(BaseModel):
    text: str
    start: float
    end: float
    words: List[TranscriptWord] = []


class SceneChange(BaseModel):
    timestamp: float
    frame_number: int
    score: float = 0.0


class FrameAnalysis(BaseModel):
    timestamp: float
    frame_path: str
    description: str = ""
    action_detected: bool = False
    vehicle_crash: bool = False
    police_present: bool = False
    explosion: bool = False
    funny_moment: bool = False
    unusual_event: bool = False
    visual_intensity: float = 0.0
    motion_score: float = 0.0


class HighlightCandidate(BaseModel):
    id: str
    start_time: float
    end_time: float
    duration: float
    category: HighlightCategory
    score: float = 0.0
    entertainment_score: float = 0.0
    action_score: float = 0.0
    audio_score: float = 0.0
    visual_score: float = 0.0
    speech_score: float = 0.0
    unexpectedness_score: float = 0.0
    description: str = ""
    reason: str = ""
    hook_text: str = ""
    frames_analyzed: int = 0
    thumbnail_path: Optional[str] = None
    transcript_text: str = ""


class Caption(BaseModel):
    text: str
    start: float
    end: float
    style: CaptionStyle = CaptionStyle.VIRAL_GAMING
    highlighted_words: List[str] = []


class SoundEffect(BaseModel):
    name: str
    filepath: str
    trigger_time: float
    volume: float = 0.4
    effect_type: str = "impact"


class ClipEdit(BaseModel):
    candidate_id: str
    start_time: float
    end_time: float
    captions: List[Caption] = []
    sound_effects: List[SoundEffect] = []
    caption_style: CaptionStyle = CaptionStyle.VIRAL_GAMING
    hook_text: str = ""
    crop_x: int = 0
    sfx_enabled: bool = True
    sfx_volume: float = 0.4
    original_audio_volume: float = 1.0


class RenderedClip(BaseModel):
    id: str
    candidate_id: str
    output_path: str
    thumbnail_path: Optional[str] = None
    duration: float
    file_size_mb: float = 0.0
    title_suggestion: str = ""
    description_suggestion: str = ""
    hashtags: List[str] = []
    pinned_comment: str = ""


class ProcessingProgress(BaseModel):
    job_id: str
    status: JobStatus
    stage: ProcessingStage
    stage_progress: float = 0.0
    overall_progress: float = 0.0
    message: str = ""
    error: Optional[str] = None
    started_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)


class AnalysisJob(BaseModel):
    job_id: str
    video_path: str
    status: JobStatus = JobStatus.PENDING
    progress: ProcessingProgress
    metadata: Optional[VideoMetadata] = None
    candidates: List[HighlightCandidate] = []
    selected_clips: List[ClipEdit] = []
    rendered_clips: List[RenderedClip] = []
    error_log: List[str] = []


class GPUStatus(BaseModel):
    available: bool
    name: str = ""
    total_vram_mb: int = 0
    used_vram_mb: int = 0
    free_vram_mb: int = 0
    cuda_available: bool = False
    processing_mode: str = "cpu"

    @property
    def gpu_name(self) -> str:
        return self.name

    @property
    def is_cuda_available(self) -> bool:
        return self.cuda_available


class OllamaStatus(BaseModel):
    installed: bool
    running: bool
    model_available: bool
    model_name: str = ""
    error: Optional[str] = None
    install_instructions: str = ""

    @property
    def is_running(self) -> bool:
        return self.running

    @property
    def has_moondream(self) -> bool:
        return self.model_available


class AppHealth(BaseModel):
    ffmpeg_available: bool
    ffprobe_available: bool
    ollama_status: OllamaStatus
    gpu_status: GPUStatus
    whisper_ready: bool
    disk_free_gb: float
    version: str = "1.0.0"
