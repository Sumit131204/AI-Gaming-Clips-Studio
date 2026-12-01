"""
AI Gaming Clips Studio - GPU Manager
"""
import subprocess
from typing import Optional
from utils.logging_config import logger
from models.schemas import GPUStatus


class GPUManager:
    def __init__(self):
        self._cuda_available: Optional[bool] = None
        self._gpu_name: str = ""
        self._total_vram: int = 0

    def get_status(self) -> GPUStatus:
        try:
            result = subprocess.run(
                ["nvidia-smi",
                 "--query-gpu=name,memory.total,memory.used,memory.free",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                parts = [p.strip() for p in result.stdout.strip().split(",")]
                if len(parts) >= 4:
                    name = parts[0]
                    total = int(parts[1])
                    used = int(parts[2])
                    free = int(parts[3])
                    self._gpu_name = name
                    self._total_vram = total
                    cuda = self._check_cuda()
                    mode = "gpu" if (cuda and free > 1500) else "cpu"
                    return GPUStatus(
                        available=True, name=name,
                        total_vram_mb=total, used_vram_mb=used,
                        free_vram_mb=free, cuda_available=cuda,
                        processing_mode=mode
                    )
        except Exception as e:
            logger.warning(f"nvidia-smi error: {e}")
        return GPUStatus(available=False, processing_mode="cpu")

    def _check_cuda(self) -> bool:
        if self._cuda_available is not None:
            return self._cuda_available
        try:
            import torch
            self._cuda_available = torch.cuda.is_available()
        except ImportError:
            self._cuda_available = False
        return self._cuda_available

    def get_free_vram_mb(self) -> int:
        return self.get_status().free_vram_mb

    def can_use_gpu(self, required_mb: int = 1500) -> bool:
        status = self.get_status()
        return status.cuda_available and status.free_vram_mb >= required_mb

    def recommend_device(self, required_mb: int = 1500) -> str:
        return "cuda" if self.can_use_gpu(required_mb) else "cpu"


gpu_manager = GPUManager()
