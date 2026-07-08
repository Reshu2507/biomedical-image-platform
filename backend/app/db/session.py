from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Create engine with connections pool optimized for web traffic
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    """
    Database session generator.
    Yields active database session and ensures it closes after request lifecycle.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
