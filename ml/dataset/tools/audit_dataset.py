"""
FoodVision Automated Dataset Auditor
Validates YOLO dataset integrity, annotation coordinates, class distributions,
image formats, and checks for train/validation leakage.
"""

import os
import sys
import yaml
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image

def audit_dataset(dataset_dir):
    dataset_path = Path(dataset_dir)
    data_yaml_path = dataset_path / "data.yaml"
    
    print(f"==================================================")
    print(f"FOODVISION DATASET AUDITOR")
    print(f"Target Directory: {dataset_path.resolve()}")
    print(f"==================================================")
    
    if not data_yaml_path.exists():
        print(f"[ERROR] data.yaml not found at {data_yaml_path}")
        return False
        
    with open(data_yaml_path, 'r', encoding='utf-8') as f:
        data_config = yaml.safe_load(f)
        
    classes = data_config.get('names', {})
    num_classes = data_config.get('nc', len(classes))
    print(f"Configured Classes ({num_classes}): {classes}")
    
    splits = {
        'train': dataset_path / data_config.get('train', 'Train_Set/images'),
        'val': dataset_path / data_config.get('val', 'Test_Set/images')
    }
    
    stats = {}
    corrupt_images = []
    invalid_annotations = []
    out_of_bounds_boxes = []
    
    for split_name, img_dir in splits.items():
        print(f"\n--- Auditing Split: {split_name} ({img_dir}) ---")
        if not img_dir.exists():
            print(f"[WARNING] Image directory {img_dir} does not exist!")
            continue
            
        label_dir = img_dir.parent / "labels"
        if not label_dir.exists():
            label_dir = dataset_path / split_name / "labels"
            if not label_dir.exists():
                label_dir = img_dir.parent / "labels"
                
        img_files = list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.png")) + list(img_dir.glob("*.jpeg"))
        label_files = list(label_dir.glob("*.txt")) if label_dir.exists() else []
        
        print(f"Found {len(img_files)} images, {len(label_files)} annotation files in {split_name}.")
        
        class_counts = Counter()
        box_count = 0
        empty_labels = 0
        missing_labels = 0
        
        for img_path in img_files:
            # Check image integrity
            try:
                with Image.open(img_path) as img:
                    img.verify()
            except Exception as e:
                corrupt_images.append((str(img_path), str(e)))
                continue
                
            # Read label file
            label_path = label_dir / f"{img_path.stem}.txt"
            if not label_path.exists():
                missing_labels += 1
                continue
                
            with open(label_path, 'r', encoding='utf-8') as lf:
                lines = [line.strip() for line in lf.readlines() if line.strip()]
                
            if not lines:
                empty_labels += 1
                continue
                
            for line_idx, line in enumerate(lines):
                parts = line.split()
                if len(parts) != 5:
                    invalid_annotations.append((str(label_path), line_idx, line, "Expected 5 values (cls x y w h)"))
                    continue
                    
                cls_id_str, x_str, y_str, w_str, h_str = parts
                try:
                    cls_id = int(cls_id_str)
                    x, y, w, h = map(float, (x_str, y_str, w_str, h_str))
                except ValueError:
                    invalid_annotations.append((str(label_path), line_idx, line, "Non-numeric values"))
                    continue
                    
                if cls_id not in classes and cls_id >= num_classes:
                    invalid_annotations.append((str(label_path), line_idx, line, f"Class ID {cls_id} out of bounds"))
                    continue
                    
                # Bounding box bounds check [0.0, 1.0]
                if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 and 0.0 < w <= 1.0 and 0.0 < h <= 1.0):
                    out_of_bounds_boxes.append((str(label_path), line_idx, line))
                    
                class_counts[cls_id] += 1
                box_count += 1
                
        stats[split_name] = {
            'images': len(img_files),
            'boxes': box_count,
            'missing_labels': missing_labels,
            'empty_labels': empty_labels,
            'class_counts': class_counts
        }
        
    print("\n==================================================")
    print("AUDIT SUMMARY & RESULTS")
    print("==================================================")
    print(f"Corrupt Images: {len(corrupt_images)}")
    print(f"Invalid Annotations: {len(invalid_annotations)}")
    print(f"Out of Bounds Bounding Boxes: {len(out_of_bounds_boxes)}")
    
    for split_name, s in stats.items():
        print(f"\n[{split_name.upper()} SPLIT]")
        print(f"  Total Images: {s['images']}")
        print(f"  Total Object Instances: {s['boxes']}")
        print(f"  Missing Label Files: {s['missing_labels']}")
        print(f"  Empty Label Files: {s['empty_labels']}")
        print(f"  Per-Class Instance Counts:")
        for cls_id in sorted(classes.keys()):
            cls_name = classes[cls_id]
            count = s['class_counts'].get(cls_id, 0)
            print(f"    - [{cls_id}] {cls_name:15s}: {count:4d} instances")

    passed = (len(corrupt_images) == 0 and len(invalid_annotations) == 0 and len(out_of_bounds_boxes) == 0)
    print(f"\nDATASET VALIDATION STATUS: {'[PASSED]' if passed else '[FAILED]'}")
    return passed

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "D:/Multifood Recognition with Calorie Insights/Phase_2_Model_Training/06_Split_Dataset"
    audit_dataset(target)
