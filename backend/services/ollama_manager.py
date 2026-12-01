"""
AI Gaming Clips Studio - Ollama Manager
Handles Moondream visual analysis via Ollama REST API.
"""
import base64
import httpx
from pathlib import Path
from typing import Optional
from utils.logging_config import logger
from models.schemas import OllamaStatus

INSTALL_INSTRUCTIONS = (
    "Ollama is not installed or not running.\n"
    "1. Download Ollama from https://ollama.com/download (Windows installer).\n"
    "2. Run the installer — Ollama starts automatically in the system tray.\n"
    "3. Open a terminal and run: ollama pull moondream\n"
    "4. Wait for the download to complete, then restart this application."
)


class OllamaManager:
    def __init__(self, host: str = "http://localhost:11434", model: str = "moondream"):
        self.host = host
        self.model = model
        self.timeout = 120

    def get_status(self) -> OllamaStatus:
        try:
            resp = httpx.get(f"{self.host}/api/tags", timeout=5)
            if resp.status_code != 200:
                return OllamaStatus(
                    installed=True, running=False, model_available=False,
                    model_name=self.model, error="Ollama not responding",
                    install_instructions=INSTALL_INSTRUCTIONS
                )
            data = resp.json()
            models = [m["name"] for m in data.get("models", [])]
            model_available = any(self.model in m for m in models)
            return OllamaStatus(
                installed=True, running=True,
                model_available=model_available,
                model_name=self.model,
                error=None if model_available else f"Model '{self.model}' not pulled. Run: ollama pull {self.model}",
                install_instructions="" if model_available else f"Run: ollama pull {self.model}"
            )
        except httpx.ConnectError:
            return OllamaStatus(
                installed=False, running=False, model_available=False,
                model_name=self.model,
                error="Cannot connect to Ollama service",
                install_instructions=INSTALL_INSTRUCTIONS
            )
        except Exception as e:
            return OllamaStatus(
                installed=False, running=False, model_available=False,
                model_name=self.model, error=str(e),
                install_instructions=INSTALL_INSTRUCTIONS
            )

    def is_ready(self) -> bool:
        status = self.get_status()
        return status.running and status.model_available

    def analyze_image(self, image_path: str, prompt: str) -> Optional[str]:
        """Send an image to Moondream via Ollama and return the text response."""
        if not self.is_ready():
            logger.warning("Ollama not ready, skipping image analysis")
            return None
        try:
            img_path = Path(image_path)
            if not img_path.exists():
                return None
            with open(img_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode()

            payload = {
                "model": self.model,
                "prompt": prompt,
                "images": [img_b64],
                "stream": False
            }
            resp = httpx.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            if resp.status_code == 200:
                return resp.json().get("response", "").strip()
            logger.error(f"Ollama API error {resp.status_code}: {resp.text[:500]}")
            return None
        except Exception as e:
            logger.error(f"Ollama analyze_image error: {e}")
            return None

    def describe_scene(self, image_path: str) -> dict:
        """Multi-question analysis of a GTA gameplay screenshot."""
        base_prompt = (
            "You are analyzing a GTA gameplay screenshot. Answer these questions briefly:\n"
            "1. What is happening in this scene?\n"
            "2. Is there a vehicle crash, explosion, or police chase? (yes/no)\n"
            "3. Is there any funny, unusual, or unexpected event? (yes/no)\n"
            "4. How visually intense/exciting is this scene? (low/medium/high)\n"
            "5. Are there police vehicles or wanted-level indicators? (yes/no)\n"
            "Give short, direct answers."
        )
        response = self.analyze_image(image_path, base_prompt)
        if not response:
            return {"description": "", "raw": "", "available": False}

        result = {"description": response, "raw": response, "available": True}
        low = response.lower()
        result["has_action"] = any(w in low for w in ["crash", "explosion", "chase", "police", "shoot", "fire", "high"])
        result["has_funny"] = any(w in low for w in ["funny", "unusual", "unexpected", "weird", "glitch", "yes"])
        result["is_intense"] = "high" in low
        result["has_police"] = "police" in low or "wanted" in low
        return result


ollama_manager = OllamaManager()
