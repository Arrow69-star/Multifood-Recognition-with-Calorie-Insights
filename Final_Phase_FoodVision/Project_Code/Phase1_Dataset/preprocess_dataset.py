# preprocess_dataset.py
import os, cv2, shutil
from tqdm import tqdm
import albumentations as A

ROOT = os.path.dirname(os.path.abspath(__file__))
# ROOT = r"D:\multifood_dataset"
COMBINED_DIR = os.path.join(ROOT, "01_Raw_Dataset", "combined")
ANNOT_IN = os.path.join(ROOT, "02_Annotations")

OUT_DIR = os.path.join(ROOT, "04_Preprocessed_Dataset")
IMG_OUT = os.path.join(OUT_DIR, "images")
LBL_OUT = os.path.join(OUT_DIR, "labels")

os.makedirs(IMG_OUT, exist_ok=True)
os.makedirs(LBL_OUT, exist_ok=True)

IMG_W, IMG_H = 640, 640

aug = A.Compose([
    A.Resize(IMG_H, IMG_W),
    A.RandomBrightnessContrast(p=0.25),
    A.GaussianBlur(blur_limit=3, p=0.12),
])

files = sorted([f for f in os.listdir(COMBINED_DIR) if f.lower().endswith((".jpg",".jpeg",".png"))])

for idx, fname in enumerate(tqdm(files, desc="Preprocessing combined images")):
    src = os.path.join(COMBINED_DIR, fname)
    img = cv2.imread(src)
    if img is None:
        continue
    res = aug(image=img)["image"]
    out_name = f"img{idx+1:03d}.jpg"
    out_path = os.path.join(IMG_OUT, out_name)
    cv2.imwrite(out_path, res)

    src_txt = os.path.join(ANNOT_IN, fname.replace(".jpg", ".txt"))
    dst_txt = os.path.join(LBL_OUT, out_name.replace(".jpg", ".txt"))
    if os.path.exists(src_txt):
        shutil.copy(src_txt, dst_txt)
    else:
        open(dst_txt, "w").close()

print("Preprocessing done. Images in:", IMG_OUT, "Labels in:", LBL_OUT)
