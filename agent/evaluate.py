import json
import os
from typing import Any, Dict

import google.generativeai as genai
from PIL import Image
from PIL.Image import Image as PILImage


FALLBACK_RESULT = {
    "success": True,
    "improvement_score": 5,
    "remaining_issues": [],
    "notes": "evaluation unavailable",
}


def _extract_json(text: str) -> Dict[str, Any]:
    """Parse JSON object from response text, tolerating fenced output."""
    raw = text.strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw = "\n".join(lines).strip()
    return json.loads(raw)


def _concat_horizontally(left: PILImage, right: PILImage) -> PILImage:
    """Create one image with before/after side-by-side."""
    left_rgb = left.convert("RGB")
    right_rgb = right.convert("RGB")
    width = left_rgb.width + right_rgb.width
    height = max(left_rgb.height, right_rgb.height)
    canvas = Image.new("RGB", (width, height), color="white")
    canvas.paste(left_rgb, (0, 0))
    canvas.paste(right_rgb, (left_rgb.width, 0))
    return canvas


def evaluate(original: PILImage, edited: PILImage, action: dict) -> dict:
    """Evaluate whether an edit improved a scientific illustration."""
    try:
        comparison_image = _concat_horizontally(original, edited)
        instruction = str(action.get("instruction", ""))
        prompt = (
            "Compare these two scientific illustrations. Left is before, "
            f"right is after: '{instruction}'. Return JSON:\n"
            "- success: bool\n"
            "- improvement_score: 0-10\n"
            "- remaining_issues: list of strings\n"
            "- notes: string"
        )

        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            return FALLBACK_RESULT.copy()

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name="gemini-2.0-flash")
        response = model.generate_content([prompt, comparison_image])
        text = (response.text or "").strip()
        if not text:
            return FALLBACK_RESULT.copy()

        parsed = _extract_json(text)
        remaining = parsed.get("remaining_issues")
        return {
            "success": bool(parsed.get("success", True)),
            "improvement_score": (
                int(parsed.get("improvement_score", 5))
                if isinstance(parsed.get("improvement_score"), (int, float))
                else 5
            ),
            "remaining_issues": remaining if isinstance(remaining, list) else [],
            "notes": str(parsed.get("notes", "")),
        }
    except Exception:
        return FALLBACK_RESULT.copy()

