import logging
import time

import torch
from diffusers import FluxPipeline
from PIL.Image import Image


logger = logging.getLogger(__name__)

MODEL_ID = "nunchaku-tech/svdq-int4-flux.1-dev"

if not torch.cuda.is_available():
    raise RuntimeError("CUDA is required for FLUX.1-dev generation.")

PIPELINE = FluxPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16,
).to("cuda")


def generate(prompt: str) -> Image:
    """Generate a 1024x1024 image using Nunchaku-quantized FLUX.1-dev."""
    started_at = time.perf_counter()
    result = PIPELINE(
        prompt=prompt,
        height=1024,
        width=1024,
        num_inference_steps=28,
        guidance_scale=3.5,
    )
    elapsed_ms = (time.perf_counter() - started_at) * 1000.0
    logger.info("FLUX generation completed in %.2f ms", elapsed_ms)
    return result.images[0]


def text_to_image(prompt: str) -> dict:
    """Backward-compatible wrapper for older call sites."""
    image = generate(prompt)
    return {"image": image, "status": "ok"}

