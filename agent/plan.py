import json
import os
from typing import Any, Dict, List

import google.generativeai as genai


SYSTEM_PROMPT = (
    "You are Forge — an autonomous agent that "
    "repairs scientific illustrations. Given these defects, return "
    "a JSON array of edit actions ordered most critical first. "
    "Each action has:\n"
    "- instruction: direct FLUX.1-Kontext edit instruction "
    "(e.g. 'replace black background with clean white laboratory "
    "background, preserve all biological structures')\n"
    "- priority: 1-5\n"
    "- expected_outcome: what success looks like"
)


def _extract_json_array(text: str) -> List[Dict[str, Any]]:
    """Parse JSON array output, tolerating fenced responses."""
    raw = text.strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        raw = "\n".join(lines).strip()
    parsed = json.loads(raw)
    return parsed if isinstance(parsed, list) else []


def plan_edits(perception: dict) -> list[dict]:
    """Generate prioritized edit instructions from perception defects."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return []

    defects = perception.get("defects", [])
    description = perception.get("description", "")
    payload = {
        "defects": defects if isinstance(defects, list) else [],
        "description": description if isinstance(description, str) else "",
    }

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=SYSTEM_PROMPT,
    )
    response = model.generate_content(
        "Plan repair actions from this perception JSON:\n"
        + json.dumps(payload, ensure_ascii=True)
        + "\nReturn JSON array only."
    )
    text = (response.text or "").strip()
    if not text:
        return []

    try:
        actions = _extract_json_array(text)
    except Exception:
        return []

    normalized: list[dict] = []
    for action in actions:
        if not isinstance(action, dict):
            continue
        instruction = action.get("instruction")
        priority = action.get("priority")
        expected_outcome = action.get("expected_outcome")
        normalized.append(
            {
                "instruction": instruction if isinstance(instruction, str) else "",
                "priority": int(priority) if isinstance(priority, (int, float)) else 5,
                "expected_outcome": (
                    expected_outcome if isinstance(expected_outcome, str) else ""
                ),
            }
        )

    normalized.sort(key=lambda item: item.get("priority", 5))
    return normalized[:4]


def plan(state: dict) -> dict:
    """Create a basic plan from the current state."""
    return {"steps": [], "state": state}

