"""
End-to-End Test for FoodVision Pipeline Orchestrator
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.services.orchestrator_service import orchestrator

def test_orchestrator():
    sample_vision_output = {
        "image_width": 640,
        "image_height": 640,
        "detections": [
            {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9821, "bbox": [100, 100, 200, 200]},
            {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9543, "bbox": [210, 100, 310, 200]},
            {"class_name": "egg", "class_id": 1, "confidence": 0.9912, "bbox": [400, 300, 500, 400]}
        ]
    }
    
    sample_user_profile = {
        "weight_kg": 75.0,
        "height_cm": 175.0,
        "age": 25,
        "gender": "male",
        "activity_level": "moderate",
        "goal": "weight_loss"
    }
    
    result = orchestrator.process_vision_output(sample_vision_output, sample_user_profile)
    
    print("Testing End-to-End Orchestrator Pipeline...")
    print(f"Total Items Detected: {result['counts']['total_items']}")
    print(f"Counts: {result['counts']['item_counts']}")
    print(f"Meal Calories: {result['meal_totals']['total_calories']} kcal")
    print(f"Meal Protein: {result['meal_totals']['total_protein_g']} g")
    print(f"Confidence Overall: {result['confidence']['overall']}")
    print(f"User TDEE: {result['health_sync']['tdee_kcal']} kcal")
    print(f"Target Calories: {result['health_sync']['target_calories_kcal']} kcal")
    
    assert result['counts']['total_items'] == 3
    assert result['counts']['item_counts'] == {"bread_slice": 2, "egg": 1}
    assert len(result['per_instance']) == 3
    assert result['confidence']['overall'] > 0.8
    assert result['health_sync']['bmi']['category'] == "Normal Weight"
    
    print("\nORCHESTRATOR PIPELINE END-TO-END TEST PASSED! [OK]")

if __name__ == "__main__":
    test_orchestrator()
