"""
FastAPI application main file.
Handles webhook endpoints, health checks, and transaction queries.
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import logging
import os

from app.database import get_db, init_db
from app.models import Transaction, TransactionStatus
from app.schemas import (
    WebhookRequest,
    WebhookResponse,
    TransactionResponse,
    HealthResponse
)
from app.tasks import process_transaction

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Webhook Processing System",
    description="Production-grade backend service for handling transaction webhooks",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """
    Initialize database on application startup.
    """
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")


@app.get("/", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        HealthResponse: Service status and current time
    """
    return HealthResponse(
        status="HEALTHY",
        current_time=datetime.now(timezone.utc)
    )


@app.post(
    "/v1/webhooks/transactions",
    response_model=WebhookResponse,
    status_code=status.HTTP_202_ACCEPTED,
    tags=["Webhooks"]
)
async def receive_webhook(
    webhook_data: WebhookRequest,
    db: Session = Depends(get_db)
):
    """
    Receive and acknowledge transaction webhooks.
    
    This endpoint:
    - Responds within 500ms (HTTP 202 Accepted)
    - Creates transaction record with PROCESSING status
    - Triggers background job for processing
    - Ensures idempotency (duplicate transaction_ids are handled gracefully)
    
    Args:
        webhook_data: Webhook request payload
        db: Database session dependency
        
    Returns:
        WebhookResponse: Acceptance confirmation
    """
    try:
        logger.info(f"Received webhook for transaction: {webhook_data.transaction_id}")
        
        # Check if transaction already exists (idempotency)
        existing_transaction = db.query(Transaction).filter(
            Transaction.transaction_id == webhook_data.transaction_id
        ).first()
        
        if existing_transaction:
            logger.info(
                f"Transaction {webhook_data.transaction_id} already exists. "
                f"Returning accepted (idempotency)."
            )
            # Still trigger processing task in case it failed before
            # The task itself will check if already processed
            if existing_transaction.status == TransactionStatus.PROCESSING:
                process_transaction.delay(webhook_data.transaction_id)
            
            return WebhookResponse(status="accepted")
        
        # Create new transaction record
        new_transaction = Transaction(
            transaction_id=webhook_data.transaction_id,
            source_account=webhook_data.source_account,
            destination_account=webhook_data.destination_account,
            amount=webhook_data.amount,
            currency=webhook_data.currency,
            status=TransactionStatus.PROCESSING
        )
        
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
        
        logger.info(
            f"Created transaction record: {webhook_data.transaction_id} "
            f"with status: {new_transaction.status}"
        )
        
        # Trigger background processing task
        process_transaction.delay(webhook_data.transaction_id)
        logger.info(f"Triggered background processing for: {webhook_data.transaction_id}")
        
        return WebhookResponse(status="accepted")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get(
    "/v1/transactions/{transaction_id}",
    response_model=TransactionResponse,
    tags=["Transactions"]
)
async def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Query transaction by transaction_id.
    
    Args:
        transaction_id: Unique transaction identifier
        db: Database session dependency
        
    Returns:
        TransactionResponse: Transaction details
        
    Raises:
        HTTPException: 404 if transaction not found
    """
    logger.info(f"Querying transaction: {transaction_id}")
    
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        logger.warning(f"Transaction not found: {transaction_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction {transaction_id} not found"
        )
    
    # Use model_validate for Pydantic v2 compatibility
    return TransactionResponse.model_validate(transaction)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

