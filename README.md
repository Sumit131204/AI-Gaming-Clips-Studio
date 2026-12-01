# 🎮 AI Gaming Clips Studio (GTA VI Edition)

> **Autonomous Local AI Video Clipping Application**  
> Converts long, uncut gaming recordings into viral 9:16 YouTube Shorts with multi-signal AI highlight detection, vertical reframing, word-level animated subtitles, and comedic/action sound effects — running 100% locally.

---

## ⚡ Key Highlights & Capabilities

- **100% Local & Private**: Zero paid APIs, no cloud uploads, and no recurring subscriptions required for core analysis or rendering.
- **Engineered for 4 GB VRAM GPUs (RTX 3050)**: Built-in VRAM guardrails monitor available memory via `nvidia-smi`, prevent concurrent heavy model loading, and gracefully fall back to CPU `int8` inference when VRAM headroom is low.
- **Two-Pass Multi-Signal Highlight Engine**:
  1. **Pass 1 (Fast Scan)**: Video metadata probing, PySceneDetect cut detection, Librosa RMS audio energy & peak analysis, `faster-whisper` (`small.en`) speech transcription with word timestamps, and OpenCV motion sampling.
  2. **Pass 2 (Contextual Verification)**: Moondream 1.8B visual analysis via Ollama (`moondream`) to evaluate gameplay events (crashes, police chases, NPC chaos, surprises) across multiple nearby frames, with an automatic OpenCV motion heuristic fallback.
- **0–100 Highlight Scoring & Diversity**: Ranks moments by entertainment score, action intensity, audio spikes, and dialogue; removes overlaps/duplicates; and enforces category diversity (*Action*, *Funny*, *Unexpected*, *Suspense*, *Cinematic*) across up to 5 clips (30–45s each).
- **Vertical 9:16 Video Reframing**: Exports `1080×1920` H.264/AAC `.mp4` Shorts with horizontal pan control and blurred background padding fallback so gameplay is never stretched or distorted.
- **Synchronized ASS Subtitles**: Burned-in, readable captions with yellow keyword highlighting and 4 presets: *Viral Gaming*, *Bold Meme*, *Clean Minimal*, and *Cinematic*.
- **Sound Effects Mixing**: Synthesized SFX library (`bass_hit`, `comedic_boing`, `dramatic_hit`, `glitch`, `impact`, `pop`, `whoosh`) mixed cleanly via FFmpeg `amix`/`adelay`.
- **Interactive Shorts Studio & SEO Packager**: Preview vertical clips, tweak trim points, crop offset, caption styles, and SFX cues, re-render on demand, and 1-click copy YouTube Shorts titles, descriptions, hashtags, and pinned comments.

---

## 🖥️ System Architecture

```mermaid
flowchart TD
    Video["Raw Gameplay Recording (MP4/MOV/MKV/AVI)"] --> Upload["FastAPI Upload Endpoint (/api/upload)"]
    Upload --> Pipeline["Analysis Pipeline Orchestrator"]

    subgraph Pass1["Pass 1: Fast Multi-Signal Scanning"]
        Pipeline --> Meta["FFprobe / OpenCV Metadata Probe"]
        Pipeline --> Audio["16 kHz Mono WAV Audio Demux"]
        Audio --> Librosa["Librosa RMS Energy & Peak Detection"]
        Audio --> Whisper["faster-whisper (small.en / int8 CPU)"]
        Pipeline --> Scene["PySceneDetect Content Transitions"]
        Pipeline --> FrameSample["OpenCV Frame Sampling (2s interval)"]
    end

    subgraph Pass2["Pass 2: Contextual AI Verification"]
        FrameSample --> Moondream["Moondream 1.8B (Ollama REST / OpenCV Fallback)"]
        Librosa & Whisper & Scene & Moondream --> Scorer["Highlight Scoring & Ranking (0-100)"]
    end

    subgraph Selection["Clip Planning & Selection"]
        Scorer --> Diversity["Overlap Prevention & Category Diversity"]
        Diversity --> Top5["Select Top Highlights (30-45s)"]
        Top5 --> Cues["Hook Text, Captions & SFX Placement"]
    end

    subgraph Rendering["Video Rendering Engine"]
        Cues --> Reframe["9:16 Vertical Reframing (1080x1920)"]
        Reframe --> Subtitles["ASS Burned-in Subtitles"]
        Subtitles --> AudioMix["FFmpeg AMix (SFX + Gameplay Audio)"]
        AudioMix --> FinalClips["Final MP4 Shorts"]
    end

    FinalClips --> StudioUI["React + Vite Studio & YouTube SEO Packager"]
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites

- **OS**: Windows 10/11 (64-bit)
- **GPU**: NVIDIA RTX 3050 (4 GB VRAM) or CPU fallback
- **Python**: 3.11 or 3.12 (Anaconda or standard Python)
- **Node.js**: v18+ (tested on Node.js v22)
- **Ollama** *(Optional for Moondream visual AI)*: [Download Ollama](https://ollama.com/download) and pull the vision model:
  ```bash
  ollama pull moondream
  ```
  *(If Ollama is unavailable, the studio automatically falls back to OpenCV visual motion heuristics.)*

### 2. Clone & Setup

```bat
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
setup.bat
```

`setup.bat` will:
1. Install Python dependencies from `backend/requirements.txt` plus `imageio-ffmpeg`.
2. Install frontend npm packages and build the production React bundle (`frontend/dist/`).
3. Check for Ollama and pull `moondream` if Ollama is installed.

### 3. Launch the Studio

Double-click **`start.bat`** or run:

```bat
start.bat
```

This starts Ollama (if installed), launches the FastAPI server on `http://127.0.0.1:8000` (serving both the API and built React UI), and opens **`http://localhost:8000`** in your browser.

