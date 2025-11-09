# Starting Docker Desktop

## 🐳 Issue: Docker Desktop Not Running

The error you're seeing means Docker Desktop needs to be started.

## Solution 1: Start Docker Desktop Manually

1. **Open Docker Desktop** from the Start menu or desktop shortcut
2. **Wait for Docker to start** (you'll see a whale icon in the system tray)
3. **Verify it's running** - the Docker icon should be steady (not animated)
4. **Then run** `docker-compose up --build`

## Solution 2: Start Docker Desktop via Command Line

Run this in PowerShell (as Administrator if needed):

```powershell
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

Wait 30-60 seconds for Docker to fully start, then try again.

## Solution 3: Check Docker Status

After starting Docker Desktop, verify it's running:

```powershell
docker ps
```

If this works, Docker is ready!

## Alternative: Run Without Docker

If you prefer to run locally without Docker, you'll need:

1. **PostgreSQL** installed and running
2. **Redis** installed and running
3. **Python 3.11+**

Then follow the local setup instructions in README.md.

---

**Once Docker Desktop is running, come back and run:**
```powershell
docker-compose up --build
```

