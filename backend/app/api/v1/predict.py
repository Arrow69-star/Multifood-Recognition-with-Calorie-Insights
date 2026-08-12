"""
FoodVision API v1 - Prediction Endpoint
Provides full image recognition, instance counting, portion estimation,
deterministic nutrition calculation, multi-level confidence, and health analysis.
Designed for both Web Dashboard and Mobile App (Flutter/React Native) consumption.
"""

import os
import uuid
import shutil
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse

from backend.app.services.orchestrator_service import orchestrator

router = APIRouter(prefix="/predict", tags=["Prediction"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("")
async def predict_image(
    file: UploadFile = File(...),
    weight_kg: Optional[float] = Form(None),
    height_cm: Optional[float] = Form(None),
    age: Optional[int] = Form(None),
    gender: Optional[str] = Form("male"),
    goal: Optional[str] = Form("maintenance")
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")
        
    try:
        # Save file
        file_ext = os.path.splitext(file.filename)[1] or ".jpg"
        filename = f"{uuid.uuid4()}{file_ext}"
        file_path = UPLOAD_DIR / filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Lazy import detector to avoid circular startup dependency
        from Final_Phase_FoodVision.FoodVision_App.model_inference import detector
        prediction_result = detector.predict(str(file_path))
        
        # Build user profile if provided
        user_profile = None
        if weight_kg and height_cm and age:
            user_profile = {
                "weight_kg": weight_kg,
                "height_cm": height_cm,
                "age": age,
                "gender": gender,
                "goal": goal
            }
            
        analysis = orchestrator.process_vision_output(prediction_result, user_profile)
        
        return {
            "success": True,
            "image_url": f"/uploads/{filename}",
            "image_width": prediction_result["image_width"],
            "image_height": prediction_result["image_height"],
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
