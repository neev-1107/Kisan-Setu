import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite by default; set DATABASE_URL to use PostgreSQL in production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./kisan.db")
# SQLite needs one extra setting to work with FastAPI
extra = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=extra)
SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
