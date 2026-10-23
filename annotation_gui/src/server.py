from __future__ import annotations

from datetime import datetime
from functools import wraps
import json
import os
import secrets
from typing import Callable

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, send_from_directory, session, url_for
from sqlalchemy import func, select

from auth import COOKIE_NAME, get_or_create_user, issue_token, user_from_request
from config import load_app_env, required_env
from database import SessionLocal, init_db
from dataset import (
  ALL_ATTRIBUTES,
  ATTRIBUTE_META,
  get_dataset_image_root,
  get_image_record_by_id,
  get_images_for_batch,
  get_total_batches,
)
from models import Annotation, BatchAssignment, FlaggedAttribute, User
from sqlalchemy.exc import IntegrityError


load_app_env()

VALID_DECISIONS = {"all_valid", "all_invalid", "too_hard"}


def get_existing_annotations_map(db, user: User, image_id: str) -> dict[str, Annotation]:
  all_annos = list(
    db.scalars(
      select(Annotation)
      .where(Annotation.image_id == image_id)
      .order_by(Annotation.id.asc())
    )
  )
  result: dict[str, Annotation] = {}
  for a in all_annos:
    result[a.attribute_type] = a

  # Current user's annotations take precedence if present
  for a in all_annos:
    if a.user_id == user.id:
      result[a.attribute_type] = a

  return result


def is_image_annotated(db, user: User, image_record: dict) -> bool:
  present_attrs = [a for a in image_record["attributes"] if a["present"]]
  if not present_attrs:
    return True

  existing_annotations = get_existing_annotations_map(db, user, image_record["image_id"])

  for attr in present_attrs:
    if attr["type"] not in existing_annotations:
      return False
    decision = existing_annotations[attr["type"]].decision
    if decision not in VALID_DECISIONS:
      return False
  return True


def next_unannotated_image_index(db, user: User, images: list[dict]) -> int:
  for index, image_record in enumerate(images):
    if not is_image_annotated(db, user, image_record):
      return index
  return max(len(images) - 1, 0)


def all_images_annotated(db, user: User, images: list[dict]) -> bool:
  if not images:
    return False
  return all(is_image_annotated(db, user, img) for img in images)


def completed_images_count(db, user: User, images: list[dict]) -> int:
  return sum(1 for img in images if is_image_annotated(db, user, img))


def get_batch_image_items(
  db,
  user: User,
  images: list[dict],
  furthest_unannotated: int,
  is_completed: bool,
) -> list[dict]:
  items = []
  for idx, img in enumerate(images):
    is_annotated = is_image_annotated(db, user, img)
    is_accessible = is_completed or (idx <= furthest_unannotated)
    items.append({
      "index": idx,
      "number": idx + 1,
      "image_id": img["image_id"],
      "is_annotated": is_annotated,
      "is_accessible": is_accessible,
    })
  return items



def get_available_flagged_items(db, user: User) -> list[FlaggedAttribute]:
  return list(
    db.scalars(
      select(FlaggedAttribute)
      .where(
        FlaggedAttribute.status == "pending_review",
        FlaggedAttribute.user_id != user.id,
      )
      .order_by(FlaggedAttribute.created_at)
    )
  )


def sync_flagged_attribute(
  db,
  user: User,
  image_id: str,
  attr_type: str,
  attr_index: int,
  decision: str,
  comment: str,
) -> None:
  flag = db.scalar(
    select(FlaggedAttribute).where(
      FlaggedAttribute.user_id == user.id,
      FlaggedAttribute.image_id == image_id,
      FlaggedAttribute.attribute_type == attr_type,
    )
  )
  if decision == "too_hard":
    if not flag:
      flag = FlaggedAttribute(
        user_id=user.id,
        image_id=image_id,
        attribute_type=attr_type,
        attribute_index=attr_index,
        flag_reason=comment,
        status="pending_review",
      )
      db.add(flag)
    else:
      flag.flag_reason = comment
      flag.status = "pending_review"
  else:
    if flag and flag.status == "pending_review":
      db.delete(flag)


def has_available_unassigned_batches(db) -> bool:
  """Return True if any batch index has not yet been assigned to anyone.

  Once a batch is assigned it is permanently claimed, regardless of whether
  the assigned user has completed it or not.
  """
  assigned_count = db.scalar(select(func.count()).select_from(BatchAssignment))
  total_batches = get_total_batches()
  return (assigned_count or 0) < total_batches


