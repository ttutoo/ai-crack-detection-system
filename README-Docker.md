# Docker Deployment Guide

Comprehensive deployment guide for **Road Crack Detection System** using Docker with multi-stage build.

> **View main README:** [README.md](README.md) for project overview

## Docker Setup Overview

### Optimized Docker Images:

| Component | Image | Size | Purpose |
|-----------|-------|------|---------|
| Builder | python:3.11-slim | ~200MB | Install dependencies |
| Runtime | python:3.11-slim | ~150MB | Run application |
| Redis | redis:7-alpine | ~20MB | Cache backend |
| Nginx | nginx:alpine | ~25MB | Reverse proxy |

### Multi-Stage Build Strategy:

```dockerfile
# Stage 1: Dependencies (Builder)
FROM python:3.11-slim AS builder
# - Install build tools and Python packages
# - Build native libraries (TensorFlow, h5py, etc.)

# Stage 2: Runtime (Production)
FROM python:3.11-slim AS runtime
# - Copy only necessary files
# - Non-root user for security
# - Optimized for production
```

---

## Quick Start

### 1. Development Environment

```bash
# Run application simply
docker-compose up --build

# Run in background (recommended)
docker-compose up -d --build

# View real-time logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### 2. With Redis Cache

```bash
# Use Redis as cache backend
docker-compose --profile redis up --build

# Test Redis connectivity
docker-compose exec redis redis-cli ping
# Output: PONG
```

### 3. Production with Nginx

```bash
# Full production stack
docker-compose --profile production up --build

# With SSL certificates
# 1. Place certificates in ssl/ directory
# 2. Configure nginx.conf
# 3. Run with production profile
```

---

## File Structure

```
├── Dockerfile              # Main multi-stage build
├── docker-compose.yml      # Orchestration for multiple services
├── .dockerignore          # Optimize Docker build context
├── nginx.conf             # Reverse proxy for production
├── ssl/                   # SSL certificates directory (create manually)
└── scripts/               # Helper scripts (create manually)
```

---

## Configuration

### Environment Variables

In docker-compose.yml, you can customize:

```yaml
environment:
  # Application
  - APP_NAME=Road Crack Detection System
  - APP_DEBUG=false
  - APP_HOST=0.0.0.0
  - APP_PORT=8000

  # Caching
  - CACHE_ENABLED=true
  - CACHE_TYPE=memory  # memory, redis, filesystem

  # Logging
  - LOG_LEVEL=INFO
  - LOG_FILE=/app/logs/app.log

  # Model
  - MODEL_PATH=/app/models/crack_detection_model.h5
  - MODEL_CACHE_PREDICTIONS=true
```

### Volume Mounts

Directories mounted for persistent data:

| Local Path | Container Path | Purpose | Access |
|------------|----------------|---------|---------|
| ./logs | /app/logs | Application logs | Read/Write |
| ./uploads | /app/uploads | Uploaded images | Read/Write |
| ./models | /app/models | Model files | Read Only |
| ./temp_uploads | /app/temp_uploads | Temporary files | Read/Write |
| ./.cache | /app/.cache | Cache files | Read/Write |

---

## Docker Commands

### Build & Run

```bash
# Build image
docker build -t road-crack-detection:latest .

# Run container with volume mounts
docker run -d \
  --name crack-detection-app \
  -p 8000:8000 \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/.cache:/app/.cache \
  road-crack-detection:latest
```

### Debug & Maintenance

```bash
# Enter container for debugging
docker exec -it crack-detection-app /bin/bash

# View container logs
docker logs -f crack-detection-app

# Check resource usage
docker stats crack-detection-app

# Health check
curl http://localhost:8000/health
```

### Cleanup

```bash
# Stop and remove container
docker stop crack-detection-app
docker rm crack-detection-app

# Remove old images
docker image prune -f

# Clean everything
docker system prune -a --volumes
```

---

## Service Architecture

### Development Stack:
```
┌─────────────────┐    ┌──────────────────┐
│   FastAPI App   │    │     Redis        │
│   (Port 8000)   │◄──►│   (Port 6379)    │
└─────────────────┘    └──────────────────┘
```

### Production Stack:
```
┌─────────────────┐    ┌──────────────────┐
│     Nginx       │    │   FastAPI App    │
│   (Port 80/443) │◄──►│   (Port 8000)    │
└─────────────────┘    └──────────────────┘
       │                        │
       ▼                        ▼
┌─────────────────┐    ┌──────────────────┐
│     SSL/HTTPS    │    │     Redis        │
└─────────────────┘    └──────────────────┘
```

---

## Security Features

### Container Security:
- Non-root user (appuser:appuser)
- Minimal base images with only necessary dependencies
- Read-only root filesystem (production)
- Resource limits to prevent DoS

### Network Security:
- Isolated networks between services
- Security headers in Nginx
- Rate limiting for API endpoints
- Comprehensive input validation

### Production Security Checklist:
```bash
# 1. SSL/TLS certificates
ls -la ssl/

# 2. Security headers
curl -I http://localhost/

# 3. Firewall rules
ufw status

