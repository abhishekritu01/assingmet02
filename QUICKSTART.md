# Quick Start Guide

## 🚀 Starting the System

### Step 1: Start All Services

Open PowerShell or Command Prompt in the project directory and run:

```powershell
docker-compose up --build
```

This will:
- Build the Docker images
- Start PostgreSQL database
- Start Redis message broker
- Start FastAPI application (port 8000)
- Start Celery worker for background processing

### Step 2: Wait for Services to Start

Wait until you see messages like:
```
webhook_api    | INFO:     Application startup complete.
webhook_worker | celery@... ready.
```

### Step 3: Verify Services are Running

Open a **new terminal** and check health:

```powershell
curl http://localhost:8000/
```

Or visit in browser: http://localhost:8000/

You should see:
```json
{"status":"HEALTHY","current_time":"2025-..."}
```

### Step 4: Test Webhook Endpoint

Send a test webhook:

```powershell
curl -X POST http://localhost:8000/v1/webhooks/transactions `
  -H "Content-Type: application/json" `
  -d '{\"transaction_id\": \"txn_test_001\", \"source_account\": \"acc_user_001\", \"destination_account\": \"acc_merchant_001\", \"amount\": 1500, \"currency\": \"INR\"}'
```

### Step 5: Check Transaction Status

```powershell
curl http://localhost:8000/v1/transactions/txn_test_001
```

Wait 30 seconds and check again - status should change from `PROCESSING` to `PROCESSED`.

---

## 📋 Useful Commands

### View Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f worker
docker-compose logs -f db
```

### Stop Services
```powershell
docker-compose down
```

### Stop and Remove Volumes (clean database)
```powershell
docker-compose down -v
```

### Check Running Containers
```powershell
docker-compose ps
```

### Restart a Specific Service
```powershell
docker-compose restart api
docker-compose restart worker
```

---

## 🌐 Access Points

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

---

## ⚠️ Troubleshooting

### Port Already in Use
If port 8000, 5432, or 6379 is already in use, stop the conflicting service or modify ports in `docker-compose.yml`.

### Services Not Starting
Check logs:
```powershell
docker-compose logs
```

### Database Connection Issues
Ensure PostgreSQL container is healthy:
```powershell
docker-compose ps db
```

### Worker Not Processing
Check worker logs:
```powershell
docker-compose logs worker
```

