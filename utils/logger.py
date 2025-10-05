import logging
from config.logging_cfg import setup_logging

logger = setup_logging()

def log_info(message):
    logger.info(message)

def log_error(message):
    logger.error(message)           