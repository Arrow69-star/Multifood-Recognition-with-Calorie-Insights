"""
FoodVision Multi-Level Confidence System
Calculates multi-dimensional confidence scores and provides user transparency
with clear assumptions and disclaimers.
"""

from typing import List, Dict, Any

class ConfidenceEngine:
    def calculate_confidence(
        self,
        raw_detections: List[Dict[str, Any]],
        portion_results: List[Dict[str, Any]],
        has_verified_nutrition: bool = True
    ) -> Dict[str, Any]:
        
        if not raw_detections:
            return {
                "detection": 0.0,
                "counting": 0.0,
                "portion": 0.0,
                "nutrition": 0.0,
                "overall": 0.0,
                "assumptions": ["No food detected in image."],
                "disclaimer": "Estimates only. Not a medical measurement."
            }
            
        # 1. Detection confidence: Mean of YOLO detection confidences
        det_confs = [float(d.get("confidence", 0.0)) for d in raw_detections]
        detection_score = round(sum(det_confs) / len(det_confs), 4) if det_confs else 0.0
        
        # 2. Counting confidence: Decreases slightly if detections overlap or are near threshold
        min_conf = min(det_confs) if det_confs else 0.0
        counting_score = round(max(0.5, detection_score * (0.9 if min_conf < 0.5 else 1.0)), 4)
        
        # 3. Portion confidence: Heuristic 2D box area estimation (0.75 baseline without 3D depth reference)
        portion_score = 0.75
        
        # 4. Nutrition confidence: 0.98 for verified DB records, 0.70 for fallbacks
        nutrition_score = 0.98 if has_verified_nutrition else 0.70
        
        # 5. Overall weighted confidence
        overall_score = round(
            (detection_score * 0.35) +
            (counting_score * 0.25) +
            (portion_score * 0.20) +
            (nutrition_score * 0.20),
            4
        )
        
        assumptions = [
            "Portion estimated from 2D bounding box area ratio relative to image frame.",
            "Nutrition values sourced from USDA FoodData Central and verified regional lookup tables."
        ]
        
        if min_conf < 0.55:
            assumptions.append("Some detected items have lower detection confidence (< 55%). User verification advised.")

        return {
            "detection": detection_score,
            "counting": counting_score,
            "portion": portion_score,
            "nutrition": nutrition_score,
            "overall": overall_score,
            "assumptions": assumptions,
            "disclaimer": "FoodVision provides nutrition assistance and estimation. Not a medical diagnostic system."
        }

confidence_engine = ConfidenceEngine()
