from fastapi.middleware.cors import CORSMiddleware
from config.app_cfg import AppConfig

def add_cors_middleware(app):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=AppConfig.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )