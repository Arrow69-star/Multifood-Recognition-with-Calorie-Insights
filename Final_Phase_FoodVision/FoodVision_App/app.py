from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import uuid
import os
import shutil

from model_inference import detector
from calorie_database import get_calorie_info
from portion_estimator import estimate_portion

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
        
        # 3. Enrich with calorie and portion data
        enriched_detections = []
        total_calories = 0
        
        for det in prediction_result["detections"]:
            class_name = det["class_name"]
            
            # Get base calorie info
            cal_info = get_calorie_info(class_name)
            
            # Estimate portion
            portion_info = estimate_portion(
                det["bbox"], 
                prediction_result["image_width"], 
                prediction_result["image_height"]
            )
            
            # Calculate estimated calories for this specific item
            estimated_calories = round(cal_info["calories_per_serving"] * portion_info["multiplier"])
            total_calories += estimated_calories
            
            # Build enriched detection object
            enriched_det = {
                **det,
                "calories_per_serving": cal_info["calories_per_serving"],
                "serving_size": cal_info.get("serving_size", "1 serving"),
                "icon": cal_info.get("icon", "🍽️"),
                "protein_g": cal_info.get("protein_g", 0),
                "carbs_g": cal_info.get("carbs_g", 0),
                "fat_g": cal_info.get("fat_g", 0),
                "estimated_portion": portion_info["size"],
                "portion_multiplier": portion_info["multiplier"],
                "estimated_calories": estimated_calories
            }
            enriched_detections.append(enriched_det)
            
        # Build summary
        item_counts = {}
        for det in enriched_detections:
            name = det["class_name"]
            item_counts[name] = item_counts.get(name, 0) + 1
            
        items_breakdown = ", ".join([f"{count}x {name}" for name, count in item_counts.items()])
            
        return {
            "success": True,
            "image_url": f"/uploads/{unique_filename}",
            "image_width": prediction_result["image_width"],
            "image_height": prediction_result["image_height"],
            "detections": enriched_detections,
            "summary": {
                "total_items": len(enriched_detections),
                "total_calories": total_calories,
                "items_breakdown": items_breakdown
            }
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"success": False, "message": str(e)})

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
