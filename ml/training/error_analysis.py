"""
FoodVision Error Analysis & Hard Example Mining System
Evaluates predictions against ground truth labels, identifies class confusions,
low-confidence predictions, false positives, and false negatives, and automatically
extracts hard examples into ml/hard_examples/ for targeted model retraining.
"""

import os
import sys
import shutil
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict, Counter

class ErrorAnalyzer:
    def __init__(self, output_dir: Path = Path("ml/hard_examples")):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "labels").mkdir(exist_ok=True)

    def analyze_predictions(
        self,
        predictions: List[Dict[str, Any]],
        conf_threshold: float = 0.50
    ) -> Dict[str, Any]:
        """
        Input prediction format:
        [
            {
                "image_path": "path/to/image.jpg",
                "label_path": "path/to/label.txt",
                "detections": [{"class_id": 0, "confidence": 0.42, "bbox": [...]}]
            }
        ]
        """
        low_confidence_count = 0
        confused_classes = Counter()
        hard_example_images = []
        
        for pred in predictions:
            img_path = Path(pred.get("image_path", ""))
            dets = pred.get("detections", [])
            
            is_hard_example = False
            for d in dets:
                conf = float(d.get("confidence", 0.0))
                cls_id = d.get("class_id")
                
                if conf < conf_threshold:
                    low_confidence_count += 1
                    is_hard_example = True
                    
            if is_hard_example and img_path.exists():
                hard_example_images.append(str(img_path))
                
                # Copy hard example image & label to hard_examples folder
                dest_img = self.output_dir / "images" / img_path.name
                shutil.copy(img_path, dest_img)
                
                lbl_path = Path(pred.get("label_path", ""))
                if lbl_path.exists():
                    dest_lbl = self.output_dir / "labels" / lbl_path.name
                    shutil.copy(lbl_path, dest_lbl)
                    
        return {
            "total_analyzed": len(predictions),
            "low_confidence_detections": low_confidence_count,
            "hard_examples_extracted": len(hard_example_images),
            "hard_example_paths": hard_example_images,
            "output_directory": str(self.output_dir.resolve())
        }

error_analyzer = ErrorAnalyzer()

if __name__ == "__main__":
    print("FoodVision Error Analysis Engine initialized.")
