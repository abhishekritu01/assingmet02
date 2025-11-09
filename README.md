# Webhook Processing System

A production-grade backend service for handling transaction webhooks asynchronously. This system receives webhooks from external payment processors (like RazorPay), acknowledges them immediately, and processes transactions in the background with a 30-second delay simulation.

## 🏗️ Architecture Overview

The system is built using a microservices architecture with the following components:

- **FastAPI Application**: Handles HTTP requests, webhook reception, and transaction queries
- **Celery Workers**: Process transactions asynchronously in the background
- **PostgreSQL**: Persistent storage for transaction data
- **Redis**: Message broker for Celery task queue

### Key Design Decisions

1. **Asynchronous Processing**: Webhooks are acknowledged immediately (HTTP 202) and processed in the background to ensure sub-500ms response times
2. **Idempotency**: Duplicate webhooks with the same `transaction_id` are handled gracefully without reprocessing
3. **Database Session Management**: Separate database sessions for API and Celery workers to prevent connection conflicts
4. **Health Checks**: Built-in health check endpoints for monitoring and orchestration
5. **Docker Compose**: Complete containerized setup for easy deployment and development

## 📋 Prerequisites

- Docker and Docker Compose installed
- (Optional) Python 3.11+ for local development

## 🚀 Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository and navigate to the project directory**

2. **Start all services:**
   ```bash
   docker-compose up --build
   ```

   This will start:
   - PostgreSQL database on port 5432
   - Redis on port 6379
   - FastAPI application on port 8000
   - Celery worker for background processing

3. **Verify the services are running:**
   ```bash
   docker-compose ps
   ```

4. **Check API health:**
   ```bash
   curl http://localhost:8000/
   ```

### Local Development (Without Docker)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL and Redis:**
   - Ensure PostgreSQL is running and create a database
   - Ensure Redis is running

3. **Set environment variables:**
   ```bash
   export DATABASE_URL="postgresql://user:password@localhost:5432/webhook_db"
   export CELERY_BROKER_URL="redis://localhost:6379/0"
   export CELERY_RESULT_BACKEND="redis://localhost:6379/0"
   ```

4. **Initialize database:**
   ```bash
   python -c "from app.database import init_db; init_db()"
   ```

5. **Start FastAPI server:**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Start Celery worker (in a separate terminal):**
   ```bash
   celery -A app.tasks.celery_app worker --loglevel=info
   ```

## 📡 API Endpoints

### 1. Health Check

**GET /** 

Check if the service is healthy.

**Response:**
```json
{
  "status": "HEALTHY",
  "current_time": "2025-11-09T10:30:00Z"
}
```

**Example:**
```bash
curl http://localhost:8000/
```

### 2. Receive Webhook

**POST /v1/webhooks/transactions**

Receive and acknowledge a transaction webhook.

**Request Body:**
```json
{
  "transaction_id": "txn_abc123def456",
  "source_account": "acc_user_789",
  "destination_account": "acc_merchant_456",
  "amount": 1500,
  "currency": "INR"
}
```

**Response:** HTTP 202 Accepted
```json
{
  "status": "accepted"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/v1/webhooks/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_abc123def456",
    "source_account": "acc_user_789",
    "destination_account": "acc_merchant_456",
    "amount": 1500,
    "currency": "INR"
  }'
```

**Note:** This endpoint responds within 500ms and triggers background processing.

### 3. Query Transaction

**GET /v1/transactions/{transaction_id}**

Retrieve transaction details by transaction ID.

**Response:**
```json
{
  "transaction_id": "txn_abc123def456",
  "source_account": "acc_user_789",
  "destination_account": "acc_merchant_456",
  "amount": 1500.0,
  "currency": "INR",
  "status": "PROCESSED",
  "created_at": "2025-11-09T10:30:00Z",
  "processed_at": "2025-11-09T10:30:30Z"
}
```

**Example:**
```bash
curl http://localhost:8000/v1/transactions/txn_abc123def456
```

## 🔄 Background Processing

- Transactions are processed asynchronously with a **30-second delay** simulation
- Status transitions: `PROCESSING` → `PROCESSED`
- The `processed_at` timestamp is set when processing completes
- **Idempotency**: Sending the same webhook multiple times will not create duplicate records or reprocess transactions

## 🧪 Testing the System

### Test Webhook Reception

1. **Send a webhook:**
   ```bash
   curl -X POST http://localhost:8000/v1/webhooks/transactions \
     -H "Content-Type: application/json" \
     -d '{
       "transaction_id": "txn_test_001",
       "source_account": "acc_user_001",
       "destination_account": "acc_merchant_001",
       "amount": 100.50,
       "currency": "USD"
     }'
   ```

2. **Immediately check transaction status (should be PROCESSING):**
   ```bash
   curl http://localhost:8000/v1/transactions/txn_test_001
   ```

3. **Wait 30 seconds and check again (should be PROCESSED):**
   ```bash
   curl http://localhost:8000/v1/transactions/txn_test_001
   ```

### Test Idempotency

Send the same webhook multiple times:
```bash
# Send first time
curl -X POST http://localhost:8000/v1/webhooks/transactions \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "txn_duplicate", "source_account": "acc1", "destination_account": "acc2", "amount": 100, "currency": "USD"}'

# Send again (should be handled gracefully)
curl -X POST http://localhost:8000/v1/webhooks/transactions \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "txn_duplicate", "source_account": "acc1", "destination_account": "acc2", "amount": 100, "currency": "USD"}'
```

## 📊 Monitoring

### View Celery Worker Logs

```bash
docker-compose logs -f worker
```

### View API Logs

```bash
docker-compose logs -f api
```

### Check Database

```bash
docker-compose exec db psql -U postgres -d webhook_db -c "SELECT * FROM transactions;"
```

## 🗂️ Project Structure

```
.
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application and routes
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database configuration and session management
│   ├── schemas.py           # Pydantic schemas for validation
│   ├── tasks.py             # Celery task definitions
│   └── worker.py            # Celery worker entry point
├── Dockerfile               # Docker image configuration
├── docker-compose.yml       # Multi-container orchestration
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 🔧 Configuration

### Environment Variables

- `DATABASE_URL`: PostgreSQL connection string (default: `postgresql://postgres:postgres@db:5432/webhook_db`)
- `CELERY_BROKER_URL`: Redis broker URL (default: `redis://redis:6379/0`)
- `CELERY_RESULT_BACKEND`: Redis result backend URL (default: `redis://redis:6379/0`)

### Adjusting Processing Delay

To change the 30-second delay, modify the `time.sleep(30)` in `app/tasks.py`:

```python
# In app/tasks.py, process_transaction function
time.sleep(30)  # Change this value
```

## 🛠️ Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is running and accessible
- Check `DATABASE_URL` environment variable
- Verify network connectivity in Docker Compose

### Celery Worker Not Processing

- Check Redis is running: `docker-compose ps redis`
- View worker logs: `docker-compose logs worker`
- Ensure worker container is healthy

### Port Conflicts

If ports 8000, 5432, or 6379 are already in use, modify `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Change host port
```

## 📝 License

This project is provided as-is for demonstration purposes.

## 🤝 Contributing

This is a production-grade example implementation. Feel free to extend it with:
- Authentication and authorization
- Rate limiting
- Webhook signature verification
- Additional monitoring and metrics
- Retry mechanisms with exponential backoff
- Dead letter queue for failed transactions

