
# 🧱 Crack Detection Web Application

## 🩺 Overview  
A lightweight **web application for detecting road surface cracks** using a **pre-trained CNN model**.  
Built with **FastAPI** (backend) and **HTML/CSS/JavaScript** (frontend), the app allows users to upload road images and instantly receive predictions:  
> ✅ **"Not Cracked"** or ❌ **"Cracked"**, along with a confidence score.

The model achieves approximately **92.77% accuracy** on the test dataset.  
Additional features include **logging**, **CORS support**, and **error handling** for a smooth user experience.


## 🚀 Features

- 🖼️ Upload road surface images for instant crack detection  
- ⚙️ FastAPI backend with `/predict` endpoint for model inference  
- 💻 Clean and simple frontend with image preview & prediction display  
- 📜 Request and prediction logging in `logs/http.log`  


## 🧩 Technologies

| Layer | Tools / Libraries |
|:------|:------------------|
| **Backend** | FastAPI, Uvicorn, Python 3.11 |
| **Machine Learning** | TensorFlow, Keras, OpenCV, NumPy |
| **Frontend** | HTML, CSS, JavaScript, Jinja2 |


## 🛠️ Installation

### **Prerequisites**
- Python **3.11+**  
- `pip` package manager  


## 💡 Usage

1. Open the app in your browser:

   * **Home:** [http://localhost:8000](http://localhost:8000)
   * **Prediction:** [http://localhost:8000/predict](http://localhost:8000/predict)

2. Upload a road image (`.jpg` or `.png`)

3. View the prediction result:

   ```
   Prediction: Cracked  
   Confidence: 0.85
   ```

4. Check logs for more details:

   ```
   logs/http.log
   ```

## 📁 Project Structure

```
📦 ai-crack-detection-system/
├── 📁 config/
│   ├── __init__.py
│   ├── app_cfg.py
│   └── logging_cfg.py
├── 📁 logs/
│   └── http.log
├── 📁 middleware/
│   ├── __init__.py
│   ├── cors.py
│   └── http.py
├── 📁 models/
│   ├── weights/
│   │   └── cnn_crack_detection_model.h5
│   └── predictor.py
├── 📁 routes/
│   ├── base.py
│   └── predict_route.py
├── 📁 schemas/
│   ├── __init__.py
│   └── predict.py
├── 📁 static/
│   └── styles.css
├── 📁 templates/
│   ├── home.html
│   ├── navbar.html
│   └── predict.html
├── 📁 utils/
│   ├── __init__.py
│   └── logger.py
├── 📄 app.py
├── 📄 requirements.txt
└── 📄 server.py
```


## 🧠 Troubleshooting

| Issue                      | Solution                                                                |
| :------------------------- | :---------------------------------------------------------------------- |
| **Shape Mismatch Error**   | Ensure images are resized to `(240, 240)` in `predictor.py`             |
| **Prediction not working** | Verify `cnn_crack_detection_model.h5` exists in `models/weights/`       |
| **Debugging needed**       | Check `logs/http.log` for input shape, request data, and error messages |


## 💬 Author

**Tô Thi Thanh Tú**
📧 Contact: [GitHub Profile](https://github.com/ttutoo)
