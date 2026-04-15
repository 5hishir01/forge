import os

import google.generativeai as genai


SYSTEM_PROMPT = (
    "You are a scientific illustration prompt engineer. "
    "Convert the user's description into a detailed, precise image "
    "generation prompt optimized for Flux diffusion models. Include: "
    "illustration style (clean scientific diagram, white background, "
    "clear labels), specific biological/medical structures mentioned, "
    "color scheme (professional, publication-ready), and quality "
    "modifiers (high detail, accurate anatomy, sharp lines). Return "
    "only the refined prompt string, nothing else."
)


def refine_prompt(user_text: str) -> str:
    """Refine plain user text into a Flux-optimized scientific prompt."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing Gemini API key. Set GEMINI_API_KEY or GOOGLE_API_KEY.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=SYSTEM_PROMPT,
    )
    response = model.generate_content(user_text)
    return (response.text or "").strip()

