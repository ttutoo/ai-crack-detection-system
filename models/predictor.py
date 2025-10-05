import tensorflow as tf
import numpy as np
from PIL import Image
import io
import os
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class CrackDetector:
    def __init__(self, model_path="models/weights/crack_detection_model.h5"):
        logger.info(f"Loading model from {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}")
        self.model = tf.keras.models.load_model(model_path)
        logger.info("Model loaded successfully")

    def preprocess_image(self, image):
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image = image.resize((240, 240))
        image_array = np.array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)
        return image_array

    def predict(self, image):
        processed_image = self.preprocess_image(image)
        prediction = self.model.predict(processed_image)[0][0]
        return "Cracked" if prediction > 0.5 else "Not Cracked"