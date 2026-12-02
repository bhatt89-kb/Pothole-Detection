# 🛣️ Pothole Detection & Road Surface Analysis

An end-to-end computer vision and machine learning web application that detects road potholes from images, estimates damage severity, and visualizes processing stages and inference metrics through an interactive dashboard.

## ✨ Key Features
- **Multi-Stage Image Processing Pipeline:** Grayscale conversion, Gaussian blurring, Canny edge detection, thresholding, and contour-based region extraction using OpenCV (`src/preprocessing.py` & `src/detection.py`).
- **Feature Engineering & Classification:** Extracts geometric, texture, and edge-density features (`src/features.py`) classified via a serialized scikit-learn model (`models/pothole_classifier.joblib`).
- **Severity Estimation & Metrics:** Counts detected pothole regions, classifies overall road condition severity (*Minor*, *Moderate*, *Severe*), and tracks real-time inference latency.
- **FastAPI Inference Backend:** High-performance REST API (`api/server.py`) serving predictions, annotated detection overlays, and system evaluation metrics.
- **Interactive React Dashboard:** Built with React, Vite, and Tailwind CSS, featuring custom animated UI components, live image uploads, and real-time metric readouts.

## 🛠️ Tech Stack
- **Backend & ML:** Python, FastAPI, Uvicorn, OpenCV (`cv2`), NumPy, scikit-learn, Joblib
- **Frontend:** React, Vite, Tailwind CSS, shadcn/ui

## 📂 Project Structure
```text
Pothole-Detection/
├── api/
│   └── server.py                 # FastAPI detection & metrics endpoints
├── dataset/
│   ├── normal/                   # Intact road surface samples
│   └── pothole/                  # Pothole road surface samples
├── frontend/
│   ├── src/
│   │   ├── components/ui/        # Custom interactive UI components
│   │   └── App.jsx               # Main detector interface & results view
│   └── package.json
├── models/
│   └── pothole_classifier.joblib # Trained pothole classification model
├── src/
│   ├── preprocessing.py          # Image filtering, edge & mask generation
│   ├── features.py               # Feature extraction for classification
│   ├── detection.py              # Region localization & severity scoring
│   └── main.py                   # Standalone CLI / visualization runner
└── requirements.txt
```

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+ and npm

### 1. Backend Setup
```bash
# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn api.server:app --reload
```
The API will run at `http://127.0.0.1:8000` (interactive docs available at `http://127.0.0.1:8000/docs`).

### 2. Frontend Setup
Open a second terminal window:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser to upload road images and inspect pothole detections.

### 3. Standalone CLI Inspection (Optional)
To view the OpenCV preprocessing pipeline (`Grayscale`, `Gaussian Blur`, `Canny Edges`, `Threshold Mask`, and detected contours) locally without the web UI:
```bash
python -m src.main
```

## 📊 API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check and model load status |
| `POST` | `/predict` | Accepts an image file and returns pothole count, severity tier, confidence, and annotated image |

## 📜 License
This project is open-source and available under the [MIT License](LICENSE).