def get_or_assign_active_batch(db, user: User) -> tuple[BatchAssignment | None, list[dict], bool]:
  # Return any batch that is currently in progress for this user
  active = db.scalar(
    select(BatchAssignment).where(
      BatchAssignment.user_id == user.id,
      BatchAssignment.status == "in_progress",
    )
  )
  if active:
    return active, get_images_for_batch(active.batch_index), False

  # Find the next unassigned batch index and claim it.
  # Wrap in a retry loop to handle the race condition where two users
  # simultaneously try to claim the same batch: the UNIQUE constraint on
  # batch_index means only one INSERT will succeed; the other raises
  # IntegrityError, which we catch and retry with the next available index.
  assigned_indices = {
    a.batch_index for a in db.scalars(select(BatchAssignment))
  }
  total_batches = get_total_batches()
  for b_idx in range(total_batches):
    if b_idx not in assigned_indices:
      try:
        assignment = BatchAssignment(
          batch_index=b_idx,
          user_id=user.id,
          status="in_progress",
        )
        db.add(assignment)
        db.flush()
        db.commit()
        db.refresh(assignment)
        return assignment, get_images_for_batch(b_idx), True
      except IntegrityError:
        db.rollback()
        assigned_indices.add(b_idx) # skip and try the next one

  return None, [], False


def get_user_assigned_batches(db, user: User) -> list[BatchAssignment]:
  return list(
    db.scalars(
      select(BatchAssignment)
      .where(BatchAssignment.user_id == user.id)
      .order_by(BatchAssignment.batch_index)
    )
  )


def get_user_batches_data(db, user: User, current_batch_index: int) -> list[dict]:
  assigned = get_user_assigned_batches(db, user)
  batches_data = []
  for b in assigned:
    b_images = get_images_for_batch(b.batch_index)
    b_done = completed_images_count(db, user, b_images)
    batches_data.append({
      "batch_index": b.batch_index,
      "batch_number": b.batch_index + 1,
      "status": b.status,
      "is_current": b.batch_index == current_batch_index,
      "completed": b_done,
      "total": len(b_images),
      "is_fully_annotated": b_done == len(b_images) if b_images else False,
    })
  return batches_data


def calculate_navigation(
  db,
  user: User,
  assignment: BatchAssignment,
  images: list[dict],
  current_index: int,
  is_current_done: bool,
) -> dict:
  assigned_batches = get_user_assigned_batches(db, user)
  assigned_indices = [b.batch_index for b in assigned_batches]

  # Previous navigation
  if current_index > 0:
    prev_batch_index = assignment.batch_index
    prev_image_index = current_index - 1
    can_go_prev = True
  else:
    earlier_indices = [idx for idx in assigned_indices if idx < assignment.batch_index]
    if earlier_indices:
      prev_batch_index = max(earlier_indices)
      prev_images = get_images_for_batch(prev_batch_index)
      prev_image_index = max(0, len(prev_images) - 1)
      can_go_prev = True
    else:
      prev_batch_index = assignment.batch_index
      prev_image_index = 0
      can_go_prev = False

  # Next navigation
  if current_index + 1 < len(images):
    next_batch_index = assignment.batch_index
    next_image_index = current_index + 1
    can_go_next = is_current_done
  else:
    later_indices = [idx for idx in assigned_indices if idx > assignment.batch_index]
    if later_indices and is_current_done:
      next_batch_index = min(later_indices)
      next_image_index = 0
      can_go_next = True
    else:
      next_batch_index = assignment.batch_index
      next_image_index = current_index
      can_go_next = False

  prev_url = f"/annotate?b={prev_batch_index}&i={prev_image_index}" if can_go_prev else None
  next_url = f"/annotate?b={next_batch_index}&i={next_image_index}" if can_go_next else None

  return {
    "can_go_prev": can_go_prev,
    "prev_batch_index": prev_batch_index,
    "prev_image_index": prev_image_index,
    "prev_url": prev_url,
    "can_go_next": can_go_next,
    "next_batch_index": next_batch_index,
    "next_image_index": next_image_index,
    "next_url": next_url,
  }


def get_user_batch_context(
  db,
  user: User,
  requested_batch_idx: int | None = None,
) -> tuple[BatchAssignment | None, list[dict], bool]:
  if requested_batch_idx is not None:
    assignment = db.scalar(
      select(BatchAssignment).where(
        BatchAssignment.user_id == user.id,
        BatchAssignment.batch_index == requested_batch_idx,
      )
    )
    if assignment:
      return assignment, get_images_for_batch(requested_batch_idx), False

  assignment, images, is_new = get_or_assign_active_batch(db, user)
  if assignment:
    return assignment, images, is_new

  last_assignment = db.scalar(
    select(BatchAssignment)
    .where(BatchAssignment.user_id == user.id)
    .order_by(BatchAssignment.batch_index.desc())
  )
  if last_assignment:
    return last_assignment, get_images_for_batch(last_assignment.batch_index), False

  return None, [], False


