from __future__ import annotations

from pathlib import Path
import os


APP_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = APP_ROOT / ".env"


def load_app_env() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return

    load_dotenv(ENV_PATH)


def required_env(name: str) -> str:
  value = os.environ.get(name, "").strip()
  if not value:
    raise RuntimeError(f"Missing required environment variable: {name}")
  return value


def get_image_root() -> Path:
  load_app_env()
  raw = (
    os.environ.get("DATASET_IMAGE_ROOT", "").strip()
    or os.environ.get("ANNOTATION_IMAGE_ROOT", "").strip()
    or os.environ.get("IMAGE_ROOT", "").strip()
  )
  if not raw:
    raise RuntimeError(
      "Missing required environment variable: DATASET_IMAGE_ROOT (or ANNOTATION_IMAGE_ROOT / IMAGE_ROOT). "
      "Please set DATASET_IMAGE_ROOT in your .env file."
    )
  path = Path(raw)
  if not path.is_absolute():
    path = (APP_ROOT / path).resolve()
  else:
    path = path.resolve()
  return path


def get_batch_size_images() -> int:
  load_app_env()
  raw = (
    os.environ.get("BATCH_SIZE_IMAGES", "").strip()
    or os.environ.get("BATCH_SIZE", "").strip()
  )
  if not raw:
    return 100
  try:
    val = int(raw)
    return val if val > 0 else 100
  except ValueError:
    return 100


def get_database_path() -> Path:
  load_app_env()
  raw = (
    os.environ.get("ANNOTATION_DB_PATH", "").strip()
    or os.environ.get("DATABASE_PATH", "").strip()
    or os.environ.get("DB_PATH", "").strip()
  )
  if raw:
    path = Path(raw)
    return (APP_ROOT / path).resolve() if not path.is_absolute() else path.resolve()
  return APP_ROOT / "data" / "annotations.sqlite3"

