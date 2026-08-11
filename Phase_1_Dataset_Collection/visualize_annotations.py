import cv2
import os
import random
import glob
import numpy as np

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
ROOT = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(ROOT, "01_Raw_Dataset")
OUTPUT_DIR = os.path.join(ROOT, "visualizations")
SAMPLE_OUTPUT_COUNT = 10
CANVAS_SIZE = (416, 416)   # height, width
MIN_ITEMS = 2
MAX_ITEMS = 3

VALID_CLASSES = [
    "bread_slice",
    "drink",
    "egg",
    "fruits",
    "pizza_slice",
    "pulao",
    "rice",
    "roti",
    "salad",
    "vegetables"
]

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# UTIL: Resize without stretching (preserve quality)
# ---------------------------------------------------------
def resize_no_stretch(img, max_w, max_h):
    h, w = img.shape[:2]

    if w <= max_w and h <= max_h:
        return img

    scale = min(max_w / w, max_h / h)
    new_w = int(w * scale)
    new_h = int(h * scale)

    return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

# ---------------------------------------------------------
# UTIL: Label outside image
# ---------------------------------------------------------
def draw_label_outside(frame, text, x, y, img_w):
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.6
    thickness = 2

    text_size = cv2.getTextSize(text, font, scale, thickness)[0]

    label_x = x + (img_w // 2) - (text_size[0] // 2)
    label_y = y - 8  # above the image

    label_x = max(5, min(label_x, frame.shape[1] - text_size[0] - 5))

    cv2.rectangle(
        frame,
        (label_x - 4, label_y - text_size[1] - 4),
        (label_x + text_size[0] + 4, label_y + 4),
        (0, 0, 0),
        -1
    )

    cv2.putText(frame, text, (label_x, label_y),
                cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), thickness)

# ---------------------------------------------------------
# LOAD DATASET IMAGES – EXCLUDE "combined"
# ---------------------------------------------------------
food_images = {}

for folder in os.listdir(DATASET_DIR):
    folder_path = os.path.join(DATASET_DIR, folder)

    if not os.path.isdir(folder_path):
        continue

    if folder == "combined":
        continue  # ❌ SKIP THIS FOLDER COMPLETELY

    if folder not in VALID_CLASSES:
        continue  # ensure only allowed classes

    image_files = (
        glob.glob(os.path.join(folder_path, "*.jpg")) +
        glob.glob(os.path.join(folder_path, "*.jpeg")) +
        glob.glob(os.path.join(folder_path, "*.png"))
    )

    if image_files:
        food_images[folder] = image_files

if not food_images:
    raise Exception("❌ No valid class images found. Check dataset folders.")

print("Loaded classes:", list(food_images.keys()))

# ---------------------------------------------------------
# GENERATE EACH 416×416 SAMPLE IMAGE
# ---------------------------------------------------------
def generate_sample(index):

    frame = np.ones((CANVAS_SIZE[0], CANVAS_SIZE[1], 3), dtype=np.uint8) * 255

    num_items = random.randint(MIN_ITEMS, MAX_ITEMS)
    chosen_classes = random.sample(list(food_images.keys()), num_items)

    # Pre-defined slots (no overlap)
    slots = [
        (20, 20, 180, 180),
        (216, 20, 180, 180),
        (118, 216, 180, 180)
    ]
    random.shuffle(slots)

    for i, cls in enumerate(chosen_classes):
        img_path = random.choice(food_images[cls])
        img = cv2.imread(img_path)

        if img is None:
            continue

        x, y, w, h = slots[i]

        img_resized = resize_no_stretch(img, w, h)

        ih, iw = img_resized.shape[:2]
        frame[y:y + ih, x:x + iw] = img_resized

        cv2.rectangle(frame, (x, y), (x + iw, y + ih), (0, 255, 0), 2)

        draw_label_outside(frame, cls, x, y, iw)

    out_path = os.path.join(OUTPUT_DIR, f"sample_{index+1}.jpg")
    cv2.imwrite(out_path, frame)
    print(f"Saved: {out_path}")

# ---------------------------------------------------------
# RUN GENERATION
# ---------------------------------------------------------
for i in range(SAMPLE_OUTPUT_COUNT):
    generate_sample(i)

print("\n🎉 DONE — All samples saved in:", OUTPUT_DIR)