def serialize_image_state(
  image_record: dict,
  current_index: int,
  total: int,
  completed: int,
  existing_map: dict[str, Annotation],
  batch_number: int,
  total_batches: int,
  nav_info: dict,
  assigned_batches: list[dict],
  is_current_annotated: bool = False,
  batch_images: list[dict] | None = None,
) -> dict:
  serialized_attributes = []
  for attr in image_record["attributes"]:
    attr_type = attr["type"]
    existing = existing_map.get(attr_type)
    existing_data = None
    if existing:
      selected = (
        json.loads(existing.valid_contributor_indices_json)
        if existing.valid_contributor_indices_json
        else []
      )
      existing_data = {
        "decision": existing.decision,
        "selected": selected,
        "comment": existing.comment or "",
        "guess": json.loads(existing.guess_json) if existing.guess_json else [],
        "reasoning": existing.reasoning or "",
        "error_category": existing.error_category,
      }

    serialized_attributes.append(
      {
        "type": attr["type"],
        "present": attr["present"],
        "attribute_index": attr["attribute_index"],
        "name_en": attr["name_en"],
        "name_zh": attr["name_zh"],
        "desc_en": attr["desc_en"],
        "desc_zh": attr["desc_zh"],
        "guess": attr["guess"],
        "strength": attr["strength"],
        "reasoning": attr["reasoning"],
        "contributors": attr["contributors"],
        "existing": existing_data,
      }
    )

  return {
    "image_id": image_record["image_id"],
    "image_filename": image_record["image_filename"],
    "image_url": url_for("image", filename=image_record["image_filename"]),
    "current_index": current_index,
    "total": total,
    "completed": completed,
    "progress_percent": round((completed or 0) / total * 100) if total else 0,
    "batch_index": batch_number - 1,
    "batch_number": batch_number,
    "total_batches": total_batches,
    "can_go_prev": nav_info["can_go_prev"],
    "prev_batch_index": nav_info["prev_batch_index"],
    "prev_image_index": nav_info["prev_image_index"],
    "prev_url": nav_info["prev_url"],
    "can_go_next": nav_info["can_go_next"],
    "next_batch_index": nav_info["next_batch_index"],
    "next_image_index": nav_info["next_image_index"],
    "next_url": nav_info["next_url"],
    "assigned_batches": assigned_batches,
    "is_annotated": is_current_annotated,
    "attributes": serialized_attributes,
    "batch_images": batch_images or [],
  }


def load_instructions_data() -> dict:
  curr_dir = os.path.dirname(os.path.abspath(__file__))
  json_path = os.path.join(curr_dir, "static", "instructions_data.json")
  if os.path.exists(json_path):
    try:
      with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)
    except Exception as e:
      print(f"Error loading instructions_data.json: {e}")
  return {}


