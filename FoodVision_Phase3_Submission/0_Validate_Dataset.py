"""
=============================================================================
FoodVision Phase 3 — Step 0: Dataset Integrity Validation
=============================================================================
Purpose : Verify that the dataset is correctly structured before training.
Checks  :
  1. Every image has a matching .txt label file (and vice-versa).
  2. All class IDs inside labels are within [0, nc-1].
  3. Bounding-box coordinates are normalised (0–1).
  4. No image filename appears in BOTH Train and Test sets.
  5. Summary statistics (images per split, annotations per class).
=============================================================================
"""

import os
import sys
import yaml
from collections import Counter, defaultdict

# ── Configuration ──────────────────────────────────────────────────────────
DATA_YAML = r"D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\data.yaml"
# ───────────────────────────────────────────────────────────────────────────


def load_data_yaml(path):
    """Load and return parsed data.yaml contents."""
    with open(path, "r") as f:
        data = yaml.safe_load(f)
    return data


def get_image_label_dirs(data):
    """Return absolute paths for image and label directories per split."""
    root = data["path"]
    splits = {}
    for split_key in ("train", "val", "test"):
        if split_key in data and data[split_key]:
            img_dir = os.path.join(root, data[split_key])
            lbl_dir = img_dir.replace("images", "labels")
            splits[split_key] = {"images": img_dir, "labels": lbl_dir}
    return splits


def list_basenames(directory, extensions):
    """Return set of basenames (no ext) for files with given extensions."""
    names = set()
    if not os.path.isdir(directory):
        return names
    for f in os.listdir(directory):
        name, ext = os.path.splitext(f)
        if ext.lower() in extensions:
            names.add(name)
    return names


def validate_labels(label_dir, basenames, nc, class_names):
    """
    Validate every label file:
      - class IDs in [0, nc-1]
      - 5 values per line (cls x y w h)
      - coords in [0, 1]
    Returns (errors_list, class_counter).
    """
    errors = []
    class_counter = Counter()
    for name in sorted(basenames):
        fpath = os.path.join(label_dir, name + ".txt")
        if not os.path.isfile(fpath):
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) != 5:
                    errors.append(f"  {name}.txt:{line_no} — expected 5 values, got {len(parts)}")
                    continue
                try:
                    cls_id = int(parts[0])
                    coords = [float(v) for v in parts[1:]]
                except ValueError:
                    errors.append(f"  {name}.txt:{line_no} — non-numeric values")
                    continue
                if cls_id < 0 or cls_id >= nc:
                    errors.append(f"  {name}.txt:{line_no} — class {cls_id} out of range [0, {nc-1}]")
                for i, v in enumerate(coords):
                    if v < 0.0 or v > 1.0:
                        errors.append(f"  {name}.txt:{line_no} — coord[{i}]={v:.4f} out of [0,1]")
                class_counter[cls_id] += 1
    return errors, class_counter


def main():
    print("=" * 70)
    print("  FoodVision — Dataset Integrity Validation")
    print("=" * 70)

    # ── Load YAML ──────────────────────────────────────────────────────
    if not os.path.isfile(DATA_YAML):
        print(f"\n❌ FATAL: data.yaml not found at\n   {DATA_YAML}")
        sys.exit(1)

    data = load_data_yaml(DATA_YAML)
    nc = data.get("nc", 0)
    class_names = data.get("names", {})
    print(f"\n📄 data.yaml loaded  —  {nc} classes defined")
    for cid, cname in sorted(class_names.items()):
        print(f"   {cid}: {cname}")

    splits = get_image_label_dirs(data)
    all_ok = True
    all_image_basenames = {}  # split -> set of basenames

    # ── Per-split checks ───────────────────────────────────────────────
    for split, dirs in splits.items():
        print(f"\n{'─' * 70}")
        print(f"  Split: {split.upper()}")
        print(f"{'─' * 70}")
        img_dir = dirs["images"]
        lbl_dir = dirs["labels"]

        # 1. Check directories exist
        if not os.path.isdir(img_dir):
            print(f"  ❌ Image directory missing: {img_dir}")
            all_ok = False
            continue
        if not os.path.isdir(lbl_dir):
            print(f"  ❌ Label directory missing: {lbl_dir}")
            all_ok = False
            continue

        img_names = list_basenames(img_dir, {".jpg", ".jpeg", ".png", ".bmp", ".webp"})
        lbl_names = list_basenames(lbl_dir, {".txt"})
        all_image_basenames[split] = img_names

        print(f"  Images : {len(img_names)}")
        print(f"  Labels : {len(lbl_names)}")

        # 2. Missing labels / orphan labels
        missing_labels = img_names - lbl_names
        orphan_labels = lbl_names - img_names
        if missing_labels:
            print(f"  ⚠️  {len(missing_labels)} images WITHOUT labels:")
            for m in sorted(missing_labels)[:10]:
                print(f"      {m}")
            if len(missing_labels) > 10:
                print(f"      ... and {len(missing_labels)-10} more")
            all_ok = False
        else:
            print("  ✅ Every image has a matching label file")

        if orphan_labels:
            print(f"  ⚠️  {len(orphan_labels)} labels WITHOUT images (orphans)")
            all_ok = False
        else:
            print("  ✅ No orphan label files")

        # 3. Validate label contents
        matched = img_names & lbl_names
        errors, class_counts = validate_labels(lbl_dir, matched, nc, class_names)
        if errors:
            print(f"  ❌ {len(errors)} label-format errors:")
            for e in errors[:15]:
                print(f"    {e}")
            if len(errors) > 15:
                print(f"    ... and {len(errors)-15} more")
            all_ok = False
        else:
            print("  ✅ All label values are valid")

        # 4. Per-class distribution
        total_annots = sum(class_counts.values())
        print(f"\n  📊 Annotation distribution ({total_annots} total annotations):")
        for cid in range(nc):
            cname = class_names.get(cid, f"class_{cid}")
            count = class_counts.get(cid, 0)
            bar = "█" * max(1, int(count / max(total_annots, 1) * 40))
            print(f"    {cid:2d} {cname:<15s} {count:5d}  {bar}")

    # ── Cross-split overlap check ──────────────────────────────────────
    print(f"\n{'─' * 70}")
    print("  Cross-Split Overlap Check")
    print(f"{'─' * 70}")
    train_names = all_image_basenames.get("train", set())
    test_names = all_image_basenames.get("test", set()) | all_image_basenames.get("val", set())
    overlap = train_names & test_names
    if overlap:
        print(f"  ❌ {len(overlap)} images appear in BOTH train AND test/val!")
        for o in sorted(overlap)[:10]:
            print(f"      {o}")
        all_ok = False
    else:
        print("  ✅ No overlap between Train and Test/Val sets")

    # ── Final verdict ──────────────────────────────────────────────────
    print(f"\n{'=' * 70}")
    if all_ok:
        print("  ✅  ALL CHECKS PASSED — Dataset is ready for training!")
    else:
        print("  ⚠️  SOME ISSUES FOUND — Review warnings above before training.")
    print(f"{'=' * 70}\n")


if __name__ == "__main__":
    main()
