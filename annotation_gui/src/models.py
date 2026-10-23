from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class User(Base):
  __tablename__ = "users"

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  username_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
  display_name: Mapped[str] = mapped_column(String(80), nullable=False)
  instructions_seen: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
  created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

  annotations: Mapped[list["Annotation"]] = relationship(back_populates="user", cascade="all, delete-orphan")
  batch_assignments: Mapped[list["BatchAssignment"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class BatchAssignment(Base):
  __tablename__ = "batch_assignments"

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  batch_index: Mapped[int] = mapped_column(Integer, unique=True, nullable=False, index=True)
  user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
  status: Mapped[str] = mapped_column(String(20), default="in_progress", nullable=False) # 'in_progress', 'completed'
  assigned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
  completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

  user: Mapped[User] = relationship(back_populates="batch_assignments")


class BatchItem(Base):
  """Frozen image-to-batch mapping, seeded once from the dataset at startup.

  This is the single source of truth for which images belong to which batch
  and in what order. Once seeded, batch boundaries are independent of the
  dataset JSON file's ordering.
  """
  __tablename__ = "batch_items"

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  batch_index: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
  image_id: Mapped[str] = mapped_column(String(120), nullable=False, unique=True, index=True)
  position: Mapped[int] = mapped_column(Integer, nullable=False) # ordering within the batch


class Annotation(Base):
  __tablename__ = "annotations"
  __table_args__ = (
    UniqueConstraint("user_id", "image_id", "attribute_type", name="uq_user_attribute_annotation"),
    CheckConstraint("decision IN ('all_valid', 'all_invalid', 'too_hard', 'manual')", name="ck_annotation_decision"),
  )

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
  image_id: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
  attribute_index: Mapped[int] = mapped_column(Integer, nullable=False)
  attribute_type: Mapped[str] = mapped_column(String(20), nullable=False)
  guess_json: Mapped[str] = mapped_column(Text, nullable=False)
  strength: Mapped[str] = mapped_column(String(40), nullable=False)
  reasoning: Mapped[str] = mapped_column(Text, nullable=False)
  contributors_json: Mapped[str] = mapped_column(Text, nullable=False)
  decision: Mapped[str] = mapped_column(String(20), nullable=False)
  error_category: Mapped[str | None] = mapped_column(String, nullable=True)
  valid_contributor_indices_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
  comment: Mapped[str] = mapped_column(Text, default="", nullable=False)
  created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
  updated_at: Mapped[datetime] = mapped_column(
    DateTime,
    default=datetime.utcnow,
    onupdate=datetime.utcnow,
    nullable=False,
  )

  user: Mapped[User] = relationship(back_populates="annotations")

  @property
  def valid_contributor_indices(self) -> list[int]:
    import json
    if not self.valid_contributor_indices_json:
      return []
    try:
      return json.loads(self.valid_contributor_indices_json)
    except Exception:
      return []

class FlaggedAttribute(Base):
  __tablename__ = "flagged_attributes"
  __table_args__ = (
    UniqueConstraint("user_id", "image_id", "attribute_type", name="uq_user_image_attribute_flag"),
  )

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
  image_id: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
  attribute_type: Mapped[str] = mapped_column(String(20), nullable=False)
  attribute_index: Mapped[int] = mapped_column(Integer, default=-1, nullable=False)
  flag_reason: Mapped[str] = mapped_column(Text, default="", nullable=False)
  status: Mapped[str] = mapped_column(String(32), default="pending_review", nullable=False) # 'pending_review', 'resolved'
  created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
  resolved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
  resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

  flagged_by_user: Mapped[User] = relationship("User", foreign_keys=[user_id])
  resolved_by_user: Mapped[User | None] = relationship("User", foreign_keys=[resolved_by_user_id])
