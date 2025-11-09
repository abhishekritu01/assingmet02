"""
Database configuration and session management.
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import logging

# Database URL from environment variable
# Render uses postgres:// but SQLAlchemy needs postgresql://
raw_database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/webhook_db"
)
# Convert postgres:// to postgresql:// for SQLAlchemy compatibility
DATABASE_URL = raw_database_url.replace("postgres://", "postgresql://", 1) if raw_database_url.startswith("postgres://") else raw_database_url

# Create engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,
    max_overflow=20
)



# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session.
    Used in FastAPI route dependencies.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables.
    Call this on application startup.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger = logging.getLogger(__name__)
        logger.info(f"Database tables created successfully. Connection: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'configured'}")
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to initialize database: {str(e)}")
        logger.error(f"Database URL: {DATABASE_URL.split('@')[0]}@***" if '@' in DATABASE_URL else "Not configured")
        raise