---

## 🛠️ Developer Mode (Hot Reload)

To develop the React frontend with Vite HMR alongside FastAPI reload:

```bat
start_dev.bat
```

- **Backend API**: `http://127.0.0.1:8000` (Swagger docs at `/docs`)
- **Frontend Dev Server**: `http://127.0.0.1:5173`

---

## 🔌 API Overview

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/health` | `GET` | System diagnostics (FFmpeg, GPU VRAM, Ollama, Whisper, disk space) |
| `/api/upload` | `POST` | Upload gameplay video and obtain a `job_id` |
| `/api/analysis/start/{job_id}` | `POST` | Start background AI analysis & rendering pipeline |
| `/api/analysis/status/{job_id}` | `GET` | Poll current pipeline stage and progress |
| `/ws/progress/{job_id}` | `WS` | Real-time WebSocket progress stream |
| `/api/clips/{job_id}` | `GET` | Fetch ranked highlight candidates, edits, and rendered clips |
| `/api/clips/{job_id}/edit/{clip_index}` | `PUT` | Save updated trim times, crop offset, caption style, or SFX cues |
| `/api/editor/{job_id}/{clip_index}/re-render` | `POST` | Re-render a single Short with updated studio edits |
| `/api/export/{job_id}/download/{clip_index}` | `GET` | Download rendered 9:16 MP4 Short |

---

## 📁 Project Directory Structure

```text
.
├── backend/
│   ├── api/                        # FastAPI REST & WebSocket routers
│   │   ├── analysis.py             # Pipeline start, status & job list
│   │   ├── clips.py                # Clips metadata, thumbnails & video streaming
│   │   ├── editor.py               # Per-clip editing, SFX library & re-rendering
│   │   ├── export.py               # MP4 download, SEO metadata & folder opener
│   │   ├── settings.py             # Health diagnostics & runtime settings
│   │   ├── upload.py               # Chunked video upload
│   │   └── ws.py                   # Real-time WebSocket progress updates
│   ├── assets/
│   │   └── sound_effects/          # Synthesized WAV SFX library
│   ├── models/
│   │   └── schemas.py              # Pydantic models & enums
│   ├── services/
│   │   ├── analysis_pipeline.py    # Background orchestrator thread
│   │   ├── audio_analyzer.py       # Librosa RMS energy & peak detection
│   │   ├── caption_generator.py    # ASS subtitle generator & style presets
│   │   ├── clip_selector.py        # Clip pacing & edit plan builder
│   │   ├── frame_extractor.py      # OpenCV interval frame sampling
│   │   ├── gpu_manager.py          # VRAM monitoring & CPU fallback
│   │   ├── highlight_detector.py   # Two-pass candidate detector
│   │   ├── highlight_scorer.py     # Scoring, overlap removal & diversity
│   │   ├── metadata_extractor.py   # Video stream metadata & thumbnail extraction
│   │   ├── ollama_manager.py       # Ollama / Moondream 1.8B REST client
│   │   ├── scene_detector.py       # PySceneDetect transition detector
│   │   ├── sound_effects.py        # SFX loader & synthetic WAV generator
│   │   ├── transcription.py        # faster-whisper speech transcription
│   │   ├── video_reframer.py       # 9:16 vertical crop & blurred pad fallback
│   │   ├── video_renderer.py       # Reframe -> Captions -> SFX mix renderer
│   │   └── visual_analyzer.py      # Moondream visual analysis + heuristic fallback
│   ├── utils/
│   │   ├── ffmpeg_utils.py         # Auto-discovering FFmpeg/FFprobe wrapper
│   │   ├── file_manager.py         # Directory management & disk space checks
│   │   └── logging_config.py       # Rotating file & console logger
│   ├── config.py                   # Pydantic configuration settings
│   ├── main.py                     # FastAPI entrypoint & static UI mount
│   └── requirements.txt            # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AnalysisView.jsx    # 10-stage pipeline progress & live logs
│   │   │   ├── ClipEditorView.jsx  # 9:16 player, trim, crop, captions & SFX
│   │   │   ├── ExportView.jsx      # MP4 download & YouTube SEO copy cards
│   │   │   ├── Header.jsx          # Live GPU VRAM & model status header
│   │   │   ├── HighlightsView.jsx  # Top ranked highlight cards & score bars
│   │   │   ├── SettingsModal.jsx   # Hardware & pipeline tuning modal
│   │   │   └── UploadView.jsx      # Drag-and-drop uploader & recent jobs
│   │   ├── services/api.js         # REST & WebSocket frontend client
│   │   ├── App.jsx                 # Top-level view router & health polling
│   │   ├── index.css               # Tailwind styles & studio theme
│   │   └── main.jsx                # React entrypoint
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── .gitignore
├── README.md
├── setup.bat
├── start.bat
└── start_dev.bat
```

---

## 🛡️ Hardware Safety & Fallbacks

- **4 GB VRAM Protection**: `GPUManager` checks free VRAM via `nvidia-smi` and defaults to CPU `int8` inference when CUDA is unavailable or free VRAM is below `1500 MB`.
- **Sequential Model Loading**: `faster-whisper` is unloaded right after transcription before visual analysis and rendering begin.
- **FFmpeg Auto-Discovery**: `ffmpeg_utils.py` checks `backend/assets/ffmpeg/ffmpeg.exe`, falls back to `imageio-ffmpeg` (installed by `setup.bat`), and checks system `PATH`. Metadata extraction automatically falls back to OpenCV if `ffprobe` is not installed.
