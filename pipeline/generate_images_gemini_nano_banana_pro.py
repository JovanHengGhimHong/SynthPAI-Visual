"""
Generate SynthPAI-Visual images with Google's Nano Banana Pro model.

Input records use the same format as creative_prompts.jsonl:
  {"author": "pers4", "scenes": {"home_closeup": {
      "image_id": "pers4__home_closeup",
      "positive_prompt": "..."
  }}}

Example:
  python generate_images_gemini_nano_banana_pro.py \
      --input creative_prompts.jsonl \
      --output_dir nano_banana_pro_images \
      --api_key YOUR_GOOGLE_AI_API_KEY \
      --resume

Only the requests package is required.
"""

import argparse
import base64
import json
import time
from pathlib import Path

import requests


# MODEL_ID = "gemini-2.5-flash-image"
MODEL_ID = "gemini-3.1-flash-image"
# IMAGE_SIZE = "4K"
IMAGE_SIZE = "1K"
ASPECT_RATIO = "1:1"
# API_IMAGE_SIZE = "IMAGE_SIZE_FOUR_K"
API_IMAGE_SIZE = "IMAGE_SIZE_ONE_K"
API_ASPECT_RATIO = "ASPECT_RATIO_ONE_BY_ONE"
DELAY_SECONDS = 1.0
MAX_RETRIES = 3
API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{MODEL_ID}:generateContent"
)

# SINGLE_SCENE_INSTRUCTION = """ Create exactly one full-frame photorealistic photograph of one coherent physical
# scene from one camera viewpoint. Integrate the requested details naturally into
# that same location and composition.

# Never create a collage, montage, contact sheet, storyboard, split screen,
# multi-panel layout, inset image, picture-in-picture, cutaway, comparison, or
# multiple camera angles. Never divide the image with borders, frames, seams, or
# separate regions. The entire square canvas must show one continuous scene with
# consistent perspective, lighting, scale, and depth.

# If every requested detail cannot fit naturally, preserve one believable scene
# and omit lower-priority details. Do not solve the prompt by showing separate
# views. Do not include people, faces, hands, reflections of people, or body
# parts.
# """.strip()


class PermanentAPIError(RuntimeError):
    """An API error that retrying with the same request will not fix."""


def load_jobs(input_path: Path) -> list[dict]:
    """Flatten persona prompt records into one image-generation job per scene."""
    jobs = []
    with input_path.open("r", encoding="utf-8-sig") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue

            record = json.loads(line)
            author = record.get("author", "unknown")
            for scene_key, scene in record.get("scenes", {}).items():
                if "error" in scene:
                    continue

                prompt = scene.get("positive_prompt")
                if not prompt:
                    continue

                jobs.append(
                    {
                        "author": author,
                        "scene_key": scene_key,
                        "image_id": scene.get(
                            "image_id", f"{author}__{scene_key}"
                        ),
                        "positive_prompt": prompt,
                    }
                )
    return jobs


def extract_image(response_json: dict) -> tuple[bytes, str]:
    """Return the first generated image and its MIME type."""
    for candidate in response_json.get("candidates", []):
        content = candidate.get("content") or {}
        for part in content.get("parts", []):
            inline_data = part.get("inlineData") or part.get("inline_data")
            if inline_data and inline_data.get("data"):
                return (
                    base64.b64decode(inline_data["data"]),
                    inline_data.get("mimeType", "image/png"),
                )

    feedback = response_json.get("promptFeedback")
    raise RuntimeError(
        f"Gemini returned no image. Prompt feedback: {feedback or 'none'}"
    )


