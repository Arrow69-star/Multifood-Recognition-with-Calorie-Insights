"""
split_dataset.py

Splits YOLO dataset into:
- 80% Training
- 20% Testing

Keeps images and labels together.
"""

import os
import random
import shutil

# ---------------- CONFIG ----------------
ROOT = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(ROOT, "04_Preprocessed_Dataset/images")
LABEL_DIR = os.path.join(ROOT, "04_Preprocessed_Dataset/labels")

OUT_BASE = os.path.join(ROOT, "06_Split_Dataset")
TRAIN_RATIO = 0.8
SEED = 42
# ----------------------------------------

random.seed(SEED)

# output folders
train_img = os.path.join(OUT_BASE, "Train_Set/images")
train_lbl = os.path.join(OUT_BASE, "Train_Set/labels")
test_img  = os.path.join(OUT_BASE, "Test_Set/images")
test_lbl  = os.path.join(OUT_BASE, "Test_Set/labels")

for p in [train_img, train_lbl, test_img, test_lbl]:
    os.makedirs(p, exist_ok=True)

# collect images
images = [f for f in os.listdir(IMAGE_DIR)
          if f.lower().endswith((".jpg", ".png", ".jpeg"))]

images.sort()
random.shuffle(images)

split_idx = int(len(images) * TRAIN_RATIO)
train_files = images[:split_idx]
test_files  = images[split_idx:]

def copy_pair(img_name, img_dst, lbl_dst):
    shutil.copy(os.path.join(IMAGE_DIR, img_name), img_dst)
    lbl_name = os.path.splitext(img_name)[0] + ".txt"
    shutil.copy(os.path.join(LABEL_DIR, lbl_name), lbl_dst)

for img in train_files:
    copy_pair(img, train_img, train_lbl)

for img in test_files:
    copy_pair(img, test_img, test_lbl)

print("✅ Dataset split completed!")
print(f"Training images: {len(train_files)}")
print(f"Testing images:  {len(test_files)}")
print("📁 Output folder:", OUT_BASE)
