import psycopg2
import logging
from ops_fulfillment.config import DB_CONFIG

import os
from typing import Generator
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

logger = logging.getLogger(__name__)


def get_connection():
    """Get PostgreSQL database connection (uses DB_CONFIG from backend.config)."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.OperationalError as e:
        logger.error(f"Database connection failed: {e}")
        logger.error("Ensure PostgreSQL is running and database exists")
        raise Exception(f"Database connection failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected database error: {e}")
        raise


load_dotenv()

# PostgreSQL connection URL - must be provided via environment
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL environment variable is required. "
        "Set it to your PostgreSQL connection string: "
        "postgresql+psycopg2://user:password@host:5432/dbname"
    )

# Enable SQL echo for debugging if needed
echo_sql = os.getenv("DATABASE_ECHO", "False").lower() == "true"

# Create engine for PostgreSQL (no SQLite fallback in production)
engine = create_engine(DATABASE_URL, echo=echo_sql, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """Get a new database session (caller must close)."""
    return SessionLocal()