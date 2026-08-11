# generate_annotations.py
import os, json, cv2

ROOT = os.path.dirname(os.path.abspath(__file__))
# ROOT = r"D:\multifood_dataset"
MAPPING_JSON = os.path.join(ROOT, "04_Preprocessed_Dataset", "mapping.json")
COMBINED_DIR = os.path.join(ROOT, "01_Raw_Dataset", "combined")
ANNOT_DIR = os.path.join(ROOT, "02_Annotations")
os.makedirs(ANNOT_DIR, exist_ok=True)

CLASSES_FOLDER = ["roti","egg","drink","fruits","vegetables","salad","pizza_slice","pulao","bread_slice","rice"]

if not os.path.exists(MAPPING_JSON):
    raise FileNotFoundError("Mapping JSON not found. Run combine_images.py first.")

with open(MAPPING_JSON, "r") as f:
    mapping = json.load(f)

count = 0
for img_name, items in mapping.items():
    img_path = os.path.join(COMBINED_DIR, img_name)
    if not os.path.exists(img_path):
        continue
    img = cv2.imread(img_path)
    h,w = img.shape[:2]
    txt_path = os.path.join(ANNOT_DIR, img_name.replace(".jpg", ".txt"))
    with open(txt_path, "w") as out:
        for it in items:
            cls = it["class"]
            x1,y1,x2,y2 = it["bbox"]
            cx = ((x1 + x2)/2.0) / w
            cy = ((y1 + y2)/2.0) / h
            bw = (x2 - x1) / float(w)
            bh = (y2 - y1) / float(h)
            out.write(f"{CLASSES_FOLDER.index(cls)} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")
    count += 1

print(f"Regenerated {count} annotation files into {ANNOT_DIR}")
