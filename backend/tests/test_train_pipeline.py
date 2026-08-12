"""
Unit Test for FoodVision Model Training Pipeline
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from ml.training.train import train_foodvision_model

def test_train_pipeline():
    print("Testing Model Training Pipeline setup & dataset audit integration...")
    
    success = train_foodvision_model(
        dataset_dir="Phase_2_Model_Training/06_Split_Dataset",
        model_architecture="yolov8n.pt",
        version_name="test_v1.1",
        epochs=1,
        batch_size=8,
        output_models_dir="ml/models"
    )
    
    assert success is True, "Expected training pipeline setup to succeed after audit pass"
    
    metadata_path = Path("ml/models/test_v1.1/metadata.json")
    assert metadata_path.exists(), "metadata.json was not created"
    
    print("\nMODEL TRAINING PIPELINE TEST PASSED! [OK]")

if __name__ == "__main__":
    test_train_pipeline()
