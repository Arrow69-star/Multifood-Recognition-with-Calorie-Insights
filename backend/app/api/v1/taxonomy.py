"""
FoodVision API v1 - Taxonomy & Food Lookup Endpoints
Provides food taxonomy, categories, visual class mappings, and alias resolution.
Used by Web Dashboard & Mobile Apps.
"""

from typing import Optional
from fastapi import APIRouter, Query, HTTPException

from backend.app.services.taxonomy_service import taxonomy_service

router = APIRouter(prefix="/taxonomy", tags=["Taxonomy & Foods"])

@router.get("")
async def get_taxonomy_summary():
    return {
        "success": True,
        "supported_visual_classes": taxonomy_service.get_supported_visual_classes(),
        "categories": taxonomy_service.taxonomy_data.get("categories", {})
    }

@router.get("/resolve")
async def resolve_food_class(
    visual_class: str = Query(..., description="Visual YOLO class name"),
    alias: Optional[str] = Query(None, description="Optional regional alias (e.g. chapati, toast)")
):
    resolved = taxonomy_service.resolve_visual_class(visual_class, alias)
    return {"success": True, "resolved": resolved}
