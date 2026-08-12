"""
FoodVision Pipeline Orchestrator
Coordinates the 7-layer architecture:
Vision Layer -> Counting Engine -> Portion Engine -> Nutrition Engine -> Health Engine -> Confidence System.
"""

from typing import Dict, Any, Optional
from backend.app.services.counting_service import counting_engine
from backend.app.services.nutrition_service import nutrition_engine
from backend.app.services.health_service import health_engine
from backend.app.services.confidence_service import confidence_engine
from backend.app.services.scoring_service import scoring_engine
from backend.app.services.alternatives_service import alternatives_engine
from backend.app.services.coach_service import coach_agent


class PipelineOrchestrator:
    def process_vision_output(
        self,
        vision_result: Dict[str, Any],
        user_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        raw_detections = vision_result.get("detections", [])
        img_w = vision_result.get("image_width", 640)
        img_h = vision_result.get("image_height", 640)
        
        # Standardize bbox format
        formatted_detections = []
        for d in raw_detections:
            bbox = d.get("bbox")
            if isinstance(bbox, dict):
                bbox_list = [bbox["x1"], bbox["y1"], bbox["x2"], bbox["y2"]]
            else:
                bbox_list = bbox or []
            
            formatted_detections.append({
                "class_name": d.get("class_name"),
                "class_id": d.get("class_id"),
                "confidence": d.get("confidence", 0.0),
                "bbox": bbox_list
            })
            
        # 1. Counting Engine
        counting_res = counting_engine.process_detections(formatted_detections)
        
        # 2. Nutrition Engine & Portion Engine
        nutrition_res = nutrition_engine.calculate_meal_nutrition(counting_res, img_w, img_h)
        
        # 3. Multi-Level Confidence Engine
        confidence_res = confidence_engine.calculate_confidence(
            formatted_detections,
            nutrition_res["per_instance"],
            has_verified_nutrition=True
        )
        
        # 4. Health Sync
        health_sync = None
        if user_profile:
            health_sync = health_engine.calculate_full_profile(
                weight_kg=user_profile.get("weight_kg", 70.0),
                height_cm=user_profile.get("height_cm", 170.0),
                age_years=user_profile.get("age", 25),
                gender=user_profile.get("gender", "male"),
                activity_level=user_profile.get("activity_level", "moderate"),
                goal=user_profile.get("goal", "maintenance")
            )
            
        # 5. Meal Scoring Engine
        score_res = scoring_engine.score_meal(
            nutrition_res["meal_totals"],
            nutrition_res["per_instance"]
        )
        
        # 6. Smart Food Alternatives Engine
        swaps_res = alternatives_engine.suggest_swaps(nutrition_res["per_instance"])
        
        # 7. AI Nutrition Coach
        coach_res = coach_agent.generate_coaching_advice(
            nutrition_res["meal_totals"],
            nutrition_res["per_instance"],
            score_res,
            health_sync
        )
            
        return {
            "counts": {
                "total_items": counting_res["total_items"],
                "item_counts": counting_res["item_counts"]
            },
            "per_instance": nutrition_res["per_instance"],
            "groups": nutrition_res["groups"],
            "meal_totals": nutrition_res["meal_totals"],
            "confidence": confidence_res,
            "meal_score": score_res,
            "food_swaps": swaps_res,
            "ai_coach": coach_res,
            "health_sync": health_sync
        }

orchestrator = PipelineOrchestrator()

