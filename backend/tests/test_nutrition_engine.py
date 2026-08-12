"""
Unit Test for FoodVision Nutrition Calculation Engine
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.services.counting_service import counting_engine
from backend.app.services.nutrition_service import nutrition_engine

def test_nutrition_engine():
    # 2 bread slices, 1 egg
    sample_detections = [
        {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9821, "bbox": [100, 100, 200, 200]},
        {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9543, "bbox": [210, 100, 310, 200]},
        {"class_name": "egg", "class_id": 1, "confidence": 0.9912, "bbox": [400, 300, 500, 400]}
    ]
    
    counting_res = counting_engine.process_detections(sample_detections)
    result = nutrition_engine.calculate_meal_nutrition(counting_res, 640, 640)
    
    print("Testing Deterministic Nutrition Calculation Engine...")
    print(f"Total Items Detected: {result['meal_totals']['total_items']}")
    print(f"Total Calories: {result['meal_totals']['total_calories']} kcal")
    print(f"Total Protein: {result['meal_totals']['total_protein_g']} g")
    print(f"Total Carbs: {result['meal_totals']['total_carbs_g']} g")
    print(f"Total Fat: {result['meal_totals']['total_fat_g']} g")
    
    print("\nGroup Summary:")
    for g in result['groups']:
        print(f"  - {g['food_name']} x {g['count']} = {g['total_calories']} kcal ({g['total_protein_g']}g P, {g['total_carbs_g']}g C, {g['total_fat_g']}g F)")
        
    print("\nPer-Instance Breakdown:")
    for inst in result['per_instance']:
        print(f"  - [{inst['instance_id']}] {inst['food_name']} ({inst['portion_size']}): {inst['calories']} kcal")

    assert result['meal_totals']['total_items'] == 3
    assert len(result['per_instance']) == 3
    assert len(result['groups']) == 2
    print("\nNUTRITION ENGINE TEST PASSED! [OK]")

if __name__ == "__main__":
    test_nutrition_engine()
