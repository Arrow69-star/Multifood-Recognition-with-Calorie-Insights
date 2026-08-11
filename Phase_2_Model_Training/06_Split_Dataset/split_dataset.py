import os
import random
import shutil

# -------- CONFIG (FIXED PATHS) --------
# Pointing directly to your specific folders based on your previous messages
PHASE1_ROOT = r"D:\Multifood Project\Phase_1_Dataset_Collection"
SOURCE_IMAGES = os.path.join(PHASE1_ROOT, r"04_Preprocessed_Dataset\images")
SOURCE_LABELS = os.path.join(PHASE1_ROOT, r"04_Preprocessed_Dataset\labels")

ROOT = os.path.dirname(os.path.abspath(__file__))
TRAIN_IMG = os.path.join(ROOT, "Train_Set/images")
TRAIN_LBL = os.path.join(ROOT, "Train_Set/labels")
TEST_IMG  = os.path.join(ROOT, "Test_Set/images")
TEST_LBL  = os.path.join(ROOT, "Test_Set/labels")

TRAIN_RATIO = 0.8
SEED = 42
# -------------------------------------

random.seed(SEED)

# 1. Create Directories (Clean start if needed)
for path in [TRAIN_IMG, TRAIN_LBL, TEST_IMG, TEST_LBL]:
    os.makedirs(path, exist_ok=True)

# 2. Get all images (Support for multiple formats)
valid_extensions = (".jpg", ".jpeg", ".png", ".bmp")
try:
    images = [f for f in os.listdir(SOURCE_IMAGES) if f.lower().endswith(valid_extensions)]
except FileNotFoundError:
    print(f"❌ ERROR: Source folder not found: {SOURCE_IMAGES}")
    print("Please check your path.")
    exit()

# 3. Shuffle
random.shuffle(images)

# 4. Split
split_idx = int(len(images) * TRAIN_RATIO)
train_imgs = images[:split_idx]
test_imgs  = images[split_idx:]

def copy_files(img_list, img_dst, lbl_dst):
    count = 0
    for img in img_list:
        # A. Copy Image
        shutil.copy(os.path.join(SOURCE_IMAGES, img), img_dst)
        
        # B. Find matching Label (Robust method)
        # This handles image.jpg -> image.txt AND image.png -> image.txt
        label_name = os.path.splitext(img)[0] + ".txt"
        src_label_path = os.path.join(SOURCE_LABELS, label_name)
        
        if os.path.exists(src_label_path):
            shutil.copy(src_label_path, lbl_dst)
            count += 1
        else:
            print(f"⚠️ Warning: Missing label for {img}")
            
    return count

print("🚀 Starting Split...")
train_count = copy_files(train_imgs, TRAIN_IMG, TRAIN_LBL)
test_count = copy_files(test_imgs, TEST_IMG, TEST_LBL)

print("\n✅ Dataset split completed")
print(f"Training set: {train_count} pairs")
print(f"Testing set : {test_count} pairs")