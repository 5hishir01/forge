import base64
import io

import torch
from flask import Flask, jsonify, request
from flask_cors import CORS
from PIL import Image
from PIL.Image import Image as PILImage

from agent.loop import repair_forge, run_forge


app = Flask(__name__)
CORS(app)


def _image_to_b64_png(image: PILImage) -> str:
    """Serialize PIL image to a base64-encoded PNG string."""
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


@app.post("/forge")
def forge() -> tuple:
    """Generate and repair scientific illustration from text input."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "JSON body with non-empty 'text' is required."}), 400

    result = run_forge(text.strip())
    response = {
        "status": result.get("status"),
        "iterations": result.get("iterations", 0),
        "refined_prompt": result.get("refined_prompt", ""),
        "log": result.get("log", []),
        "base_image_b64": _image_to_b64_png(result["base_image"])
        if "base_image" in result
        else _image_to_b64_png(result["final_image"]),
        "final_image_b64": _image_to_b64_png(result["final_image"]),
    }
    return jsonify(response), 200


@app.post("/repair")
def repair() -> tuple:
    """Repair an uploaded degraded scientific illustration."""
    if "image" not in request.files:
        return jsonify({"error": "Multipart form must include an 'image' file."}), 400

    file = request.files["image"]
    if not file or file.filename == "":
        return jsonify({"error": "No image file provided."}), 400

    original_image = Image.open(file.stream).convert("RGB")
    result = repair_forge(original_image)
    response = {
        "status": result.get("status"),
        "iterations": result.get("iterations", 0),
        "log": result.get("log", []),
        "original_image_b64": _image_to_b64_png(original_image),
        "final_image_b64": _image_to_b64_png(result["final_image"]),
    }
    return jsonify(response), 200


@app.get("/health")
def health() -> tuple:
    """Health and runtime metadata."""
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
    return (
        jsonify(
            {
                "status": "ok",
                "agent": "forge",
                "model": "flux-kontext-nunchaku",
                "device": device_name,
            }
        ),
        200,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)

