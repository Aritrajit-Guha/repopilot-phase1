
import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# backend/ is the parent directory of database/
BACKEND_DIR = Path(__file__).resolve().parent.parent

# Allow the database location to be overridden through an environment variable.
DATA_DIR = Path(
    os.getenv("REPOPILOT_DATA_DIR", BACKEND_DIR / "data")
)

DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "repopilot.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Create the SQLAlchemy engine.
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30,
    },
    pool_pre_ping=True,
)


# Configure every SQLite connection.
@event.listens_for(engine, "connect")
def configure_sqlite(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()

    # Enforce foreign key constraints.
    cursor.execute("PRAGMA foreign_keys=ON")

    # Wait up to 30 seconds if another connection is writing.
    cursor.execute("PRAGMA busy_timeout=30000")

    cursor.close()


# Factory for creating database sessions.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def get_db():
    """Provide a database session and close it after use."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def init_db():
    from .model import Base

    Base.metadata.create_all(bind=engine)