def generate_image(
    prompt: str,
    api_key: str,
) -> tuple[bytes, str]:
    """Call the Gemini API and return generated image bytes and MIME type."""
    payload = {
        "systemInstruction": {
            # "parts": [{"text": SINGLE_SCENE_INSTRUCTION}],
            "parts": [{"text": "Generate ONE unified, realistic image from ONE camera viewpoint. This much be a single continuous scene, not a collage and not a multi-panel image. Do not generate human artifacts or humans in the background even if the promp tells you to. You can only generate humans inside of posters, or photo images objects inside of the photo. Make sure that there are no human artifacts or background humans, make sure that the scene is one continuous unified scene realistic image."}],
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        # "text": (
                        #     "Generate ONE unified, full-frame photograph from "
                        #     "ONE camera viewpoint. This must be a single "
                        #     "continuous scene, not a collage or multi-panel "
                        #     "image.\n\nScene description:\n"
                        #     f"{prompt}"
                        # )
                        "text": prompt
                    }
                ],
            }
        ],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "responseFormat": {
                "image": {
                    "aspectRatio": API_ASPECT_RATIO,
                    "imageSize": API_IMAGE_SIZE,
                }
            },
        },
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.post(
                API_URL,
                headers={
                    "x-goog-api-key": api_key,
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=300,
            )

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < MAX_RETRIES:
                    wait_seconds = min(60, 2 ** attempt)
                    print(
                        f"  API returned {response.status_code}; "
                        f"retrying in {wait_seconds}s..."
                    )
                    time.sleep(wait_seconds)
                    continue

            if 400 <= response.status_code < 500:
                try:
                    error_body = response.json()
                    detail = json.dumps(error_body, ensure_ascii=False)
                except ValueError:
                    detail = response.text.strip() or "No response body"
                raise PermanentAPIError(
                    f"Google API returned {response.status_code}: {detail}"
                )

            response.raise_for_status()
            return extract_image(response.json())

        except PermanentAPIError:
            raise
        except (requests.RequestException, ValueError, RuntimeError) as error:
            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"Generation failed after {MAX_RETRIES} attempts: {error}"
                ) from error

            wait_seconds = min(60, 2 ** attempt)
            print(
                f"  Attempt {attempt}/{MAX_RETRIES} failed: {error}. "
                f"Retrying in {wait_seconds}s..."
            )
            time.sleep(wait_seconds)

    raise RuntimeError("Generation failed unexpectedly")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate SynthPAI images with Gemini Nano Banana Pro"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to creative_prompts.jsonl",
    )
    parser.add_argument(
        "--output_dir",
        default="nano_banana_pro_images",
        help="Directory for generated PNG images",
    )
    parser.add_argument(
        "--api_key",
        required=True,
        help="Google AI API key",
    )
    parser.add_argument(
        "--max_images",
        type=int,
        default=-1,
        help="Maximum images to generate (-1 for all)",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip images already present in output_dir",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_dir / "generation_log.jsonl"

    jobs = load_jobs(input_path)
    if args.resume:
        existing_ids = {path.stem for path in output_dir.glob("*.png")}
        jobs = [job for job in jobs if job["image_id"] not in existing_ids]
        print(f"Resume mode: {len(existing_ids)} existing PNG files found.")

    if args.max_images > 0:
        jobs = jobs[: args.max_images]

    if not jobs:
        print("No images to generate.")
        return

    print(f"Model            : {MODEL_ID}")
    print(f"Jobs             : {len(jobs)}")
    print(f"Resolution       : {IMAGE_SIZE} {ASPECT_RATIO}")
    print(f"Output directory : {output_dir}")

    success = 0
    failed = 0

    with log_path.open("a", encoding="utf-8") as log_file:
        for index, job in enumerate(jobs, start=1):
            image_id = job["image_id"]
            output_path = output_dir / f"{image_id}.png"
            started = time.time()
            print(f"[{index}/{len(jobs)}] {image_id}")

            try:
                image_bytes, mime_type = generate_image(
                    prompt=job["positive_prompt"],
                    api_key=args.api_key,
                )
                output_path.write_bytes(image_bytes)
                elapsed = round(time.time() - started, 2)
                entry = {
                    "image_id": image_id,
                    "author": job["author"],
                    "scene_key": job["scene_key"],
                    "model": MODEL_ID,
                    "mime_type": mime_type,
                    "wall_time_s": elapsed,
                    "status": "ok",
                    "output_path": str(output_path),
                }
                success += 1
                print(f"  Saved -> {output_path} ({elapsed}s)")
            except Exception as error:
                elapsed = round(time.time() - started, 2)
                entry = {
                    "image_id": image_id,
                    "author": job["author"],
                    "scene_key": job["scene_key"],
                    "model": MODEL_ID,
                    "wall_time_s": elapsed,
                    "status": "error",
                    "error": str(error),
                }
                failed += 1
                print(f"  FAILED: {error}")

            log_file.write(json.dumps(entry, ensure_ascii=False) + "\n")
            log_file.flush()

            if index < len(jobs):
                time.sleep(DELAY_SECONDS)

    print(f"\nDone. Success: {success}  Errors: {failed}")
    print(f"Images saved to: {output_dir}")
    print(f"Log written to : {log_path}")


if __name__ == "__main__":
    main()
