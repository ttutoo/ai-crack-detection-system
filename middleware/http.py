from fastapi import Request
from utils.logger import log_info
import time

async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    log_info(f"{request.method} {request.url} - Status: {response.status_code} - Duration: {duration:.2f}s")
    return response