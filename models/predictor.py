import os
import logging
import numpy as np
from PIL import Image
import tensorflow as tf
from typing import Dict, Any

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrackDetector:
    """
    TensorFlow/Keras-based crack detection model predictor
    """

    def __init__(self, model_path="models/weights/cnn_crack_detection_model.h5"):
        """
        Khởi tạo CrackDetector với model TensorFlow .h5

        Args:
            model_path (str): Đường dẫn đến file model .h5
        """
        logger.info(f"Loading TensorFlow model from {model_path}")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}")

        # Load TensorFlow/Keras model
        self.model = tf.keras.models.load_model(model_path)
        logger.info("TensorFlow model loaded successfully")

        # Log model input and output shape
        logger.info(f"Model input shape: {self.model.input_shape}")
        logger.info(f"Model output shape: {self.model.output_shape}")

    def preprocess_image(self, image):
        """
        Preprocess image cho TensorFlow model - thử nghiệm các phương pháp khác nhau

        Args:
            image (PIL.Image): Ảnh đầu vào

        Returns:
            np.ndarray: Array đã preprocess
        """
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Resize về đúng kích thước mà model được train (240x240)
        image = image.resize((240, 240))
        image_array = np.array(image)

        # Thử nghiệm: không normalize để xem model hoạt động như thế nào
        # Nếu model được train với ảnh uint8, thì không cần /255.0
        logger.info(f"Original image shape: {image_array.shape}, dtype: {image_array.dtype}")
        logger.info(f"Pixel range: {image_array.min()} - {image_array.max()}")

        # Thêm batch dimension
        image_array = np.expand_dims(image_array, axis=0)

        logger.info(f"Preprocessed image shape: {image_array.shape}")
        return image_array

    def predict(self, image):
        """
        Dự đoán vết nứt trong ảnh

        Args:
            image (PIL.Image): Ảnh đầu vào

        Returns:
            dict: Kết quả dự đoán với confidence
        """
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image)

            # Dự đoán với TensorFlow model
            prediction = self.model.predict(processed_image, verbose=0)
            logger.info(f"Full prediction output: {prediction}, shape: {prediction.shape}")

            # Binary sigmoid: probability cho class 1 (Cracked)
            confidence = float(prediction[0][0])
            logger.info(f"Raw prediction probability (for Cracked): {confidence}")

            # Áp dụng threshold phù hợp
            threshold = 0.5
            result = "Cracked" if confidence > threshold else "Not Cracked"

            logger.info(f"Prediction result: {result} with confidence {confidence} (threshold: {threshold})")
            return {"result": result, "confidence": confidence}

        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise ValueError(f"Failed to predict image: {str(e)}")


# Backward compatibility - keep the old class name for imports
CrackDetectorClass = CrackDetector