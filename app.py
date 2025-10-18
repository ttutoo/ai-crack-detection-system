from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from routes.base import router as base_router
from routes.predict_route import router as predict_router
# from middleware.http import log_requests
# from middleware.cache import CacheMiddleware
from config import config
import time

app = FastAPI(
    title=config.get("app.name", "Road Crack Detection System"),
    version=config.get("app.version", "1.0.0"),
    debug=config.get("app.debug", True)
)

# Add CORS middleware
cors_config = config.get("app.cors", {})
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_config.get("allow_origins", ["*"]),
    allow_credentials=cors_config.get("allow_credentials", True),
    allow_methods=cors_config.get("allow_methods", ["*"]),
    allow_headers=cors_config.get("allow_headers", ["*"]),
)

# Temporarily disable middleware for testing
# app.middleware("http")(log_requests)

# Temporarily disable caching middleware for testing
# cache_config = config.get("cache", {})
# if cache_config.get("enabled", True):
#     cache_ttl = cache_config.get("memory", {}).get("ttl", 300)
#     app.add_middleware(CacheMiddleware, cache_ttl=cache_ttl)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Configure templates
templates = Jinja2Templates(directory="templates")

# Include routes
app.include_router(base_router)
app.include_router(predict_router)

@app.middleware("http")
async def add_process_time_header(request, call_next):
    """Add processing time header to responses."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response