# 4. Secret management
# Use environment variables or Docker secrets
```

---

## Monitoring & Health Checks

### Health Endpoints:
- Application Health: GET /health
- Docker Health Check: Automatic every 30s
- API Documentation: GET /docs

### Monitoring Commands:

```bash
# Container health
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# Application logs
docker-compose logs -f crack-detection-app

# System resources
docker stats

# Network connections
docker network ls
docker network inspect <network_name>
```

### Log Analysis:

```bash
# View logs with filtering
docker-compose logs -f | grep -E "(ERROR|WARN|INFO)"

# Export logs for analysis
docker-compose logs > app-logs-$(date +%Y%m%d).txt

# Monitor cache performance
docker-compose logs -f | grep -i cache
```

---

## Troubleshooting

### Build Issues:

#### 1. Build fails with h5py/TensorFlow
```bash
# Install system dependencies manually
docker run --rm -it python:3.11-slim bash
apt-get update && apt-get install -y build-essential libhdf5-dev
```

#### 2. Image size too large
```bash
# Check image layers
docker history road-crack-detection:latest

# Optimize with .dockerignore
cat .dockerignore
```

#### 3. Port conflicts
```bash
# Find used port
netstat -tulpn | grep :8000

# Use different port
docker run -p 8001:8000 road-crack-detection:latest
```

### Runtime Issues:

#### 1. Container exits immediately
```bash
# View exit code and logs
docker ps -a
docker logs <container_id>

# Debug with interactive mode
docker run --rm -it road-crack-detection:latest /bin/bash
```

#### 2. Volume permission issues
```bash
# On Linux/Mac
sudo chown -R $USER:$USER logs/ uploads/ models/

# In container
docker run --user $(id -u):$(id -g) ...
```

#### 3. Memory/CPU issues
```bash
# Check resource limits
docker run -m 2g --cpus 1.0 road-crack-detection:latest

# Monitor resource usage
docker stats
```

### Performance Issues:

#### 1. Slow startup
```bash
# Pre-warm application
curl -s http://localhost:8000/health

# Check model loading time in logs
docker logs crack-detection-app | grep -i "model\|loading"
```

#### 2. High memory usage
```bash
# Monitor memory
docker stats

# Optimize cache settings in config
vim config/config.yaml
```

---

## Advanced Configuration

### Docker Compose Profiles:

```yaml
# Development profile (default)
services:
  crack-detection-app:
    # Basic FastAPI app

# Redis profile
services:
  crack-detection-app:
    environment:
      - CACHE_TYPE=redis
  redis:
    # Redis service

# Production profile
services:
  crack-detection-app:
    # Production settings
  nginx:
    # Reverse proxy
  redis:
    # Redis backend
```

### Custom Nginx Configuration:

```nginx
# Custom nginx.conf
upstream crack_detection_app {
    server crack-detection-app:8000;
    keepalive 32;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;

    location / {
        proxy_pass http://crack_detection_app;
        # Additional headers...
    }
}
```

---

## Performance Optimization

### Build Optimization:

1. Layer Caching:
   ```dockerfile
   # Copy requirements first (least changed)
   COPY requirements.txt .
   RUN pip install -r requirements.txt

   # Copy source code later (changes frequently)
   COPY . .
   ```

2. Multi-stage Benefits:
   - Builder stage: Contains build tools and source
   - Runtime stage: Contains only runtime dependencies
   - Result: ~70% smaller image

### Runtime Optimization:

1. Resource Limits:
   ```bash
   docker run -m 2g --cpus 1.5 road-crack-detection:latest
   ```

2. Cache Strategy:
   - Memory cache: Fastest for single instance
   - Redis cache: Good for multiple instances
   - Filesystem cache: Persistent but slower

### Monitoring Performance:

```bash
# Application metrics
curl http://localhost:8000/health

# Cache statistics (if available)
docker logs crack-detection-app | grep -i cache

# System performance
htop  # or top
```

---

## CI/CD Integration

### GitHub Actions Example:

```yaml
name: Docker Build & Deploy
on:
  push:
    branches: [ main, develop ]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3

    - name: Build Docker image
      run: docker build -t road-crack-detection:${{ github.sha }} .

    - name: Run tests
      run: docker run road-crack-detection:${{ github.sha }} python test_app.py

    - name: Deploy to server
      run: |
        docker pull road-crack-detection:${{ github.sha }}
        docker-compose up -d --no-build
```

---

## Support & Maintenance

### Regular Maintenance:

1. Update Dependencies:
   ```bash
   # Update requirements.txt
   pip-compile requirements.in

   # Rebuild image
   docker-compose build --no-cache
   ```

2. Monitor Logs:
   ```bash
   # Setup log rotation
   docker run -v $(pwd)/logs:/app/logs road-crack-detection:latest
   ```

3. Backup Strategy:
   ```bash
   # Backup volumes
   docker run --rm -v $(pwd)/backup:/backup \
     -v crack-detection-logs:/logs \
     alpine tar czf /backup/logs-$(date +%Y%m%d).tar.gz /logs
   ```


With this Docker setup, your project is ready for production deployment with optimal performance and enterprise-grade security!
