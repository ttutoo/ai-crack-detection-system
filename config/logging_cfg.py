import logging
from config.app_cfg import AppConfig

def setup_logging():
    logging.basicConfig(
        filename=AppConfig.LOG_FILE,
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger("CrackDetectionApp")