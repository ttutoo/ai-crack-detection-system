class AppConfig:
    MODEL_PATH = "models/weights/crack_detection_model.h5"
    HOST = "0.0.0.0"
    PORT = 8000
    LOG_FILE = "logs/http.log"
    ALLOWED_ORIGINS = ["*"]