Crack Detection Web Application
Overview
A web application for detecting cracks on road surfaces using a pre-trained CNN model. Built with FastAPI (backend) and HTML/CSS/JavaScript (frontend), it allows users to upload road images and receive predictions ("Cracked" or "Not Cracked") with confidence scores. The model achieves ~95% accuracy on the test set. Features include logging, CORS support, and error handling.
Features

Upload road images via web interface for instant crack detection.
FastAPI backend with /predict endpoint for image processing.
Simple frontend with image preview and result display.
Logs HTTP requests and predictions in logs/http.log.

Technologies

Backend: FastAPI, Uvicorn, Python 3.11
Machine Learning: TensorFlow, Keras, OpenCV, NumPy
Frontend: HTML, CSS, JavaScript, Jinja2

Installation
Prerequisites

Python 3.11+
pip package manager

Usage

Open http://localhost:8000 for the home page or http://localhost:8000/predict to upload an image.
Upload a road image (JPEG/PNG) and view the prediction ("Cracked" or "Not Cracked") with confidence score.
Check logs/http.log for details (e.g., Prediction result: Cracked with confidence 0.85).

Project Structure
road-crack-detection-using-cnn/
├── config/
│   ├── app_cfg.py          # FastAPI configuration
│   ├── logging_cfg.py      # Logging configuration
├── logs/
│   ├── http.log            # HTTP and prediction logs
├── models/
│   ├── predictor.py        # Model loading and prediction
│   ├── weights/
│   │   ├── crack_detection_model.h5  # Pre-trained model
├── routes/
│   ├── base.py             # Home page endpoint
│   ├── predict_route.py    # Prediction endpoint
├── static/
│   ├── css/styles.css      # Frontend styling
│   ├── js/scripts.js       # Image preview script
├── templates/
│   ├── home.html           # Home page
│   ├── predict.html        # Prediction page
├── app.py                  # FastAPI setup
├── server.py               # Uvicorn server
├── requirements.txt        # Dependencies
├── README.md               # This file

Troubleshooting

Shape Mismatch Error: Ensure predictor.py resizes images to (240, 240).
Prediction Issues: Verify crack_detection_model.h5 is in models/weights/.
Logs: Check logs/http.log for debugging (e.g., input shape, errors).
