"""
Unit Test for Error Analysis & Hard Example Mining System
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from ml.training.error_analysis import error_analyzer

def test_error_analysis():
    print("Testing Error Analysis Engine...")
    
    # Mock prediction results with one low-confidence detection
    mock_predictions = [
        {
            "image_path": "Phase_2_Model_Training/06_Split_Dataset/Test_Set/images/sample1.jpg",
            "label_path": "Phase_2_Model_Training/06_Split_Dataset/Test_Set/labels/sample1.txt",
            "detections": [{"class_id": 0, "confidence": 0.98, "bbox": [10, 10, 50, 50]}]
        },
        {
            "image_path": "Phase_2_Model_Training/06_Split_Dataset/Test_Set/images/sample2.jpg",
            "label_path": "Phase_2_Model_Training/06_Split_Dataset/Test_Set/labels/sample2.txt",
            "detections": [{"class_id": 8, "confidence": 0.35, "bbox": [20, 20, 60, 60]}]  # Low conf!
        }
    ]
    
    res = error_analyzer.analyze_predictions(mock_predictions, conf_threshold=0.50)
    
    print(f"Total Analyzed: {res['total_analyzed']}")
    print(f"Low Confidence Detections Found: {res['low_confidence_detections']}")
    print(f"Hard Examples Extracted: {res['hard_examples_extracted']}")
    print(f"Output Directory: {res['output_directory']}")
    
    assert res['total_analyzed'] == 2
    assert res['low_confidence_detections'] == 1
    print("\nERROR ANALYSIS TEST PASSED! [OK]")

if __name__ == "__main__":
    test_error_analysis()
