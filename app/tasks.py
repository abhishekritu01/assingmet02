"""
Celery tasks for background processing of transactions.
"""
from celery import Celery
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
import os
import logging
import time

from app.models import Transaction, TransactionStatus
from app.database import Base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Celery configuration
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0")

# Create Celery app
celery_app = Celery(
    "webhook_processor",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=60,  # 60 seconds max per task
    task_soft_time_limit=55,  # Soft limit at 55 seconds
)

# Database connection for Celery worker
# Render uses postgres:// but SQLAlchemy needs postgresql://
raw_database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/webhook_db"
)
# Convert postgres:// to postgresql:// for SQLAlchemy compatibility
DATABASE_URL = raw_database_url.replace("postgres://", "postgresql://", 1) if raw_database_url.startswith("postgres://") else raw_database_url

# Create a separate engine for Celery workers
celery_engine = create_engine(DATABASE_URL, pool_pre_ping=True)
CelerySessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=celery_engine)


@celery_app.task(name="process_transaction", bind=True, max_retries=3)
def process_transaction(self, transaction_id: str):
    """
    Background task to process a transaction after a 30-second delay.
    
    This task:
    1. Simulates processing delay (30 seconds)
    2. Updates transaction status from PROCESSING to PROCESSED
    3. Sets processed_at timestamp
    4. Handles idempotency (won't reprocess if already processed)
    
    Args:
        transaction_id: Unique identifier of the transaction to process
        
    Returns:
        dict: Processing result with status and transaction_id
    """
    db: Session = CelerySessionLocal()
    
    try:
        logger.info(f"Starting processing for transaction: {transaction_id}")
        
        # Fetch transaction
        transaction = db.query(Transaction).filter(
            Transaction.transaction_id == transaction_id
        ).first()
        
        if not transaction:
            logger.error(f"Transaction not found: {transaction_id}")
            return {
                "status": "error",
                "message": f"Transaction {transaction_id} not found",
                "transaction_id": transaction_id
            }
        
        # Idempotency check: if already processed, skip
        if transaction.status == TransactionStatus.PROCESSED:
            logger.info(
                f"Transaction {transaction_id} already processed. Skipping (idempotency)."
            )
            return {
                "status": "skipped",
                "message": "Transaction already processed",
                "transaction_id": transaction_id,
                "processed_at": transaction.processed_at.isoformat() if transaction.processed_at else None
            }
        
        # Simulate 30-second processing delay
        logger.info(f"Simulating 30-second processing delay for transaction: {transaction_id}")
        time.sleep(30)
        
        # Update transaction status
        transaction.status = TransactionStatus.PROCESSED
        transaction.processed_at = datetime.now(timezone.utc)
        
        db.commit()
        
        logger.info(
            f"Successfully processed transaction: {transaction_id} "
            f"at {transaction.processed_at}"
        )
        
        return {
            "status": "success",
            "message": "Transaction processed successfully",
            "transaction_id": transaction_id,
            "processed_at": transaction.processed_at.isoformat()
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing transaction {transaction_id}: {str(e)}")
        
        # Retry logic (max 3 retries)
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying transaction {transaction_id} (attempt {self.request.retries + 1})")
            raise self.retry(exc=e, countdown=10)
        
        return {
            "status": "error",
            "message": f"Failed to process transaction after {self.max_retries} retries: {str(e)}",
            "transaction_id": transaction_id
        }
        
    finally:
        db.close()

