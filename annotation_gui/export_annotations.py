from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parent
SRC_ROOT = APP_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))

from database import SessionLocal, init_db  # noqa: E402
from models import Annotation, User  # noqa: E402


def contributor_key(contributor: dict, index: int, seen: set[str]) -> str:
  name = str(contributor.get("object") or f"clue_{index + 1}").strip()
  if not name:
    name = f"clue_{index + 1}"

  key = name
  suffix = 2
  while key in seen:
    key = f"{name} ({suffix})"
    suffix += 1
  seen.add(key)
  return key


def serialize_annotation(annotation: Annotation) -> dict:
  contributors = json.loads(annotation.contributors_json)
  valid_indices = set(json.loads(annotation.valid_contributor_indices_json))
  seen: set[str] = set()
  valid_contributors = {
    contributor_key(contributor, index, seen): index in valid_indices
    for index, contributor in enumerate(contributors)
  }

  return {
    "username_hash": annotation.user.username_hash,
    "display_name": annotation.user.display_name,
    "image_id": annotation.image_id,
    "attribute_index": annotation.attribute_index,
    "attribute_type": annotation.attribute_type,
    "guess": json.loads(annotation.guess_json),
    "strength": annotation.strength,
    "reasoning": annotation.reasoning,
    "contributors": contributors,
    "decision": annotation.decision,
    "error_category": annotation.error_category,
    "valid_contributors": valid_contributors,
    "comment": annotation.comment,
    "created_at": annotation.created_at.isoformat(),
    "updated_at": annotation.updated_at.isoformat(),
  }


def export_annotations(output_path: Path, output_format: str) -> int:
  init_db()
  with SessionLocal() as db:
    annotations = (
      db.query(Annotation)
      .join(User)
      .order_by(User.display_name, Annotation.image_id, Annotation.attribute_index)
      .all()
    )
    records = [serialize_annotation(annotation) for annotation in annotations]

  output_path.parent.mkdir(parents=True, exist_ok=True)
  with output_path.open("w", encoding="utf-8") as handle:
    if output_format == "jsonl":
      for record in records:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    else:
      json.dump(records, handle, ensure_ascii=False, indent=2)
      handle.write("\n")

  return len(records)


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description="Export saved SynthPAI annotations to JSON.")
  parser.add_argument(
    "--output",
    type=Path,
    default=APP_ROOT / "data" / "annotations_export.json",
    help="Output path. Defaults to app/data/annotations_export.json.",
  )
  parser.add_argument(
    "--format",
    choices=("json", "jsonl"),
    default="json",
    help="Export format.",
  )
  return parser.parse_args()


def main() -> None:
  args = parse_args()
  count = export_annotations(args.output, args.format)
  print(f"Exported {count} annotations to {args.output}")


if __name__ == "__main__":
  main()