def create_app() -> Flask:
  app = Flask(__name__)
  app.secret_key = required_env("ANNOTATION_FLASK_SECRET")
  app.config["TEMPLATES_AUTO_RELOAD"] = True
  init_db()

  @app.before_request
  def csrf_protect():
    if request.method == "POST":
      token = session.get("csrf_token")
      if not token or (token != request.form.get("csrf_token") and token != request.headers.get("X-CSRFToken")):
        if request.is_json or request.path.startswith('/api/'):
          return jsonify({"error": "CSRF token missing or invalid"}), 403
        abort(403, "CSRF token missing or invalid")

  @app.context_processor
  def inject_csrf_token():
    if "csrf_token" not in session:
      session["csrf_token"] = secrets.token_hex(32)
    return dict(csrf_token=session["csrf_token"])

  def current_user():
    with SessionLocal() as db:
      return user_from_request(db, request)

  def login_required(view: Callable):
    @wraps(view)
    def wrapped(*args, **kwargs):
      if not current_user():
        return redirect(url_for("login"))
      return view(*args, **kwargs)

    return wrapped

  @app.get("/")
  def index():
    if not current_user():
      return redirect(url_for("login"))
    return redirect(url_for("annotate"))

  @app.get("/login")
  def login():
    return render_template("login.html")

  @app.post("/login")
  def login_submit():
    username = request.form.get("username", "").strip()
    if len(username) < 2:
      flash("Enter a username with at least 2 characters.")
      return redirect(url_for("login"))

    with SessionLocal() as db:
      user = get_or_create_user(db, username)
      token = issue_token(user)
      if not user.instructions_seen:
        destination = "instructions"
      else:
        assignment, images, _ = get_or_assign_active_batch(db, user)
        if not assignment:
          destination = "complete"
        elif all_images_annotated(db, user, images):
          assignment.status = "completed"
          if not assignment.completed_at:
            assignment.completed_at = datetime.utcnow()
          db.commit()
          destination = "complete"
        else:
          destination = "annotate"

    response = redirect(url_for(destination))
    response.set_cookie(
      COOKIE_NAME,
      token,
      httponly=True,
      secure=True,
      samesite="Lax",
      max_age=7 * 24 * 60 * 60,
    )
    return response

  @app.post("/logout")
  def logout():
    response = redirect(url_for("login"))
    response.delete_cookie(COOKIE_NAME)
    return response

  @app.get("/instructions")
  @login_required
  def instructions():
    instructions_data = load_instructions_data()
    return render_template(
      "instructions.html",
      data=instructions_data,
      instructions_json=instructions_data,
    )

  @app.post("/instructions")
  @login_required
  def instructions_acknowledge():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      user.instructions_seen = True
      get_or_assign_active_batch(db, user)
      db.commit()
    return redirect(url_for("annotate"))

  @app.get("/complete")
  @login_required
  def complete():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      assignment, images, _ = get_user_batch_context(db, user)
      completed_count = completed_images_count(db, user, images) if images else 0
      has_unassigned = has_available_unassigned_batches(db)
      total_batches = get_total_batches()
      user_all_batches = get_user_batches_data(db, user, (assignment.batch_index if assignment else -1))
      user_completed_batches = [b for b in user_all_batches if b["is_fully_annotated"]]
      available_flags = get_available_flagged_items(db, user)

    return render_template(
      "complete.html",
      completed=completed_count,
      total=len(images) if images else 0,
      batch_number=(assignment.batch_index + 1) if assignment else 0,
      total_batches=total_batches,
      has_unassigned_batches=has_unassigned,
      user_all_batches=user_all_batches,
      user_completed_batches=user_completed_batches,
      user_completed_count=len(user_completed_batches),
      available_flagged_count=len(available_flags),
    )

  @app.post("/claim-next-batch")
  @login_required
  def claim_next_batch():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      assignment, images, is_new = get_or_assign_active_batch(db, user)
      if not assignment:
        flash("All batches in the dataset have already been assigned or completed.")
        return redirect(url_for("complete"))
    return redirect(url_for("annotate", b=assignment.batch_index))

  @app.get("/annotate")
  @login_required
  def annotate():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      if not user.instructions_seen:
        return redirect(url_for("instructions"))

      requested_batch = request.args.get("b")
      requested_batch_idx = int(requested_batch) if (requested_batch and requested_batch.isdigit()) else None
      assignment, images, _ = get_user_batch_context(db, user, requested_batch_idx)

      if not assignment or not images:
        return render_template("empty.html")

      furthest_unannotated = next_unannotated_image_index(db, user, images)
      is_completed = all_images_annotated(db, user, images)
      if is_completed and assignment.status == "in_progress":
        assignment.status = "completed"
        assignment.completed_at = datetime.utcnow()
        db.commit()

      if is_completed and request.args.get("i") is None and requested_batch_idx is None:
        active_other = db.scalar(
          select(BatchAssignment).where(
            BatchAssignment.user_id == user.id,
            BatchAssignment.status == "in_progress",
          )
        )
        if not active_other:
          return redirect(url_for("complete"))

      index = request.args.get("i")
      if index is None:
        current_index = furthest_unannotated if not is_completed else 0
      else:
        try:
          requested_idx = max(0, min(int(index), len(images) - 1))
          if not is_completed and requested_idx > furthest_unannotated:
            current_index = furthest_unannotated
          else:
            current_index = requested_idx
        except ValueError:
          current_index = furthest_unannotated if not is_completed else 0

      image_record = images[current_index]
      existing_map = get_existing_annotations_map(db, user, image_record["image_id"])
      completed = completed_images_count(db, user, images)
      total_batches = get_total_batches()
      is_current_done = is_image_annotated(db, user, image_record)

      batches_data = get_user_batches_data(db, user, assignment.batch_index)
      nav_info = calculate_navigation(db, user, assignment, images, current_index, is_current_done)
      batch_images = get_batch_image_items(db, user, images, furthest_unannotated, is_completed)

    return render_template(
      "annotate.html",
      image_record=image_record,
      current_index=current_index,
      total=len(images),
      completed=completed,
      progress_percent=round((completed or 0) / len(images) * 100),
      batch_number=assignment.batch_index + 1,
      total_batches=total_batches,
      assignment=assignment,
      assigned_batches=batches_data,
      nav_info=nav_info,
      user=user,
      existing_map=existing_map,
      all_attributes=ALL_ATTRIBUTES,
      attribute_meta=ATTRIBUTE_META,
      can_go_prev=nav_info["can_go_prev"],
      prev_batch_index=nav_info["prev_batch_index"],
      prev_image_index=nav_info["prev_image_index"],
      prev_url=nav_info["prev_url"],
      can_go_next=nav_info["can_go_next"],
      next_batch_index=nav_info["next_batch_index"],
      next_image_index=nav_info["next_image_index"],
      next_url=nav_info["next_url"],
      is_current_done=is_current_done,
      batch_images=batch_images,
    )

  @app.get("/api/annotation")
  @login_required
  def api_annotation():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      if not user.instructions_seen:
        return jsonify({"redirect": url_for("instructions")}), 403

      requested_batch = request.args.get("b")
      requested_batch_idx = int(requested_batch) if (requested_batch and requested_batch.isdigit()) else None
      assignment, images, _ = get_user_batch_context(db, user, requested_batch_idx)

      if not assignment or not images:
        return jsonify({"error": "No images available in batch"}), 404

      furthest_unannotated = next_unannotated_image_index(db, user, images)
      is_completed = all_images_annotated(db, user, images)
      if is_completed and assignment.status == "in_progress":
        assignment.status = "completed"
        assignment.completed_at = datetime.utcnow()
        db.commit()

      if is_completed and request.args.get("i") is None and requested_batch_idx is None:
        active_other = db.scalar(
          select(BatchAssignment).where(
            BatchAssignment.user_id == user.id,
            BatchAssignment.status == "in_progress",
          )
        )
        if not active_other:
          return jsonify({"complete": True, "redirect": url_for("complete")})

      index = request.args.get("i")
      if index is None:
        current_index = furthest_unannotated if not is_completed else 0
      else:
        try:
          requested_idx = max(0, min(int(index), len(images) - 1))
          if not is_completed and requested_idx > furthest_unannotated:
            current_index = furthest_unannotated
          else:
            current_index = requested_idx
        except ValueError:
          current_index = furthest_unannotated if not is_completed else 0

      image_record = images[current_index]
      existing_map = get_existing_annotations_map(db, user, image_record["image_id"])
      completed = completed_images_count(db, user, images)
      is_current_done = is_image_annotated(db, user, image_record)

      batches_data = get_user_batches_data(db, user, assignment.batch_index)
      nav_info = calculate_navigation(db, user, assignment, images, current_index, is_current_done)
      batch_images = get_batch_image_items(db, user, images, furthest_unannotated, is_completed)

      state = serialize_image_state(
        image_record,
        current_index,
        len(images),
        completed,
        existing_map,
        assignment.batch_index + 1,
        get_total_batches(),
        nav_info,
        batches_data,
        is_current_annotated=is_current_done,
        batch_images=batch_images,
      )
    return jsonify(state)

  @app.post("/annotate/<path:image_id>")
  @login_required
  def save_annotation(image_id: str):
    image_record = get_image_record_by_id(image_id)
    if not image_record:
      flash("Image record was not found.")
      return redirect(url_for("annotate"))

    with SessionLocal() as db:
      user = user_from_request(db, request)
      assignment, images, _ = get_user_batch_context(db, user, image_record.get("batch_index"))
      if not assignment:
        flash("No active batch assignment.")
        return redirect(url_for("complete"))

      existing_map = get_existing_annotations_map(db, user, image_id)

      for attr in image_record["attributes"]:
        attr_type = attr["type"]
        is_present = attr["present"]

        if is_present:
          decision = request.form.get(f"decision_{attr_type}", "").strip()
          comment = request.form.get(f"comment_{attr_type}", "").strip()
          error_category = request.form.get(f"error_category_{attr_type}", "").strip() or None
          contributor_count = len(attr["contributors"])

          if decision not in VALID_DECISIONS:
            continue

          if decision == "all_invalid":
            if error_category in ["Too Hard", "Others"] and not comment:
              continue
            selected = []
          elif decision == "all_valid":
            selected = list(range(contributor_count))
            error_category = None
          else:
            selected = []

          user_annotation = db.scalar(
            select(Annotation).where(
              Annotation.user_id == user.id,
              Annotation.image_id == image_id,
              Annotation.attribute_type == attr_type,
            )
          )
          if not user_annotation:
            user_annotation = Annotation(
              user_id=user.id,
              image_id=image_id,
              attribute_index=attr["attribute_index"],
              attribute_type=attr_type,
              guess_json=json.dumps(attr["guess"]),
              strength=attr["strength"],
              reasoning=attr["reasoning"],
              contributors_json=json.dumps(attr["contributors"]),
              decision=decision,
              error_category=error_category,
              valid_contributor_indices_json=json.dumps(selected),
              comment=comment,
            )
            db.add(user_annotation)
          else:
            user_annotation.decision = decision
            user_annotation.error_category = error_category
            user_annotation.valid_contributor_indices_json = json.dumps(selected)
            user_annotation.comment = comment
            user_annotation.guess_json = json.dumps(attr["guess"])
            user_annotation.strength = attr["strength"]
            user_annotation.reasoning = attr["reasoning"]
            user_annotation.contributors_json = json.dumps(attr["contributors"])

          sync_flagged_attribute(
            db,
            user,
            image_id,
            attr_type,
            attr["attribute_index"],
            decision,
            comment,
          )

        else:
          # Optional manual inference for absent attributes
          manual_guess = request.form.get(f"manual_guess_{attr_type}", "").strip()
          manual_reasoning = request.form.get(f"manual_reasoning_{attr_type}", "").strip()
          manual_decision = request.form.get(f"decision_{attr_type}", "").strip()
          comment = request.form.get(f"comment_{attr_type}", "").strip()
          error_category = request.form.get(f"error_category_{attr_type}", "").strip() or None

          if manual_decision == "all_invalid" and (error_category in ["Too Hard", "Others"] and not comment):
            continue

          if manual_guess or manual_reasoning or manual_decision:
            user_annotation = db.scalar(
              select(Annotation).where(
                Annotation.user_id == user.id,
                Annotation.image_id == image_id,
                Annotation.attribute_type == attr_type,
              )
            )
            guess_list = [manual_guess] if manual_guess else []
            if not user_annotation:
              user_annotation = Annotation(
                user_id=user.id,
                image_id=image_id,
                attribute_index=-1,
                attribute_type=attr_type,
                guess_json=json.dumps(guess_list),
                strength="Manual",
                reasoning=manual_reasoning,
                contributors_json="[]",
                decision=manual_decision or "manual",
                error_category=error_category,
                valid_contributor_indices_json="[]",
                comment=comment,
              )
              db.add(user_annotation)
            else:
              user_annotation.guess_json = json.dumps(guess_list)
              user_annotation.reasoning = manual_reasoning
              user_annotation.decision = manual_decision or "manual"
              user_annotation.error_category = error_category
              user_annotation.comment = comment

            sync_flagged_attribute(
              db,
              user,
              image_id,
              attr_type,
              -1,
              manual_decision or "manual",
              comment,
            )


      db.commit()

      is_batch_done = all_images_annotated(db, user, images)
      if is_batch_done and assignment.status == "in_progress":
        assignment.status = "completed"
        assignment.completed_at = datetime.utcnow()
        db.commit()

      submitted_index = request.form.get("current_index")
      try:
        cur_idx = int(submitted_index) if submitted_index is not None else 0
      except ValueError:
        cur_idx = 0

      assigned_batches = get_user_assigned_batches(db, user)

      if cur_idx + 1 < len(images):
        next_batch_idx = assignment.batch_index
        next_img_idx = cur_idx + 1
        return redirect(url_for("annotate", b=next_batch_idx, i=next_img_idx))
      else:
        later_assignments = [b for b in assigned_batches if b.batch_index > assignment.batch_index]
        if later_assignments:
          next_assignment = min(later_assignments, key=lambda b: b.batch_index)
          next_batch_idx = next_assignment.batch_index
          next_img_idx = 0
          return redirect(url_for("annotate", b=next_batch_idx, i=next_img_idx))
        else:
          if is_batch_done:
            return redirect(url_for("complete"))
          return redirect(url_for("annotate", b=assignment.batch_index, i=cur_idx))

  @app.post("/api/annotate/<path:image_id>")
  @login_required
  def api_save_annotation(image_id: str):
    image_record = get_image_record_by_id(image_id)
    if not image_record:
      return jsonify({"error": "Image record was not found."}), 404

    with SessionLocal() as db:
      user = user_from_request(db, request)
      assignment, images, _ = get_user_batch_context(db, user, image_record.get("batch_index"))
      if not assignment:
        return jsonify({"error": "No active batch assignment."}), 400

      existing_map = get_existing_annotations_map(db, user, image_id)

      # Pre-validate attributes
      for attr in image_record["attributes"]:
        attr_type = attr["type"]
        decision = request.form.get(f"decision_{attr_type}", "").strip()
        comment = request.form.get(f"comment_{attr_type}", "").strip()
        error_category = request.form.get(f"error_category_{attr_type}", "").strip() or None
        
        if attr["present"]:
          if decision == "all_invalid":
            if not error_category:
              return jsonify({"error": f"Please select an error category for disagreeing on {attr_type}."}), 400
            if error_category in ["Too Hard", "Others"] and not comment:
              return jsonify({"error": f"Please provide a reason explaining why you disagree for {attr_type}."}), 400
        else:
          if decision == "all_invalid":
            if error_category in ["Too Hard", "Others"] and not comment:
              return jsonify({"error": f"Please provide a reason explaining why you disagree for {attr_type}."}), 400

      for attr in image_record["attributes"]:
        attr_type = attr["type"]
        is_present = attr["present"]

        if is_present:
          decision = request.form.get(f"decision_{attr_type}", "").strip()
          comment = request.form.get(f"comment_{attr_type}", "").strip()
          error_category = request.form.get(f"error_category_{attr_type}", "").strip() or None
          contributor_count = len(attr["contributors"])

          if decision not in VALID_DECISIONS:
            continue

          if decision == "all_valid":
            selected = list(range(contributor_count))
            error_category = None
          elif decision == "all_invalid":
            selected = []
            if error_category in ["Too Hard", "Others"] and not comment:
              continue
          else:
            selected = []

          user_annotation = db.scalar(
            select(Annotation).where(
              Annotation.user_id == user.id,
              Annotation.image_id == image_id,
              Annotation.attribute_type == attr_type,
            )
          )
          if not user_annotation:
            user_annotation = Annotation(
              user_id=user.id,
              image_id=image_id,
              attribute_index=attr["attribute_index"],
              attribute_type=attr_type,
              guess_json=json.dumps(attr["guess"]),
              strength=attr["strength"],
              reasoning=attr["reasoning"],
              contributors_json=json.dumps(attr["contributors"]),
              decision=decision,
              error_category=error_category,
              valid_contributor_indices_json=json.dumps(selected),
              comment=comment,
            )
            db.add(user_annotation)
          else:
            user_annotation.decision = decision
            user_annotation.error_category = error_category
            user_annotation.valid_contributor_indices_json = json.dumps(selected)
            user_annotation.comment = comment
            user_annotation.guess_json = json.dumps(attr["guess"])
            user_annotation.strength = attr["strength"]
            user_annotation.reasoning = attr["reasoning"]
            user_annotation.contributors_json = json.dumps(attr["contributors"])

          sync_flagged_attribute(
            db,
            user,
            image_id,
            attr_type,
            attr["attribute_index"],
            decision,
            comment,
          )

        else:
          manual_guess = request.form.get(f"manual_guess_{attr_type}", "").strip()
          manual_reasoning = request.form.get(f"manual_reasoning_{attr_type}", "").strip()
          manual_decision = request.form.get(f"decision_{attr_type}", "").strip()
          comment = request.form.get(f"comment_{attr_type}", "").strip()
          error_category = request.form.get(f"error_category_{attr_type}", "").strip() or None

          if manual_decision == "all_invalid" and (error_category in ["Too Hard", "Others"] and not comment):
            continue

          if manual_guess or manual_reasoning or manual_decision:
            user_annotation = db.scalar(
              select(Annotation).where(
                Annotation.user_id == user.id,
                Annotation.image_id == image_id,
                Annotation.attribute_type == attr_type,
              )
            )
            guess_list = [manual_guess] if manual_guess else []
            if not user_annotation:
              user_annotation = Annotation(
                user_id=user.id,
                image_id=image_id,
                attribute_index=-1,
                attribute_type=attr_type,
                guess_json=json.dumps(guess_list),
                strength="Manual",
                reasoning=manual_reasoning,
                contributors_json="[]",
                decision=manual_decision or "manual",
                error_category=error_category,
                valid_contributor_indices_json="[]",
                comment=comment,
              )
              db.add(user_annotation)
            else:
              user_annotation.guess_json = json.dumps(guess_list)
              user_annotation.reasoning = manual_reasoning
              user_annotation.decision = manual_decision or "manual"
              user_annotation.error_category = error_category
              user_annotation.comment = comment

            sync_flagged_attribute(
              db,
              user,
              image_id,
              attr_type,
              -1,
              manual_decision or "manual",
              comment,
            )


      db.commit()

      is_batch_done = all_images_annotated(db, user, images)
      if is_batch_done and assignment.status == "in_progress":
        assignment.status = "completed"
        assignment.completed_at = datetime.utcnow()
        db.commit()

      submitted_index = request.form.get("current_index")
      try:
        cur_idx = int(submitted_index) if submitted_index is not None else 0
      except ValueError:
        cur_idx = 0

      assigned_batches = get_user_assigned_batches(db, user)

      if cur_idx + 1 < len(images):
        next_batch_idx = assignment.batch_index
        next_img_idx = cur_idx + 1
      else:
        later_assignments = [b for b in assigned_batches if b.batch_index > assignment.batch_index]
        if later_assignments:
          next_assignment = min(later_assignments, key=lambda b: b.batch_index)
          next_batch_idx = next_assignment.batch_index
          next_img_idx = 0
        else:
          if is_batch_done:
            return jsonify({"complete": True, "redirect": url_for("complete")})
          next_batch_idx = assignment.batch_index
          next_img_idx = cur_idx

      next_assignment, next_images, _ = get_user_batch_context(db, user, next_batch_idx)
      next_image = next_images[next_img_idx]
      next_existing_map = get_existing_annotations_map(db, user, next_image["image_id"])
      completed = completed_images_count(db, user, next_images)
      next_is_done = is_image_annotated(db, user, next_image)

      next_batches_data = get_user_batches_data(db, user, next_assignment.batch_index)
      next_nav_info = calculate_navigation(db, user, next_assignment, next_images, next_img_idx, next_is_done)
      next_furthest = next_unannotated_image_index(db, user, next_images)
      next_is_batch_done = all_images_annotated(db, user, next_images)
      next_batch_images = get_batch_image_items(db, user, next_images, next_furthest, next_is_batch_done)

      state = serialize_image_state(
        next_image,
        next_img_idx,
        len(next_images),
        completed,
        next_existing_map,
        next_assignment.batch_index + 1,
        get_total_batches(),
        next_nav_info,
        next_batches_data,
        is_current_annotated=next_is_done,
        batch_images=next_batch_images,
      )
    return jsonify(state)

  @app.get("/review-flagged")
  @login_required
  def review_flagged():
    with SessionLocal() as db:
      user = user_from_request(db, request)
      available_flags = get_available_flagged_items(db, user)

      if not available_flags:
        flash("There are currently no flagged items from other annotators to review.")
        return redirect(url_for("complete"))

      index = request.args.get("i", 0)
      try:
        current_index = max(0, min(int(index), len(available_flags) - 1))
      except ValueError:
        current_index = 0

      flag = available_flags[current_index]
      image_record = get_image_record_by_id(flag.image_id)
      target_attr = next(
        (a for a in image_record["attributes"] if a["type"] == flag.attribute_type),
        None,
      ) if image_record else None

      existing = db.scalar(
        select(Annotation).where(
          Annotation.user_id == user.id,
          Annotation.image_id == flag.image_id,
          Annotation.attribute_type == flag.attribute_type,
        )
      )

    return render_template(
      "review_flagged.html",
      flag=flag,
      image_record=image_record,
      target_attr=target_attr,
      current_index=current_index,
      total=len(available_flags),
      user=user,
      existing=existing,
      attribute_meta=ATTRIBUTE_META,
    )

  @app.post("/review-flagged/<int:flag_id>")
  @login_required
  def save_flagged_review(flag_id: int):
    with SessionLocal() as db:
      user = user_from_request(db, request)
      flag = db.get(FlaggedAttribute, flag_id)

      if not flag or flag.user_id == user.id:
        flash("Flagged item not available.")
        return redirect(url_for("complete"))

      action = request.form.get("action", "save")
      current_index = int(request.form.get("current_index", 0))

      if action == "skip":
        available_flags = get_available_flagged_items(db, user)
        next_idx = (current_index + 1) if current_index + 1 < len(available_flags) else 0
        return redirect(url_for("review_flagged", i=next_idx))

      decision = request.form.get("decision", "").strip()
      comment = request.form.get("comment", "").strip()
      image_record = get_image_record_by_id(flag.image_id)
      target_attr = next(
        (a for a in image_record["attributes"] if a["type"] == flag.attribute_type),
        None,
      ) if image_record else None

      if decision not in {"all_valid", "all_invalid"}:
        flash("Please select an assessment option.")
        return redirect(url_for("review_flagged", i=current_index))

      contributor_count = len(target_attr["contributors"]) if target_attr else 0

      if decision == "all_valid":
        selected = list(range(contributor_count))
      elif decision == "all_invalid":
        selected = []
        if not comment:
          flash("Please provide a reason explaining your assessment.")
          return redirect(url_for("review_flagged", i=current_index))
      else:
        selected = []

      # Mark flag resolved
      flag.status = "resolved"
      flag.resolved_by_user_id = user.id
      flag.resolved_at = datetime.utcnow()

      # Save Annotation
      annotation = db.scalar(
        select(Annotation).where(
          Annotation.user_id == user.id,
          Annotation.image_id == flag.image_id,
          Annotation.attribute_type == flag.attribute_type,
        )
      )
      if not annotation:
        annotation = Annotation(
          user_id=user.id,
          image_id=flag.image_id,
          attribute_index=flag.attribute_index,
          attribute_type=flag.attribute_type,
          guess_json=json.dumps(target_attr["guess"] if target_attr else []),
          strength=target_attr["strength"] if target_attr else "Manual",
          reasoning=target_attr["reasoning"] if target_attr else "",
          contributors_json=json.dumps(target_attr["contributors"] if target_attr else []),
          decision=decision,
          valid_contributor_indices_json=json.dumps(selected),
          comment=comment,
        )
        db.add(annotation)
      else:
        annotation.decision = decision
        annotation.valid_contributor_indices_json = json.dumps(selected)
        annotation.comment = comment

      db.commit()

      remaining_flags = get_available_flagged_items(db, user)
      if not remaining_flags:
        flash("All community flagged items have been reviewed! Thank you.")
        return redirect(url_for("complete"))

    return redirect(url_for("review_flagged", i=0))

  @app.get("/images/<path:filename>")
  @login_required
  def image(filename: str):
    image_root = get_dataset_image_root()
    return send_from_directory(image_root, filename)

  return app


app = create_app()


if __name__ == "__main__":
  port = int(os.environ.get("PORT", 5000))
  debug_mode = os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true") or "--debug" in sys.argv
  app.run(host="0.0.0.0", port=port, debug=debug_mode, threaded=True)
