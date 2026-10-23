from __future__ import annotations

from pathlib import Path

from sqlalchemy import func, inspect, text
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


from config import APP_ROOT, get_database_path

DB_PATH = get_database_path()
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"



class Base(DeclarativeBase):
    pass


engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


def init_db() -> None:
  import models  # noqa: F401
  DB_PATH.parent.mkdir(parents=True, exist_ok=True)
  Base.metadata.create_all(bind=engine)
  migrate_existing_schema()
  seed_batch_items()


def seed_batch_items() -> None:
    """Populate batch_items from the dataset JSON if the table is empty.

    This runs once on startup. After the first seed, the batch_items table
    becomes the sole source of truth for batch membership and the JSON file
    order no longer affects batch boundaries.
    """
    from sqlalchemy import select
    from models import BatchItem

    with SessionLocal() as db:
        existing_count = db.scalar(select(func.count()).select_from(BatchItem))
        if existing_count and existing_count > 0:
            return

        # Import here to avoid circular dependency at module load time
        from dataset import get_all_image_ids
        from config import get_batch_size_images

        image_ids = get_all_image_ids()
        batch_size = get_batch_size_images()

        for global_idx, image_id in enumerate(image_ids):
            batch_index = global_idx // batch_size
            position = global_idx % batch_size
            db.add(BatchItem(
                batch_index=batch_index,
                image_id=image_id,
                position=position,
            ))
        db.commit()


def migrate_existing_schema() -> None:
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return

    with engine.begin() as connection:
        user_columns = {column["name"] for column in inspector.get_columns("users")}
        if "instructions_seen" not in user_columns:
            connection.execute(
                text("ALTER TABLE users ADD COLUMN instructions_seen BOOLEAN NOT NULL DEFAULT 0")
            )

        if "annotations" in inspector.get_table_names():
            annotation_columns = {column["name"] for column in inspector.get_columns("annotations")}
            if "comment" not in annotation_columns:
                connection.execute(
                    text("ALTER TABLE annotations ADD COLUMN comment TEXT NOT NULL DEFAULT ''")
                )
