from fastapi import APIRouter, Request, File, UploadFile
from fastapi.templating import Jinja2Templates
from models.predictor import CrackDetector
from PIL import Image
import io
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

router = APIRouter()
templates = Jinja2Templates(directory="templates")
detector = CrackDetector()

@router.get("/predict")
async def predict_page(request: Request):
    return templates.TemplateResponse("predict.html", {"request": request})

@router.post("/predict")
async def predict(request: Request, file: UploadFile = File(...)):
    try:
        logger.info("Processing uploaded image")
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))
        result = detector.predict(image)
        logger.info(f"Prediction result: {result}")
        return templates.TemplateResponse("predict.html", {"request": request, "result": result})
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return templates.TemplateResponse("predict.html", {"request": request, "error": str(e)})
