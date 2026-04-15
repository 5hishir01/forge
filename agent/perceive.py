import json
import os
from typing import Any, Dict

import google.generativeai as genai
from PIL.Image import Image


SYSTEM_PROMPT = (
    "You are a scientific illustration quality assessor. "
    "Analyze this biological/medical illustration and "
    "return JSON only with these fields:\n"
    "- defects: list of specific problems (e.g. 'black background', "
    "'missing nucleus label', 'degraded cell membrane boundary')\n"
    "- quality_score: 0-10\n"
    "- is_acceptable: bool, true if score >= 7\n"
    "- scientific_accuracy: bool, are structures anatomically correct\n"
    "- description: one sentence summary of image content"
)

FALLBACK_RESULT = {
    "defects": ["unable_to_parse_model_response"],
    "quality_score": 0,
    "is_acceptable": False,
    "scientific_accuracy": False,
    "description": "Could not analyze the illustration due to response parsing failure.",
}


def _extract_json(text: str) -> Dict[str, Any]:
    """Parse a JSON object from text, tolerating fenced output."""
    raw = text.strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw = "\n".join(lines).strip()
    return json.loads(raw)


def perceive(image: Image) -> dict:
    """Assess biological/medical illustration quality using Gemini vision."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return FALLBACK_RESULT.copy()

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=SYSTEM_PROMPT,
    )

    response = model.generate_content(
        [
            "Analyze this image and return JSON only.",
            image,
        ]
    )

    text = (response.text or "").strip()
    if not text:
        return FALLBACK_RESULT.copy()

    try:
        parsed = _extract_json(text)
    except Exception:
        return FALLBACK_RESULT.copy()

    defects = parsed.get("defects")
    quality_score = parsed.get("quality_score")
    scientific_accuracy = parsed.get("scientific_accuracy")
    description = parsed.get("description")

    normalized = {
        "defects": defects if isinstance(defects, list) else [],
        "quality_score": int(quality_score) if isinstance(quality_score, (int, float)) else 0,
        "scientific_accuracy": bool(scientific_accuracy),
        "description": description if isinstance(description, str) else "",
    }
    normalized["is_acceptable"] = normalized["quality_score"] >= 7
    return normalized

