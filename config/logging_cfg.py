import logging
import logging.handlers
import sys
from pathlib import Path
import structlog
from config import config

def setup_logging():
    """Setup comprehensive logging system with structlog and configuration support."""

    # Get logging configuration from YAML
    log_config = config.get("logging", {})
    log_level = getattr(logging, log_config.get("level", "INFO").upper())
    log_format = log_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    log_file = log_config.get("file", "logs/app.log")
    max_file_size = log_config.get("max_file_size", 10485760)  # 10MB
    backup_count = log_config.get("backup_count", 5)

    # Create logs directory if it doesn't exist
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure structlog processors
    processors = [
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ]

    # Configure structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Create formatters
    formatter = logging.Formatter(log_format)

    # Setup file handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_file_size,
        backupCount=backup_count
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)

    # Setup console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    # Configure specific loggers based on YAML config
    loggers_config = log_config.get("loggers", {})
    logger_settings = {
        "app": loggers_config.get("app", True),
        "model": loggers_config.get("model", True),
        "prediction": loggers_config.get("prediction", True),
        "upload": loggers_config.get("upload", True),
        "middleware": loggers_config.get("middleware", True),
    }

    # Create and configure specific loggers
    loggers = {}
    for logger_name, enabled in logger_settings.items():
        if enabled:
            logger = structlog.get_logger(logger_name)
            loggers[logger_name] = logger

    # Create main application logger
    logger = structlog.get_logger("app")

    # Log startup information
    logger.info("Logging system initialized",
                log_level=log_level,
                log_file=log_file,
                max_file_size=max_file_size,
                backup_count=backup_count)

    return logger

# Global logger instance
logger = setup_logging()