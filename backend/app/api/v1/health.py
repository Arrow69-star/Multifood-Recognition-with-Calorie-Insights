"""
FoodVision API v1 - Health Engine Endpoints
Provides BMI, BMR, TDEE, Ideal Weight, and Target Macros endpoints.
Used by Web Dashboard & Mobile Apps.
"""

from typing import Optional
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.health_service import health_engine

router = APIRouter(prefix="/health", tags=["Health Engine"])

class HealthProfileRequest(BaseModel):
    weight_kg: float = Field(..., gt=0, description="Weight in kilograms")
    height_cm: float = Field(..., gt=0, description="Height in centimeters")
    age_years: int = Field(..., gt=0, description="Age in years")
    gender: str = Field("male", description="Gender (male or female)")
    activity_level: str = Field("moderate", description="Activity level (sedentary, light, moderate, active, very_active)")
    goal: str = Field("maintenance", description="Health goal (weight_loss, muscle_gain, maintenance)")

@router.post("/calculate")
async def calculate_health_profile(req: HealthProfileRequest):
    try:
        profile = health_engine.calculate_full_profile(
            weight_kg=req.weight_kg,
            height_cm=req.height_cm,
            age_years=req.age_years,
            gender=req.gender,
            activity_level=req.activity_level,
            goal=req.goal
        )
        return {"success": True, "health": profile}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
