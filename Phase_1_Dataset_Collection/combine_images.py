# combine_images.py
import os, cv2, random, json, numpy as np
from tqdm import tqdm

ROOT = os.path.dirname(os.path.abspath(__file__))
# ROOT = r"D:\multifood_dataset"
RAW_ROOT = os.path.join(ROOT, "01_Raw_Dataset")
COMBINED_DIR = os.path.join(RAW_ROOT, "combined")
ANNOT_DIR = os.path.join(ROOT, "02_Annotations")
MAPPING_JSON = os.path.join(ROOT, "04_Preprocessed_Dataset", "mapping.json")

CLASSES_FOLDER = ["roti","egg","drink","fruits","vegetables","salad","pizza_slice","pulao","bread_slice","rice"]
# Display labels exactly as you wanted:
CLASSES_LABEL =   ["Roti","Egg","Drink","Fruits","Vegetables","Salad","Pizza_slice","Pulao","Bread","Rice"]

TOTAL_IMAGES = 400
MIN_ITEMS = 2
MAX_ITEMS = 3   # allows 2 or 3 items per image per your spec
CANVAS_W, CANVAS_H = 640, 640
CELL_W, CELL_H = CANVAS_W//2, CANVAS_H//2

os.makedirs(COMBINED_DIR, exist_ok=True)
os.makedirs(ANNOT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(MAPPING_JSON), exist_ok=True)

rand = random.Random(42)

def list_images(cls):
    d = os.path.join(RAW_ROOT, cls)
    return [os.path.join(d,f) for f in os.listdir(d) if f.lower().endswith((".jpg",".jpeg",".png"))] if os.path.isdir(d) else []

class_images = {c: list_images(c) for c in CLASSES_FOLDER}
for c,lst in class_images.items():
    if not lst:
        print(f"WARNING: no images for class folder '{c}' ({os.path.join(RAW_ROOT,c)})")

def load_fit_cell(path):
    img = cv2.imread(path)
    if img is None:
        return None
    h,w = img.shape[:2]
    scale = min(CELL_W/max(1,w), CELL_H/max(1,h))
    nw, nh = max(1,int(w*scale)), max(1,int(h*scale))
    resized = cv2.resize(img, (nw, nh))
    cell = np.ones((CELL_H, CELL_W, 3), dtype=np.uint8)*255
    x_off = (CELL_W - nw)//2
    y_off = (CELL_H - nh)//2
    cell[y_off:y_off+nh, x_off:x_off+nw] = resized
    bbox_in_cell = (x_off, y_off, x_off+nw, y_off+nh)
    return cell, bbox_in_cell

def place_cells_special(cells_grid_dict):
    """
    cells_grid_dict: dict mapping slot index -> (cell_img, bbox_in_cell)
    slot indices: 0=TL,1=TR,2=BL,3=BR
    returns canvas (640x640) and list of full box coords in order of provided slots
    """
    canvas = np.ones((CANVAS_H, CANVAS_W, 3), dtype=np.uint8)*255
    slots = [(0,0),(CELL_W,0),(0,CELL_H),(CELL_W,CELL_H)]
    full_boxes = []
    placed_labels = []
    for slot_idx in range(4):
        item = cells_grid_dict.get(slot_idx)
        if item is None:
            continue
        cell_img, bbox = item
        px, py = slots[slot_idx]
        ch, cw = cell_img.shape[:2]
        canvas[py:py+ch, px:px+cw] = cell_img
        x1_cell,y1_cell,x2_cell,y2_cell = bbox
        x1 = px + x1_cell; y1 = py + y1_cell; x2 = px + x2_cell; y2 = py + y2_cell
        full_boxes.append((x1,y1,x2,y2))
        placed_labels.append(slot_idx)
    return canvas, full_boxes

mapping = {}
count = 0
attempts = 0
while count < TOTAL_IMAGES:
    attempts += 1
    k = rand.randint(MIN_ITEMS, MAX_ITEMS)
    chosen = rand.sample(CLASSES_FOLDER, k)
    prepared = []
    failed = False
    for c in chosen:
        lst = class_images.get(c, [])
        if not lst:
            failed = True
            break
        p = rand.choice(lst)
        res = load_fit_cell(p)
        if res is None:
            failed = True
            break
        prepared.append(res)
    if failed:
        if attempts > TOTAL_IMAGES * 20:
            raise RuntimeError("Too many failures selecting raw images; check raw folders.")
        continue

    # assign slots: for 2 items use slots 0 and 2 (TL, BL). For 3 items use 0,1,2 (TL,TR,BL)
    if k == 2:
        target_slots = [0,2]
    else:
        target_slots = [0,1,2]

    cells_grid = {}
    for idx, slot in enumerate(target_slots):
        cells_grid[slot] = prepared[idx]

    canvas, full_boxes = place_cells_special(cells_grid)
    out_name = f"img{count+1:03d}.jpg"
    out_path = os.path.join(COMBINED_DIR, out_name)
    cv2.imwrite(out_path, canvas)

    # write YOLO .txt
    h, w = canvas.shape[:2]
    txt_path = os.path.join(ANNOT_DIR, out_name.replace(".jpg",".txt"))
    with open(txt_path, "w") as f:
        for cls_label, (x1,y1,x2,y2) in zip(chosen, full_boxes):
            cx = ((x1+x2)/2.0)/w
            cy = ((y1+y2)/2.0)/h
            bw = (x2-x1)/float(w)
            bh = (y2-y1)/float(h)
            cls_id = CLASSES_FOLDER.index(cls_label)
            f.write(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")

    mapping[out_name] = [{"class": c, "bbox":[int(x1),int(y1),int(x2),int(y2)]}
                         for c,(x1,y1,x2,y2) in zip(chosen, full_boxes)]

    count += 1

with open(MAPPING_JSON, "w") as j:
    json.dump(mapping, j, indent=2)

print("Done: created", count, "combined images in", COMBINED_DIR)
print("YOLO txts in", ANNOT_DIR)
print("mapping saved to", MAPPING_JSON)
