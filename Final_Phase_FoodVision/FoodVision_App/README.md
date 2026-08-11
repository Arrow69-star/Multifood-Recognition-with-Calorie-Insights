# FoodVision App
Multi-Food Recognition with Calorie Insights
*(CS619 Final Project Phase 4)*

## Prerequisites
- Python 3.10 or higher
- Ultralytics YOLOv8
- FastAPI & Uvicorn

## Installation & Running
1. Open terminal in this folder
2. Double click `start.bat` on Windows OR run the following commands:
```bash
pip install -r requirements.txt
python app.py
```
3. Open your browser and go to: `http://localhost:8000`

## Features
- **YOLOv8 Inference**: Uses the fine-tuned `fine_tuned_best.pt` model
- **10 Food Classes**: roti, egg, drink, fruits, vegetables, salad, pizza_slice, pulao, bread_slice, rice
- **Calorie Estimation**: Calculates calories based on class and bounding-box area relative to image
- **Interactive UI**: Drag-and-drop dark theme glassmorphism interface

## App Structure
- `app.py`: Main FastAPI application, routing, API implementation
- `model_inference.py`: YOLO loading and wrapper logic
- `calorie_database.py`: Look up nutritional tables 
- `portion_estimator.py`: Heuristics for sizing portions based on bounding box
- `static/`: HTML/CSS/JS frontend
- `model/`: Folder containing model weights (`fine_tuned_best.pt`)
