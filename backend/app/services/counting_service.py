"""
FoodVision Instance Counting Engine
Transforms raw YOLO bounding box detections into unique instance-tracked items,
class-level item counts, and per-item structured metadata.
"""

from typing import List, Dict, Any
from collections import Counter

class CountingEngine:
    def __init__(self):
        pass

    def process_detections(self, raw_detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Input format expected from Vision Layer (YOLO):
        [
            {"class_name": "bread_slice", "confidence": 0.98, "bbox": [120, 210, 250, 300]},
            {"class_name": "bread_slice", "confidence": 0.96, "bbox": [300, 215, 430, 310]},
            {"class_name": "egg", "confidence": 0.99, "bbox": [510, 120, 690, 390]}
        ]

        Output format:
        - tracked_instances: List of objects with unique instance_ids (e.g. bread_slice_001, bread_slice_002)
        - item_counts: Dictionary of counts per food class {"bread_slice": 2, "egg": 1}
        - total_items: Total count of detected food items
        """
        class_instance_counters = Counter()
        tracked_instances = []
        
        for det in raw_detections:
            cls_name = det.get("class_name", "unknown")
            class_instance_counters[cls_name] += 1
            idx = class_instance_counters[cls_name]
            
            # Format unique instance ID (e.g., bread_slice_001)
            instance_id = f"{cls_name}_{idx:03d}"
            
            instance_record = {
                "instance_id": instance_id,
                "class_name": cls_name,
                "class_id": det.get("class_id"),
                "confidence": round(float(det.get("confidence", 0.0)), 4),
                "bbox": det.get("bbox", []),
                "instance_number": idx
            }
            tracked_instances.append(instance_record)
            
        item_counts = dict(class_instance_counters)
        total_items = len(tracked_instances)
        
        return {
            "total_items": total_items,
            "item_counts": item_counts,
            "instances": tracked_instances
        }

# Global singleton instance
counting_engine = CountingEngine()
