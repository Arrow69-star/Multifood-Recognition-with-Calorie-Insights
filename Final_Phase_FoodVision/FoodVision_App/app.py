from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import sys
import uuid
import os
import shutil

# Add project root to sys.path for backend services import (once at module load)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from model_inference import detector
from calorie_database import get_calorie_info
from portion_estimator import estimate_portion
from backend.app.services.orchestrator_service import orchestrator

app = FastAPI(title="FoodVision API")

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Static files ---
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# --- Routes ---
@app.get("/")
async def read_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.get("/api/health")
async def health_check():
    model_loaded = detector.model is not None
    return {"status": "ok", "model_loaded": model_loaded}

@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        return JSONResponse(status_code=400, content={"success": False, "message": "File must be an image"})
        
    try:
        # 1. Save uploaded file
        file_ext = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Call model inference
        prediction_result = detector.predict(file_path)
        
        # 3. Run 7-layer Pipeline Orchestrator
        analysis = orchestrator.process_vision_output(prediction_result)
        
        # 4. Build enriched detections list for backward compatibility with frontend
        #    Use index-based pairing to avoid duplicate bbox bug when multiple
        #    items of the same class exist (e.g. 2 bread slices get distinct bboxes)
        raw_dets = prediction_result["detections"]
        enriched_detections = []
        for idx, inst in enumerate(analysis["per_instance"]):
            # Index-based: orchestrator preserves detection order from YOLO
            orig_bbox = raw_dets[idx]["bbox"] if idx < len(raw_dets) else {}
            
            enriched_det = {
                "instance_id": inst["instance_id"],
                "class_name": inst["class_name"],
                "class_id": 0,
                "confidence": inst["confidence"],
                "bbox": orig_bbox,
                "food_name": inst["food_name"],
                "icon": inst["icon"],
                "calories_per_serving": inst["calories"],
                "serving_size": f"1 {inst['portion_size'].lower()} portion",
                "protein_g": inst["protein_g"],
                "carbs_g": inst["carbs_g"],
                "fat_g": inst["fat_g"],
                "fiber_g": inst["fiber_g"],
                "sugar_g": inst["sugar_g"],
                "sodium_mg": inst["sodium_mg"],
                "estimated_portion": inst["portion_size"],
                "estimated_weight_g": inst["estimated_weight_g"],
                "estimated_calories": inst["calories"]
            }
            enriched_detections.append(enriched_det)
            
        items_breakdown = ", ".join([f"{count}x {name}" for name, count in analysis["counts"]["item_counts"].items()])
            
        return {
            "success": True,
            "image_url": f"/uploads/{unique_filename}",
            "image_width": prediction_result["image_width"],
            "image_height": prediction_result["image_height"],
            "detections": enriched_detections,
            "instances": analysis["per_instance"],
            "groups": analysis["groups"],
            "confidence": analysis["confidence"],
            "summary": {
                "total_items": analysis["meal_totals"]["total_items"],
                "total_calories": analysis["meal_totals"]["total_calories"],
                "total_protein_g": analysis["meal_totals"]["total_protein_g"],
                "total_carbs_g": analysis["meal_totals"]["total_carbs_g"],
                "total_fat_g": analysis["meal_totals"]["total_fat_g"],
                "total_fiber_g": analysis["meal_totals"]["total_fiber_g"],
                "items_breakdown": items_breakdown
            }
        }

        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"success": False, "message": str(e)})

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
