import logging
import time

import torch
from diffusers import FluxKontextPipeline
from PIL.Image import Image


logger = logging.getLogger(__name__)

MODEL_ID = "nunchaku-tech/nunchaku-flux.1-kontext-dev"
MODEL_VARIANT = "svdq-int4_r32-flux.1-kontext-dev"

if not torch.cuda.is_available():
    raise RuntimeError("CUDA is required for Nunchaku Kontext image editing.")

PIPELINE = FluxKontextPipeline.from_pretrained(
    MODEL_ID,
    variant=MODEL_VARIANT,
    torch_dtype=torch.float16,
).to("cuda")


class NunchakuKontextClient:
    """Client for FLUX.1 Kontext image editing with Nunchaku quantization."""

    def __init__(self) -> None:
        self.pipeline = PIPELINE

    def edit_image(self, input_image: Image, instruction: str, strength: float = 0.75) -> Image:
        """Edit an image from a text instruction and return the resulting PIL image."""
        started_at = time.perf_counter()
        result = self.pipeline(
            image=input_image,
            prompt=instruction,
            strength=strength,
        )
        elapsed_ms = (time.perf_counter() - started_at) * 1000.0
        logger.info("Kontext edit completed in %.2f ms", elapsed_ms)
        return result.images[0]

