# AI-Powered crack detection system

A comprehensive road crack detection system using Convolutional Neural Networks (CNN) with FastAPI backend.

## Core Features

- **AI-Powered Detection**: High-accuracy crack detection on road surface images
- **Real-time Processing**: Fast image analysis and prediction
- **Web Interface**: User-friendly interface for image upload and result viewing
- **RESTful API**: Complete API for system integration

## Technical Features

- **Multi-stage Logging**: Structured logging system with JSON format
- **Smart Caching**: Multi-tier intelligent caching (Memory, Redis, Filesystem)
- **YAML Configuration**: Centralized configuration management
- **Docker Ready**: Containerization with multi-stage build
- **Production Ready**: Health checks, security headers, monitoring

## Performance & Scalability

- **Concurrent Processing**: Handle multiple requests simultaneously
- **Response Caching**: Cache prediction results for improved speed
- **Load Balancing Ready**: Prepared for horizontal scaling
- **Monitoring**: Performance tracking and health status

---

## Project Structure

```
road-crack-detection/
├── config/                 # Centralized configuration
│   ├── config.yaml           # Main configuration file (YAML)
│   ├── logging_cfg.py        # Advanced logging configuration
│   └── __init__.py
├── models/                # Models and weights
│   ├── predictor.py          # Main prediction class
│   └── weights/              # Model files directory
├── routes/                # API routes
│   ├── base.py               # Base routes
│   └── predict_route.py      # Prediction route
├── utils/                 # Utilities
│   ├── cache.py              # Caching system
│   ├── logger.py             # Logging utilities
│   └── __init__.py
├── middleware/            # FastAPI middleware
│   ├── cache.py              # Cache middleware
│   ├── cors.py               # CORS middleware
│   └── http.py               # HTTP logging middleware
├── static/                # Static files (CSS, JS)
├── templates/             # HTML templates
├── logs/                  # Application logs
├── uploads/               # Uploaded images
├── temp_uploads/          # Temporary files
├── .cache/                # Cache files
├── app.py                 # Main FastAPI application
├── server.py              # Development server
├── requirements.txt       # Python dependencies
├── Dockerfile             # Multi-stage Docker build
├── docker-compose.yml     # Docker orchestration
├── .dockerignore          # Docker build exclusions
├── nginx.conf             # Production reverse proxy
├── run.sh                 # Quick start script
├── test_app.py            # Testing script
└── README.md              # This documentation
```

---

## Quick Start

### Method 1: Automated Script (Recommended)

```bash
# Run the application with a single command
./run.sh

# Application will be available at: http://localhost:8000
```

### Method 2: Docker (Production Ready)

```bash
# Development
docker-compose up --build

# With Redis cache
docker-compose --profile redis up --build

# Production with Nginx
docker-compose --profile production up --build
```

### Method 3: Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Or use the script
python run.sh
```

---

## Usage Guide

### 1. Access Web Interface
```
http://localhost:8000/
```

### 2. Upload Images for Prediction
```
http://localhost:8000/predict
```

### 3. View API Documentation
```
http://localhost:8000/docs
```

### 4. Health Check
```
http://localhost:8000/health
```

### 5. Example API Request
```bash
# Upload image for prediction
curl -X POST "http://localhost:8000/predict" \
     -H "accept: multipart/form-data" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_image.jpg"
```

---

## Configuration

### Main Configuration File: `config/config.yaml`

```yaml
# Application configuration
app:
  name: "Road Crack Detection System"
  debug: true
  host: "0.0.0.0"
  port: 8000

# Model configuration
model:
  path: "models/crack_detection_model.h5"
  cache_predictions: true
  prediction_cache_ttl: 3600

# Upload configuration
upload:
  max_file_size: 10485760  # 10MB
  allowed_extensions: [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]

# Logging configuration
logging:
  level: "INFO"
  file: "logs/app.log"
  max_file_size: 10485760
  backup_count: 5

# Cache configuration
cache:
  enabled: true
  type: "memory"
  memory:
    max_size: 1000
    ttl: 3600
