"""
AI Gaming Clips Studio - FastAPI Backend Application
"""
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from utils.logging_config import logger
from utils.file_manager import ensure_directories, OUTPUTS_DIR, UPLOADS_DIR, TEMP_DIR
from utils.ffmpeg_utils import ffmpeg_available, ffprobe_available
from services.gpu_manager import gpu_manager
from services.ollama_manager import ollama_manager

from api.upload import router as upload_router
from api.analysis import router as analysis_router
from api.clips import router as clips_router
from api.editor import router as editor_router
from api.export import router as export_router
from api.settings import router as settings_router
from api.ws import router as ws_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle management."""
    logger.info("Initializing AI Gaming Clips Studio backend...")
    ensure_directories()

    # Log environment diagnostics
    logger.info(f"FFmpeg available: {ffmpeg_available()}")
    logger.info(f"FFprobe available: {ffprobe_available()}")

    gpu_status = gpu_manager.get_status()
    logger.info(f"GPU: {gpu_status.name} | VRAM: {gpu_status.total_vram_mb}MB | CUDA: {gpu_status.cuda_available}")

    ollama_status = ollama_manager.get_status()
    logger.info(f"Ollama running: {ollama_status.running} | Moondream available: {ollama_status.model_available}")

    yield

    logger.info("Shutting down AI Gaming Clips Studio backend...")


app = FastAPI(
    title="AI Gaming Clips Studio API",
    description="Automated AI highlight extraction and vertical short-form video generation for gaming content.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount outputs for direct media access if needed
if not OUTPUTS_DIR.exists():
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")

# Include Routers
app.include_router(upload_router)
app.include_router(analysis_router)
app.include_router(clips_router)
app.include_router(editor_router)
app.include_router(export_router)
app.include_router(settings_router)
app.include_router(ws_router)


from fastapi.responses import FileResponse

FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"
if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="frontend_assets")

@app.get("/")
async def root():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {
        "app": "AI Gaming Clips Studio",
        "version": "1.0.0",
        "status": "online",
        "docs_url": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
