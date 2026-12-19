# ==========================================
# ROADGUARD AI - DATABASE CONFIGURATION
# ==========================================

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# 1. Get the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]


# 2. Create database folder
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)


# 3. Define SQLite database location
DATABASE_URL = f"sqlite:///{(DATABASE_DIR / 'roadguard.db').as_posix()}"


# 4. Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# 5. Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# 6. Create base class for database models
Base = declarative_base()


# 7. Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()