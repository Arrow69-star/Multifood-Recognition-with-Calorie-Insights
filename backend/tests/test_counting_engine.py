"""
Unit Test for FoodVision Counting Engine
"""

import sys
from pathlib import Path

# Add backend root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.services.counting_service import counting_engine

def test_counting_engine():
    sample_detections = [
        {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9821, "bbox": [100, 100, 200, 200]},
        {"class_name": "bread_slice", "class_id": 8, "confidence": 0.9543, "bbox": [210, 100, 310, 200]},
        {"class_name": "egg", "class_id": 1, "confidence": 0.9912, "bbox": [400, 300, 500, 400]}
    ]
    
    result = counting_engine.process_detections(sample_detections)
    
    print("Testing Counting Engine...")
    print(f"Total Items: {result['total_items']}")
    print(f"Item Counts: {result['item_counts']}")
    print("Instances:")
    for inst in result['instances']:
        print(f"  - ID: {inst['instance_id']}, Class: {inst['class_name']}, Conf: {inst['confidence']}")
        
    assert result['total_items'] == 3, "Expected 3 total items"
    assert result['item_counts'] == {"bread_slice": 2, "egg": 1}, "Item counts mismatch"
    assert result['instances'][0]['instance_id'] == "bread_slice_001", "Instance ID mismatch"
    assert result['instances'][1]['instance_id'] == "bread_slice_002", "Instance ID mismatch"
    assert result['instances'][2]['instance_id'] == "egg_001", "Instance ID mismatch"
    print("\nCOUNTING ENGINE TEST PASSED! [OK]")

if __name__ == "__main__":
    test_counting_engine()
