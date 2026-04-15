from PIL.Image import Image

from generator.prompt_refiner import refine_prompt
from generator.text_to_image import generate
from nunchaku_client.kontext import NunchakuKontextClient

from .evaluate import evaluate
from .perceive import perceive
from .plan import plan_edits


KONTEXT_CLIENT = NunchakuKontextClient()


def _run_repair_loop(base_image: Image, perception: dict, actions: list[dict]) -> tuple[Image, list[dict], int]:
    """Execute prioritized edit actions with iterative evaluation."""
    current_image = base_image
    log: list[dict] = []
    iteration = 0

    for iteration, action in enumerate(actions[:4], start=1):
        edited = KONTEXT_CLIENT.edit_image(current_image, action.get("instruction", ""))
        eval_result = evaluate(current_image, edited, action)
        log.append(
            {
                "iteration": iteration,
                "action": action,
                "eval_result": eval_result,
            }
        )

        if eval_result.get("success"):
            current_image = edited

        if eval_result.get("improvement_score", 0) < 3:
            break

    return current_image, log, iteration


def run_forge(user_text: str) -> dict:
    """Run Forge generation + iterative repair pipeline from text."""
    refined_prompt = refine_prompt(user_text)
    base_image = generate(refined_prompt)
    perception = perceive(base_image)

    if perception.get("is_acceptable"):
        return {
            "status": "accepted_on_generation",
            "final_image": base_image,
            "log": [],
            "refined_prompt": refined_prompt,
        }

    actions = plan_edits(perception)
    final_image, log, iteration = _run_repair_loop(base_image, perception, actions)
    return {
        "status": "completed",
        "final_image": final_image,
        "base_image": base_image,
        "refined_prompt": refined_prompt,
        "perception": perception,
        "log": log,
        "iterations": iteration,
    }


def repair_forge(input_image: Image) -> dict:
    """Run Forge iterative repair pipeline starting from an uploaded image."""
    base_image = input_image
    perception = perceive(base_image)

    if perception.get("is_acceptable"):
        return {
            "status": "accepted_on_upload",
            "final_image": base_image,
            "base_image": base_image,
            "perception": perception,
            "log": [],
            "iterations": 0,
        }

    actions = plan_edits(perception)
    final_image, log, iteration = _run_repair_loop(base_image, perception, actions)
    return {
        "status": "completed",
        "final_image": final_image,
        "base_image": base_image,
        "perception": perception,
        "log": log,
        "iterations": iteration,
    }

