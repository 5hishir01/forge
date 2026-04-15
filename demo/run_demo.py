import argparse
import json
import time
from pathlib import Path

from PIL import Image

from agent.loop import repair_forge, run_forge


VALID_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def _print_line(char: str = "-", width: int = 110) -> None:
    print(char * width)


def _save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")


def _extract_final_score(result: dict) -> int:
    log = result.get("log", [])
    if isinstance(log, list) and log:
        last = log[-1]
        if isinstance(last, dict):
            eval_result = last.get("eval_result", {})
            if isinstance(eval_result, dict):
                score = eval_result.get("improvement_score")
                if isinstance(score, (int, float)):
                    return int(score)
    perception = result.get("perception", {})
    if isinstance(perception, dict):
        quality = perception.get("quality_score")
        if isinstance(quality, (int, float)):
            return int(quality)
    return 0


def run_generate(prompt: str) -> None:
    started = time.perf_counter()
    result = run_forge(prompt)
    elapsed = time.perf_counter() - started

    base_image = result.get("base_image") or result.get("final_image")
    final_image = result.get("final_image")

    if base_image is None or final_image is None:
        raise RuntimeError("Forge did not return expected image outputs.")

    base_image.save("base_image.png", format="PNG")
    final_image.save("final_image.png", format="PNG")
    log_payload = {
        "status": result.get("status"),
        "refined_prompt": result.get("refined_prompt", ""),
        "iterations": result.get("iterations", 0),
        "perception": result.get("perception", {}),
        "log": result.get("log", []),
        "elapsed_ms": round(elapsed * 1000.0, 2),
    }
    _save_json(Path("log.json"), log_payload)

    _print_line("=")
    print("FORGE GENERATE SUMMARY")
    _print_line("=")
    print(f"{'Status':<22} | {result.get('status', 'unknown')}")
    print(f"{'Iterations':<22} | {result.get('iterations', 0)}")
    print(f"{'Final Score':<22} | {_extract_final_score(result)}")
    print(f"{'Elapsed (ms)':<22} | {elapsed * 1000.0:.2f}")
    print(f"{'Refined Prompt':<22} | {result.get('refined_prompt', '')}")
    _print_line()
    print("Saved: base_image.png, final_image.png, log.json")


def run_repair(folder: str) -> None:
    input_dir = Path(folder)
    if not input_dir.exists() or not input_dir.is_dir():
        raise ValueError(f"Not a valid folder path: {folder}")

    image_paths = sorted(
        path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() in VALID_EXTENSIONS
    )
    if not image_paths:
        raise ValueError(f"No images found in folder: {folder}")

    _print_line("=")
    print("FORGE REPAIR BATCH SUMMARY")
    _print_line("=")
    print(f"{'filename':<28} | {'defects':<8} | {'iterations':<10} | {'final score':<11} | {'time elapsed':<12}")
    _print_line()

    for image_path in image_paths:
        started = time.perf_counter()
        with Image.open(image_path) as img:
            image = img.convert("RGB")
        result = repair_forge(image)
        elapsed_ms = (time.perf_counter() - started) * 1000.0

        output_image = image_path.with_name(f"refined_{image_path.name}")
        result["final_image"].save(output_image, format="PNG")

        log_path = image_path.with_name(f"log_{image_path.stem}.json")
        _save_json(
            log_path,
            {
                "source_file": image_path.name,
                "status": result.get("status"),
                "iterations": result.get("iterations", 0),
                "perception": result.get("perception", {}),
                "log": result.get("log", []),
                "elapsed_ms": round(elapsed_ms, 2),
            },
        )

        defects_count = 0
        perception = result.get("perception", {})
        if isinstance(perception, dict):
            defects = perception.get("defects", [])
            if isinstance(defects, list):
                defects_count = len(defects)

        print(
            f"{image_path.name:<28} | "
            f"{defects_count:<8} | "
            f"{result.get('iterations', 0):<10} | "
            f"{_extract_final_score(result):<11} | "
            f"{elapsed_ms:>10.2f} ms"
        )

    _print_line()
    print("Saved per image: refined_{filename}.png and log_{filename}.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Forge hackathon demo CLI")
    subparsers = parser.add_subparsers(dest="mode", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate and repair from text")
    generate_parser.add_argument("prompt", type=str, help="Scientific concept description")

    repair_parser = subparsers.add_parser("repair", help="Repair all images in a folder")
    repair_parser.add_argument("folder", type=str, help="Folder path containing images")

    args = parser.parse_args()

    if args.mode == "generate":
        run_generate(args.prompt)
    elif args.mode == "repair":
        run_repair(args.folder)


if __name__ == "__main__":
    main()

