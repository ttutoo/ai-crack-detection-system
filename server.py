import uvicorn
from config import config

if __name__ == "__main__":
    # Get configuration values
    host = config.get("app.host", "0.0.0.0")
    port = config.get("app.port", 8000)
    debug = config.get("app.debug", True)

    print(f"Starting server on {host}:{port}")
    print(f"Debug mode: {debug}")

    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )