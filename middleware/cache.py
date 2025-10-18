"""
Caching middleware for FastAPI application.
Provides response caching and performance logging.
"""
import time
import hashlib
import json
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from utils.logger import get_logger, log_request_start, log_request_end
from utils.cache import cache_manager

logger = get_logger("middleware")

class CacheMiddleware:
    """Middleware for caching HTTP responses."""

    def __init__(self, app: Callable, cache_ttl: int = 300):
        self.app = app
        self.cache_ttl = cache_ttl
        self.cacheable_methods = {"GET"}
        self.cacheable_content_types = {
            "application/json",
            "text/html",
            "text/plain"
        }

    def _generate_cache_key(self, request: Request) -> str:
        """Generate a unique cache key for the request."""
        # Include method, URL, and query parameters in cache key
        key_data = {
            "method": request.method,
            "url": str(request.url.path),
            "query": str(request.url.query)
        }

        # Create hash of the key data
        key_string = json.dumps(key_data, sort_keys=True)
        key_hash = hashlib.md5(key_string.encode()).hexdigest()

        return f"http_cache:{key_hash}"

    def _should_cache_response(self, response: Response) -> bool:
        """Determine if response should be cached."""
        # Only cache successful responses
        if response.status_code != 200:
            return False

        # Check content type
        content_type = response.headers.get("content-type", "")
        for cacheable_type in self.cacheable_content_types:
            if cacheable_type in content_type:
                return True

        return False

    async def __call__(self, request: Request):
        """Handle HTTP request with caching."""
        start_time = time.time()

        # Generate cache key
        cache_key = self._generate_cache_key(request)

        # Log request start
        log_request_start(request.method, str(request.url), cache_key)

        # Check cache for GET requests
        if request.method in self.cacheable_methods:
            cached_response = cache_manager.get(cache_key)
            if cached_response:
                # Return cached response
                duration = time.time() - start_time
                log_request_end(
                    request.method,
                    str(request.url),
                    200,
                    duration,
                    cache_key
                )
                return JSONResponse(
                    content=cached_response["content"],
                    status_code=200,
                    headers=cached_response["headers"],
                    media_type=cached_response.get("media_type")
                )

        # Process request normally
        response = await self.app(request)

        # Cache response if appropriate
        if (request.method in self.cacheable_methods and
            self._should_cache_response(response)):

            # Extract response data for caching
            response_body = b""
            async for chunk in response.body_iterator:
                response_body += chunk

            # Try to parse as JSON for structured caching
            try:
                cached_content = json.loads(response_body.decode())
            except (json.JSONDecodeError, UnicodeDecodeError):
                # Fallback to string representation
                cached_content = response_body.decode()

            # Cache the response
            cached_response = {
                "content": cached_content,
                "headers": dict(response.headers),
                "media_type": response.media_type
            }

            cache_manager.set(cache_key, cached_response, self.cache_ttl)

        # Calculate duration and log
        duration = time.time() - start_time
        log_request_end(
            request.method,
            str(request.url),
            response.status_code,
            duration,
            cache_key
        )

        return response
