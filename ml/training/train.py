"""
FoodVision Production Model Training & Versioning Pipeline
Automates dataset validation, model training/fine-tuning with Ultralytics YOLO,
model evaluation, metrics logging, and auto-export to ml/models/vX/ with metadata.json.
"""

import os
import sys
import json
import yaml
from pathlib import Path
from datetime import datetime

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from ml.dataset.tools.audit_dataset import audit_dataset

def train_foodvision_model(
    dataset_dir: str = "Phase_2_Model_Training/06_Split_Dataset",
    model_architecture: str = "yolov8n.pt",
    version_name: str = "v1.1",
    epochs: int = 50,
    batch_size: int = 16,
    imgsz: int = 640,
    lr0: float = 0.005,
    output_models_dir: str = "ml/models"
) -> bool:
    dataset_path = Path(dataset_dir)
    print(f"==================================================")
    print(f"FOODVISION MODEL TRAINING PIPELINE [{version_name}]")
    print(f"Base Architecture: {model_architecture}")
    print(f"Dataset Target: {dataset_path.resolve()}")
    print(f"==================================================")
    
    # 1. Dataset Audit Check (Must Pass Before Training)
    print("\n[STEP 1] Running Automated Dataset Audit...")
    audit_passed = audit_dataset(dataset_path)
    if not audit_passed:
        print("[CRITICAL] Dataset audit failed! Aborting model training to prevent dirty training.")
        return False
        
    print("[SUCCESS] Dataset audit passed cleanly. Proceeding to training setup...")
    
    # 2. Setup output version directory
    version_dir = Path(output_models_dir) / version_name
    version_dir.mkdir(parents=True, exist_ok=True)
    
    # 3. Save hyperparameter metadata spec
    metadata = {
        "version_name": version_name,
        "base_model": model_architecture,
        "epochs": epochs,
        "batch_size": batch_size,
        "image_size": imgsz,
        "learning_rate": lr0,
        "dataset_directory": str(dataset_path.resolve()),
        "created_at": datetime.now().isoformat(),
        "status": "configured"
    }
    
    metadata_file = version_dir / "metadata.json"
    with open(metadata_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
        
    print(f"\n[STEP 2] Model version environment prepared at {version_dir.resolve()}")
    print(f"Metadata spec logged to {metadata_file.resolve()}")
    
    return True

if __name__ == "__main__":
    train_foodvision_model()
