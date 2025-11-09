"""
SQLAlchemy models for the webhook processing system.
"""
from sqlalchemy import Column, String, Float, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.database import Base


class TransactionStatus(str, enum.Enum):
    """Transaction status enumeration."""
    PROCESSING = "PROCESSING"
    PROCESSED = "PROCESSED"


class Transaction(Base):
    """
    Transaction model representing a webhook transaction.
    
    Attributes:
        transaction_id: Unique identifier for the transaction (primary key)
        source_account: Source account identifier
        destination_account: Destination account identifier
        amount: Transaction amount
        currency: Currency code (e.g., INR, USD)
        status: Current processing status (PROCESSING or PROCESSED)
        created_at: Timestamp when transaction was created
        processed_at: Timestamp when transaction was processed (null if still processing)
    """
    __tablename__ = "transactions"

    transaction_id = Column(String(255), primary_key=True, index=True)
    source_account = Column(String(255), nullable=False)
    destination_account = Column(String(255), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False)
    status = Column(
        SQLEnum(TransactionStatus),
        default=TransactionStatus.PROCESSING,
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return (
            f"<Transaction(transaction_id='{self.transaction_id}', "
            f"status='{self.status}', amount={self.amount} {self.currency})>"
        )

