from fastapi import APIRouter, Request, File, UploadFile
from fastapi.templating import Jinja2Templates
from models.predictor import CrackDetector
from PIL import Image
import io
import logging
from config.logging_cfg import setup_logging

# Sử dụng logger từ logging_cfg.py
logger = setup_logging()

router = APIRouter()
templates = Jinja2Templates(directory="templates")
detector = CrackDetector()

@router.get("/predict")
async def predict_page(request: Request):
    return templates.TemplateResponse("predict.html", {"request": request})

@router.post("/predict")
async def predict(request: Request, file: UploadFile = File(...)):
    try:
        logger.info(f"Processing uploaded file: {file.filename}, size: {file.size} bytes")

        # Validate file type
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
            error_msg = f"Invalid file type: {file.filename}. Please upload an image file (PNG, JPG, JPEG, BMP, TIFF)"
            logger.error(error_msg)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Validate file size (max 10MB)
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        if file.size > MAX_FILE_SIZE:
            error_msg = f"File too large: {file.size} bytes. Max allowed: {MAX_FILE_SIZE} bytes"
            logger.error(error_msg)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Read file data
        try:
            image_data = await file.read()  # Loại bỏ async with
            logger.info(f"Read {len(image_data)} bytes from file")
        except Exception as e:
            error_msg = f"Error reading file: {str(e)}"
            logger.error(error_msg)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Open image with PIL
        try:
            image = Image.open(io.BytesIO(image_data))
            logger.info(f"Opened image: mode={image.mode}, size={image.size}")
        except Exception as e:
            error_msg = f"Error opening image file: {str(e)}. Please make sure you uploaded a valid image file."
            logger.error(error_msg)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

        # Predict with model
        try:
            prediction_data = detector.predict(image)
            result = prediction_data["result"]
            confidence = prediction_data["confidence"]
            logger.info(f"Prediction result: {result} with confidence {confidence}")
            return templates.TemplateResponse("predict.html", {
                "request": request,
                "result": result,
                "confidence": confidence
            })
        except Exception as e:
            error_msg = f"Error during prediction: {str(e)}"
            logger.error(error_msg)
            return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})

    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return templates.TemplateResponse("predict.html", {"request": request, "error": error_msg})