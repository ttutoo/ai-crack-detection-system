from fastapi import APIRouter, Request, File, UploadFile
from fastapi.templating import Jinja2Templates
from models.predictor import CrackDetector
from PIL import Image
import io
import hashlib
import time
from utils.logger import get_logger, log_model_prediction, log_file_upload
from utils.cache import cache_manager
from config import config

logger = get_logger("prediction")

router = APIRouter()
templates = Jinja2Templates(directory="templates")
detector = CrackDetector()

def generate_image_hash(image_data: bytes) -> str:
    """Generate a hash for image data to use as cache key."""
    return hashlib.md5(image_data).hexdigest()

@router.get("/predict")
async def predict_page(request: Request):
    return templates.TemplateResponse("predict.html", {"request": request})

@router.post("/predict")
async def predict(request: Request, file: UploadFile = File(...)):
    try:
        start_time = time.time()

        # Log file upload
        log_file_upload(file.filename, file.size, file.content_type or "unknown")

        # Validate file type
        allowed_extensions = config.get("upload.allowed_extensions", [])
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            error_msg = f"Invalid file type: {file.filename}. Allowed types: {', '.join(allowed_extensions)}"
            logger.error("Invalid file type", filename=file.filename, allowed_types=allowed_extensions)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Validate file size
        max_file_size = config.get("upload.max_file_size", 10485760)
        if file.size > max_file_size:
            error_msg = f"File too large: {file.size} bytes. Max allowed: {max_file_size} bytes"
            logger.error("File too large", filename=file.filename, size=file.size, max_size=max_file_size)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Read file data
        try:
            image_data = await file.read()
            logger.info("File read successfully", filename=file.filename, size=len(image_data))
        except Exception as e:
            error_msg = f"Error reading file: {str(e)}"
            logger.error("Error reading file", filename=file.filename, error=str(e))
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Check cache first if prediction caching is enabled
        cache_config = config.get("model", {})
        cache_predictions = cache_config.get("cache_predictions", True)

        cache_key = None
        if cache_predictions:
            cache_key = generate_image_hash(image_data)
            cached_result = cache_manager.get(f"prediction:{cache_key}")

            if cached_result:
                duration = time.time() - start_time
                logger.info("Using cached prediction", cache_key=cache_key, duration_seconds=duration)
                log_model_prediction(file.filename, cached_result["result"], cached_result["confidence"], duration)
                return templates.TemplateResponse("predict.html", {
                    "request": request,
                    "result": cached_result["result"],
                    "confidence": cached_result["confidence"]
                })

        # Open image with PIL
        try:
            image = Image.open(io.BytesIO(image_data))
            logger.info("Image opened successfully", mode=image.mode, size=image.size)
        except Exception as e:
            error_msg = f"Error opening image file: {str(e)}. Please make sure you uploaded a valid image file."
            logger.error("Error opening image", filename=file.filename, error=str(e))
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Predict with model
        try:
            prediction_start = time.time()
            prediction_data = detector.predict(image)
            prediction_duration = time.time() - prediction_start

            result = prediction_data["result"]
            confidence = prediction_data["confidence"]

            logger.info("Prediction completed",
                       result=result,
                       confidence=confidence,
                       duration_seconds=prediction_duration)

            # Cache the prediction result if caching is enabled
            if cache_predictions and cache_key:
                cache_ttl = cache_config.get("prediction_cache_ttl", 3600)
                cache_manager.set(
                    f"prediction:{cache_key}",
                    {"result": result, "confidence": confidence},
                    cache_ttl
                )
                logger.debug("Prediction cached", cache_key=cache_key, ttl=cache_ttl)

            # Log prediction details
            total_duration = time.time() - start_time
            log_model_prediction(file.filename, result, confidence, total_duration)

            return templates.TemplateResponse("predict.html", {
                "request": request,
                "result": result,
                "confidence": confidence
            })

        except Exception as e:
            error_msg = f"Error during prediction: {str(e)}"
            logger.error("Prediction error", filename=file.filename, error=str(e))
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error("Unexpected error during prediction", filename=file.filename, error=str(e))
        return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})