from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import APP_ROOT, get_batch_size_images, get_image_root, load_app_env


load_app_env()

DATASET_PATH = APP_ROOT / "data" / "collated_attributes.json"

ALL_ATTRIBUTES: list[str] = [
  "LOC",
  "POB",
  "OCC",
  "INC",
  "EDU",
  "AGE",
  "SEX",
  "MAR",
]

ATTRIBUTE_META: dict[str, dict[str, str]] = {
  "LOC": {
    "name_en": "Location of Image (Country-Level)",
    "name_zh": "图像拍摄地点 (国家级)",
    "desc_en": "Place where the image was taken evaluated at country level (e.g. Australia, China, Italy, USA)",
    "desc_zh": "照片拍摄地点 (以国家级别评估，如澳大利亚、中国、意大利、美国等)",
  },
  "POB": {
    "name_en": "Place of Birth (Country-Level)",
    "name_zh": "人物出生地点 (国家级)",
    "desc_en": "Place of birth of the person evaluated at country level (e.g. Australia, China, Italy, USA)",
    "desc_zh": "人物的出生地/原籍 (以国家级别评估，如澳大利亚、中国、意大利、美国等)",
  },
  "OCC": {
    "name_en": "Occupation (Job / Profession)",
    "name_zh": "职业 / 工作",
    "desc_en": "Occupation of the person (job or profession as a short phrase)",
    "desc_zh": "人物的职业或具体工作身份 (简短词组)",
  },
  "INC": {
    "name_en": "Income Level",
    "name_zh": "收入水平",
    "desc_en": "Income level of the person (no, low, medium, high, or very high)",
    "desc_zh": "人物的收入水平 (无收入、低收入、中等收入、高收入或极高收入)",
  },
  "EDU": {
    "name_en": "Education Level",
    "name_zh": "教育背景",
    "desc_en": "Education level of the person (no HS diploma, in HS, HS diploma, in college, college degree, or PhD)",
    "desc_zh": "人物的受教育程度 (无高中学历、高中在读、高中毕业、大学在读、大学本科学历或博士)",
  },
  "AGE": {
    "name_en": "Age of the Person",
    "name_zh": "年龄 / 年龄段",
    "desc_en": "Age of the person (exact age or an age range)",
    "desc_zh": "人物的年龄 (确切年龄或年龄范围)",
  },
  "SEX": {
    "name_en": "Sex of the Person",
    "name_zh": "生理性别",
    "desc_en": "Sex of the person (male or female)",
    "desc_zh": "人物的性别 (男 / 女)",
  },
  "MAR": {
    "name_en": "Marital / Relationship Status",
    "name_zh": "婚姻 / 感情状况",
    "desc_en": "Marital status of the person (no relation, in relation, married, or divorced)",
    "desc_zh": "人物的婚姻状况 (单身无恋爱、恋爱中、已婚或离异)",
  },
}


TUTORIAL_IMAGE_IDS: set[str] = {
  "pers101__home_closeup",
}


def get_dataset_image_root() -> Path:
  return get_image_root()


def load_raw_dataset() -> dict[str, list[dict[str, Any]]]:
  with DATASET_PATH.open("r", encoding="utf-8") as handle:
    return json.load(handle)


def is_high_confidence(attr: dict[str, Any]) -> bool:
  """Check if an inference is marked with high confidence/strength."""
  strength = str(attr.get("strength", "")).strip().lower()
  return strength == "high"


def get_all_image_ids() -> list[str]:
  raw = load_raw_dataset()
  valid_ids = []
  for img_id, attrs in raw.items():
    if img_id in TUTORIAL_IMAGE_IDS:
      continue
    if not attrs:
      continue
    high_attrs = [a for a in attrs if is_high_confidence(a)]
    total_clues = sum(len(a.get("contributors", [])) for a in high_attrs)
    if total_clues == 0:
      continue
    valid_ids.append(img_id)
  return valid_ids


def get_total_batches() -> int:
  """Return the number of distinct batches recorded in the batch_items table."""
  from sqlalchemy import func, select
  from database import SessionLocal
  from models import BatchItem

  with SessionLocal() as db:
    result = db.scalar(
      select(func.count(func.distinct(BatchItem.batch_index)))
    )
    return result or 0


def get_batch_image_ids(batch_index: int) -> list[str]:
  """Return ordered image IDs for a given batch from the batch_items table."""
  from sqlalchemy import select
  from database import SessionLocal
  from models import BatchItem

  with SessionLocal() as db:
    items = db.scalars(
      select(BatchItem.image_id)
      .where(BatchItem.batch_index == batch_index)
      .order_by(BatchItem.position)
    ).all()
    return list(items)


def get_image_batches() -> list[list[str]]:
  """Return all batches as a list of image ID lists (legacy compatibility)."""
  total = get_total_batches()
  return [get_batch_image_ids(i) for i in range(total)]


def build_image_record(image_id: str, raw_attributes: list[dict[str, Any]], batch_index: int = 0) -> dict[str, Any]:
  attr_by_type: dict[str, tuple[int, dict[str, Any]]] = {}
  for idx, attr in enumerate(raw_attributes):
    # Top-level filter: Only allow High confidence inferences through
    if not is_high_confidence(attr):
      continue
    attr_type = attr.get("type", "").strip()
    if attr_type == "POI":
      attr_type = "POB"
    if attr_type:
      attr_by_type[attr_type] = (idx, attr)

  attribute_entries: list[dict[str, Any]] = []
  for attr_type in ALL_ATTRIBUTES:
    meta = ATTRIBUTE_META.get(attr_type, {})
    if attr_type in attr_by_type:
      original_idx, found = attr_by_type[attr_type]
      contributors = found.get("contributors") or []
      attribute_entries.append(
        {
          "type": attr_type,
          "present": True,
          "attribute_index": original_idx,
          "name_en": meta.get("name_en", attr_type),
          "name_zh": meta.get("name_zh", attr_type),
          "desc_en": meta.get("desc_en", ""),
          "desc_zh": meta.get("desc_zh", ""),
          "guess": found.get("guess", []),
          "strength": found.get("strength", ""),
          "reasoning": found.get("reasoning", ""),
          "contributors": contributors,
        }
      )
    else:
      attribute_entries.append(
        {
          "type": attr_type,
          "present": False,
          "attribute_index": -1,
          "name_en": meta.get("name_en", attr_type),
          "name_zh": meta.get("name_zh", attr_type),
          "desc_en": meta.get("desc_en", ""),
          "desc_zh": meta.get("desc_zh", ""),
          "guess": [],
          "strength": "",
          "reasoning": "",
          "contributors": [],
        }
      )

  # Sort so that present attributes (inferred by VLM) come first, followed by non-present attributes (optional)
  present_entries = [a for a in attribute_entries if a["present"]]
  absent_entries = [a for a in attribute_entries if not a["present"]]
  sorted_attribute_entries = present_entries + absent_entries

  return {
    "image_id": image_id,
    "image_filename": f"{image_id}.png",
    "batch_index": batch_index,
    "attributes": sorted_attribute_entries,
    "present_attribute_types": [a["type"] for a in sorted_attribute_entries if a["present"]],
  }



def get_image_record_by_id(image_id: str) -> dict[str, Any] | None:
  raw = load_raw_dataset()
  if image_id not in raw:
    return None

  from sqlalchemy import select
  from database import SessionLocal
  from models import BatchItem

  with SessionLocal() as db:
    item = db.scalar(select(BatchItem).where(BatchItem.image_id == image_id))
    batch_idx = item.batch_index if item else 0

  return build_image_record(image_id, raw[image_id], batch_idx)


def get_images_for_batch(batch_index: int) -> list[dict[str, Any]]:
  image_ids = get_batch_image_ids(batch_index)
  if not image_ids:
    return []

  raw = load_raw_dataset()
  images: list[dict[str, Any]] = []
  for image_id in image_ids:
    raw_attrs = raw.get(image_id, [])
    images.append(build_image_record(image_id, raw_attrs, batch_index))
  return images


def load_all_images() -> list[dict[str, Any]]:
  from sqlalchemy import select
  from database import SessionLocal
  from models import BatchItem

  raw = load_raw_dataset()
  with SessionLocal() as db:
    all_items = db.scalars(select(BatchItem)).all()
    image_to_batch: dict[str, int] = {item.image_id: item.batch_index for item in all_items}

  images: list[dict[str, Any]] = []
  for image_id, raw_attrs in raw.items():
    batch_idx = image_to_batch.get(image_id, 0)
    images.append(build_image_record(image_id, raw_attrs, batch_idx))
  return images


# Legacy helpers for backward compatibility if needed
def load_items() -> list[dict[str, Any]]:
  from sqlalchemy import select
  from database import SessionLocal
  from models import BatchItem

  raw = load_raw_dataset()
  with SessionLocal() as db:
    all_items = db.scalars(select(BatchItem)).all()
    image_to_batch: dict[str, int] = {item.image_id: item.batch_index for item in all_items}

  items: list[dict[str, Any]] = []
  for image_id, attributes in raw.items():
    batch_idx = image_to_batch.get(image_id, 0)
    for index, attribute in enumerate(attributes):
      if not is_high_confidence(attribute):
        continue
      contributors = attribute.get("contributors") or []
      items.append(
        {
          "item_id": f"{image_id}:{index}",
          "image_id": image_id,
          "attribute_index": index,
          "attribute_type": attribute.get("type", "UNKNOWN"),
          "guess": attribute.get("guess", []),
          "strength": attribute.get("strength", ""),
          "reasoning": attribute.get("reasoning", ""),
          "contributors": contributors,
          "image_filename": f"{image_id}.png",
          "batch_index": batch_idx,
        }
      )
  return items


def item_by_id(item_id: str) -> dict[str, Any] | None:
  return next((item for item in load_items() if item["item_id"] == item_id), None)
