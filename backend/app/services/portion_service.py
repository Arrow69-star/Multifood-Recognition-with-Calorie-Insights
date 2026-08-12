"""
FoodVision Portion Estimation Engine
Estimates relative portion size (Small, Medium, Large) and weight multiplier
from bounding box area relative to image dimensions.
"""

from typing import List, Dict, Any

class PortionEstimator:
    def estimate_portion(self, bbox: List[float], img_w: int = 640, img_h: int = 640) -> Dict[str, Any]:
        """
        bbox format: [x1, y1, x2, y2]
        """
        if not bbox or len(bbox) != 4 or img_w <= 0 or img_h <= 0:
            return {"size": "Medium", "multiplier": 1.0, "area_ratio": 0.08}
            
        x1, y1, x2, y2 = bbox
        box_w = abs(x2 - x1)
        box_h = abs(y2 - y1)
        
        box_area = box_w * box_h
        img_area = img_w * img_h
        
        ratio = box_area / img_area if img_area > 0 else 0.08
        
        if ratio < 0.04:
            return {"size": "Small", "multiplier": 0.7, "area_ratio": round(ratio, 4)}
        elif ratio < 0.12:
            return {"size": "Medium", "multiplier": 1.0, "area_ratio": round(ratio, 4)}
        else:
            return {"size": "Large", "multiplier": 1.3, "area_ratio": round(ratio, 4)}

portion_estimator = PortionEstimator()