```

### Supported Cache Types:

| Type | Performance | Persistence | Use Case |
|------|-------------|-------------|----------|
| Memory | Fastest | Lost on restart | Development, testing |
| Redis | Very fast | Persistent | Production, scaling |
| Filesystem | Slower | Persistent | Backup, debugging |

---

## Docker Deployment

### Quick Start with Docker:

```bash
# Run development environment
docker-compose up --build

# With Redis cache
docker-compose --profile redis up --build

# Production with Nginx
docker-compose --profile production up --build
```

### Docker Features:

- Multi-stage build (2 stages: dependencies + runtime)
- Non-root user for security
- Volume mounts for persistent data
- Automated health checks
- Customizable environment variables
- Nginx reverse proxy for production

[View detailed Docker deployment guide](README-Docker.md)

---

## Performance & Monitoring

### Logging System
- Structured logging with JSON format
- Multiple log levels: DEBUG, INFO, WARNING, ERROR
- Automatic log rotation
- Performance timing for operations

### Caching System
- Smart prediction caching based on image hash
- Multi-layer caching: Memory → Redis → Filesystem
- Cache hit/miss tracking in logs
- Configurable TTL and cache size

### Monitoring Endpoints
- Health check: `/health`
- API docs: `/docs`
- Application metrics: Response time, cache statistics

---

## Development

### Setting Up Development Environment:

```bash
# Clone the project
git clone <repository-url>
cd road-crack-detection

# Install dependencies
pip install -r requirements.txt

# Run tests
python test_app.py

# Start development server
uvicorn app:app --reload
```

### Project Structure Guidelines:

- `config/`: All configuration in YAML files
- `utils/`: Helper functions and utilities
- `middleware/`: FastAPI middleware components
- `models/`: Machine learning models and logic
- `routes/`: API endpoint definitions

### Code Quality:
- Type hints for all functions
- Structured logging with context
- Comprehensive error handling
- Documentation for public APIs

---

## Troubleshooting

### Common Issues:

#### 1. Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process (if needed)
kill -9 <PID>

# Or run on different port
uvicorn app:app --port 8001
```

#### 2. Model File Not Found
```bash
# Check path in config
cat config/config.yaml | grep model

# Ensure model file exists
ls -la models/weights/
```

#### 3. Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

#### 4. Docker Build Errors
```bash
# Clean Docker cache
docker system prune -f

# Rebuild from scratch
docker-compose down
docker-compose up --build --force-recreate
```

### Debug Mode:
```bash
# Run with debug logging
export LOG_LEVEL=DEBUG
python app.py

# Or in Docker
docker run -e LOG_LEVEL=DEBUG road-crack-detection:latest
```

---

## Security

### Built-in Security Features:
- Non-root Docker user
- Minimal base images
- Security headers in Nginx
- Comprehensive input validation
- Rate limiting for API endpoints
- File upload restrictions

### Production Security Checklist:
- [ ] Change default secret keys
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Log monitoring and alerting
- [ ] Backup strategy

---

## API Reference

### Main Endpoints:

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | / | Home page | No |
| GET | /predict | Image upload form | No |
| POST | /predict | Predict cracks | No |
| GET | /docs | API documentation | No |
| GET | /health | Health check | No |

### Response Format:
```json
{
  "result": "crack_detected",
  "confidence": 0.95,
  "processing_time": "0.25s"
}
```

---

## Contributing

1. Fork the project
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Create Pull Request

### Development Workflow:
- Use feature branches
- Write tests for new features
- Update documentation
- Follow PEP 8 style guide

---

## License

Distributed under the MIT License. See `LICENSE` for more information.

---

## Acknowledgments

- **FastAPI** - Modern, fast web framework
- **TensorFlow** - Machine learning framework
- **OpenCV** - Computer vision library
- **Docker** - Containerization platform

---

This project is developed to solve the problem of automatic road crack detection with high accuracy, contributing to improved road infrastructure maintenance efficiency.
