import os
from ultralytics import YOLO

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "fine_tuned_best.pt")

class FoodDetector:
    def __init__(self):
        # We will lazily load the model on first prediction to avoid slow startup
        self.model = None
        self.class_names = {
            0: "roti", 1: "egg", 2: "drink", 3: "fruits", 4: "vegetables",
            5: "salad", 6: "pizza_slice", 7: "pulao", 8: "bread_slice", 9: "rice"
        }

    def _load_model(self):
        if self.model is None:
            if not os.path.exists(MODEL_PATH):
                raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
            self.model = YOLO(MODEL_PATH)

    def predict(self, image_path: str, conf_threshold: float = 0.40) -> dict:
        """
        Run YOLO inference on image.
        Returns: {
            "image_width": int, "image_height": int,
            "detections": [
                {"class_name": str, "class_id": int, "confidence": float,
                 "bbox": {"x1": int, "y1": int, "x2": int, "y2": int}}
            ]
        }
        """
        self._load_model()
        results = self.model.predict(source=image_path, conf=conf_threshold, 
                                      iou=0.45, max_det=20, verbose=False)
        
        result = results[0]
        image_height, image_width = result.orig_shape
        
        detections = []
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            conf = float(box.conf[0])
            class_id = int(box.cls[0])
            class_name = self.class_names.get(class_id, f"class_{class_id}")
            
            detections.append({
                "class_name": class_name,
                "class_id": class_id,
                "confidence": round(conf, 4),
                "bbox": {
                    "x1": int(x1),
                    "y1": int(y1),
                    "x2": int(x2),
                    "y2": int(y2)
                }
            })
            
        return {
            "image_width": image_width,
            "image_height": image_height,
            "detections": detections
        }

# Singleton instance
detector = FoodDetector()
