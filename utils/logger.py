import functools
import time
from contextlib import contextmanager
from config.logging_cfg import logger
from config import config

class LoggerMixin:
    """Mixin class to add logging capabilities to other classes."""

    @property
    def logger(self):
        """Get logger specific to the class name."""
        class_name = self.__class__.__name__
        return logger.bind(component=class_name)

def get_logger(name: str = "app"):
    """Get a structured logger instance."""
    return logger.bind(component=name)

def log_function_call(func):
    """Decorator to log function calls with timing."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        func_logger = get_logger(func.__module__)
        func_logger.debug("Function call started",
                         function=func.__name__,
                         args_count=len(args),
                         kwargs_count=len(kwargs))

        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            func_logger.info("Function call completed",
                           function=func.__name__,
                           duration_seconds=duration)
            return result
        except Exception as e:
            duration = time.time() - start_time
            func_logger.error("Function call failed",
                            function=func.__name__,
                            duration_seconds=duration,
                            error=str(e))
            raise

    return wrapper

@contextmanager
def log_performance(operation_name: str):
    """Context manager to log operation performance."""
    start_time = time.time()
    try:
        yield
        duration = time.time() - start_time
        logger.info("Operation completed",
                   operation=operation_name,
                   duration_seconds=duration)
    except Exception as e:
        duration = time.time() - start_time
        logger.error("Operation failed",
                    operation=operation_name,
                    duration_seconds=duration,
                    error=str(e))
        raise

def log_info(message, **kwargs):
    """Log info message with context."""
    logger.info(message, **kwargs)

def log_error(message, **kwargs):
    """Log error message with context."""
    logger.error(message, **kwargs)

def log_warning(message, **kwargs):
    """Log warning message with context."""
    logger.warning(message, **kwargs)

def log_debug(message, **kwargs):
    """Log debug message with context."""
    logger.debug(message, **kwargs)

def log_model_prediction(image_path: str, prediction_result: str, confidence: float, duration: float):
    """Log model prediction details."""
    prediction_logger = get_logger("prediction")
    prediction_logger.info("Model prediction completed",
                          image_path=image_path,
                          prediction_result=prediction_result,
                          confidence_score=confidence,
                          duration_seconds=duration)

def log_file_upload(filename: str, file_size: int, file_type: str):
    """Log file upload details."""
    upload_logger = get_logger("upload")
    upload_logger.info("File uploaded",
                      filename=filename,
                      file_size=file_size,
                      file_type=file_type)

def log_cache_hit(cache_key: str, cache_type: str = "memory"):
    """Log cache hit event."""
    cache_logger = get_logger("cache")
    cache_logger.debug("Cache hit",
                      cache_key=cache_key,
                      cache_type=cache_type)

def log_cache_miss(cache_key: str, cache_type: str = "memory"):
    """Log cache miss event."""
    cache_logger = get_logger("cache")
    cache_logger.debug("Cache miss",
                      cache_key=cache_key,
                      cache_type=cache_type)

def log_cache_store(cache_key: str, cache_type: str = "memory", ttl: int = None):
    """Log cache store event."""
    cache_logger = get_logger("cache")
    cache_logger.debug("Cache store",
                      cache_key=cache_key,
                      cache_type=cache_type,
                      ttl=ttl)

# Convenience functions for common logging patterns
def log_request_start(method: str, url: str, request_id: str = None):
    """Log the start of an HTTP request."""
    request_logger = get_logger("middleware")
    request_logger.info("Request started",
                       method=method,
                       url=url,
                       request_id=request_id)

def log_request_end(method: str, url: str, status_code: int, duration: float, request_id: str = None):
    """Log the completion of an HTTP request."""
    request_logger = get_logger("middleware")
    request_logger.info("Request completed",
                       method=method,
                       url=url,
                       status_code=status_code,
                       duration_seconds=duration,
                       request_id=request_id)