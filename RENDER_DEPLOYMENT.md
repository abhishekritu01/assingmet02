# Render Deployment Guide

## 🚀 Deploying to Render

Your application is deployed at: https://assingmet02.onrender.com

## ✅ Current Status

- ✅ Health check working: `GET /`
- ✅ Swagger docs working: `/docs`
- ⚠️ Webhook endpoints need configuration

## 🔧 Required Setup on Render

### 1. Environment Variables

In your Render dashboard, go to your service → Environment and add:

```
DATABASE_URL=<your-postgres-database-url>
```

**Note:** Render automatically provides `DATABASE_URL` if you've linked a PostgreSQL database. Make sure you have a PostgreSQL database service created.

### 2. Redis Setup (Optional but Recommended)

For background processing with Celery, add a Redis service:

1. Create a new **Redis** service in Render
2. Copy the Redis URL
3. Add to your web service environment variables:

```
CELERY_BROKER_URL=redis://<redis-url>:6379/0
CELERY_RESULT_BACKEND=redis://<redis-url>:6379/0
```

**Note:** If Redis is not configured, the app will fall back to synchronous processing (still works, but blocks for 30 seconds).

### 3. Database Initialization

The database tables are automatically created on startup via `init_db()` in `app/main.py`.

If tables are missing, check the logs:
```bash
# In Render dashboard → Logs
```

## 🧪 Testing After Deployment

### Test Health Check
```bash
curl https://assingmet02.onrender.com/
```

### Test Webhook Endpoint
```bash
curl -X POST https://assingmet02.onrender.com/v1/webhooks/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_test_001",
    "source_account": "acc_user_001",
    "destination_account": "acc_merchant_001",
    "amount": 1500,
    "currency": "INR"
  }'
```

### Test Transaction Query
```bash
curl https://assingmet02.onrender.com/v1/transactions/txn_test_001
```

## 🔍 Troubleshooting

### Issue: Webhook endpoint returns 500 error

**Check:**
1. Database is connected (check `DATABASE_URL` environment variable)
2. Database tables are created (check logs for "Database initialized successfully")
3. Check Render logs for specific error messages

**Solution:**
- Ensure PostgreSQL database is linked to your web service
- Check that `DATABASE_URL` is set correctly
- Restart the service after adding environment variables

### Issue: Background processing not working

**Check:**
1. Redis is configured (if using Celery)
2. Check logs for "Celery not available" warnings

**Solution:**
- If Redis is not available, the app will use synchronous processing (works but slower)
- To enable Celery, add Redis service and set `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND`

### Issue: Database connection errors

**Check:**
- `DATABASE_URL` format: `postgresql://user:password@host:port/dbname`
- Database is accessible from Render's network

**Solution:**
- Ensure PostgreSQL database is in the same region
- Check database credentials are correct
- Verify database allows connections from Render

## 📋 Render Service Configuration

### Web Service Settings

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Environment:** Python 3
- **Python Version:** 3.11

### Required Services

1. **Web Service** (FastAPI app)
2. **PostgreSQL Database** (required)
3. **Redis** (optional, for Celery)

## 🔐 Security Notes

- Never commit `.env` files
- Use Render's environment variables for secrets
- Database credentials are automatically provided via `DATABASE_URL`

## 📊 Monitoring

Check your application logs in Render dashboard:
- **Logs tab** - Real-time application logs
- **Metrics tab** - Performance metrics
- **Events tab** - Deployment history

## 🚀 Quick Fix Checklist

- [ ] PostgreSQL database created and linked
- [ ] `DATABASE_URL` environment variable set (auto-set if database is linked)
- [ ] Service restarted after environment changes
- [ ] Check logs for any startup errors
- [ ] Test health endpoint: `GET /`
- [ ] Test webhook endpoint: `POST /v1/webhooks/transactions`

