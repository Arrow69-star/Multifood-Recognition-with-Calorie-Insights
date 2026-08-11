"""
=============================================================================
FoodVision Phase 3 — Step 2: Model Evaluation & Performance Analysis
=============================================================================
Purpose : Evaluate the trained YOLOv8 model on the Test Set.
Outputs :
  • results/metrics_summary.txt      — Precision, Recall, F1, mAP values
  • results/evaluation_plots/        — Confusion matrix, PR curves, F1 curve
  • results/predictions/             — Test images with bounding-box overlays
=============================================================================
"""

import os
import sys
import glob
import shutil
import yaml
from ultralytics import YOLO

# ── Configuration ──────────────────────────────────────────────────────────
DATA_YAML      = r"D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\data.yaml"
PROJECT_DIR    = r"D:\Multifood Project\FoodVision_Phase3_Submission"
WEIGHTS_DIR    = os.path.join(PROJECT_DIR, "weights")
BEST_MODEL     = os.path.join(WEIGHTS_DIR, "best.pt")
RESULTS_DIR    = os.path.join(PROJECT_DIR, "results")
EVAL_PLOTS_DIR = os.path.join(RESULTS_DIR, "evaluation_plots")
PREDICTIONS_DIR = os.path.join(RESULTS_DIR, "predictions")

# Test images directory (derived from data.yaml)
TEST_IMAGES_DIR = r"D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\Test_Set\images"
# ───────────────────────────────────────────────────────────────────────────


def load_class_names():
    """Load class names from data.yaml."""
    with open(DATA_YAML, "r") as f:
        data = yaml.safe_load(f)
    return data.get("names", {})


def evaluate_model():
    """Run full evaluation pipeline."""

    print("=" * 70)
    print("  FoodVision — Model Evaluation (Step 2)")
    print("=" * 70)

    # ── Verify model exists ────────────────────────────────────────────
    if not os.path.isfile(BEST_MODEL):
        print(f"\n❌ FATAL: best.pt not found at:\n   {BEST_MODEL}")
        print("   Run 1_Model_Training.py first.")
        sys.exit(1)

    class_names = load_class_names()
    model = YOLO(BEST_MODEL)

    # ══════════════════════════════════════════════════════════════════
    #  PART 1: Validation Metrics
    # ══════════════════════════════════════════════════════════════════
    print("\n📊 Running model.val() on the Test Set...")
    metrics = model.val(
        data=DATA_YAML,
        split="test",
        project=RESULTS_DIR,
        name="val_results",
        exist_ok=True,
        plots=True,       # Generates confusion_matrix, PR curve, F1 curve, etc.
        verbose=True,
    )

    # ── Extract & compute metrics ──────────────────────────────────────
    precision = metrics.box.mp        # Mean precision
    recall    = metrics.box.mr        # Mean recall
    map50     = metrics.box.map50     # mAP @ IoU 0.50
    map50_95  = metrics.box.map       # mAP @ IoU 0.50:0.95

    # F1 computed manually (avoids relying on attribute that may not exist)
    if (precision + recall) > 0:
        f1 = 2 * precision * recall / (precision + recall)
    else:
        f1 = 0.0

    # ── Save metrics summary ───────────────────────────────────────────
    os.makedirs(RESULTS_DIR, exist_ok=True)
    summary_path = os.path.join(RESULTS_DIR, "metrics_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("  FoodVision — Evaluation Metrics Summary\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"  Precision (mean)   : {precision:.4f}\n")
        f.write(f"  Recall (mean)      : {recall:.4f}\n")
        f.write(f"  F1-Score (mean)    : {f1:.4f}\n")
        f.write(f"  mAP@50             : {map50:.4f}\n")
        f.write(f"  mAP@50-95          : {map50_95:.4f}\n")
        f.write("\n" + "-" * 60 + "\n")
        f.write("  Per-Class Performance\n")
        f.write("-" * 60 + "\n")
        f.write(f"  {'Class':<20s} {'Precision':>10s} {'Recall':>10s} {'mAP@50':>10s}\n")
        f.write(f"  {'─'*20} {'─'*10} {'─'*10} {'─'*10}\n")

        # Per-class metrics (Ultralytics stores them as arrays)
        try:
            per_class_p = metrics.box.p       # per-class precision array
            per_class_r = metrics.box.r       # per-class recall array
            per_class_ap50 = metrics.box.ap50 # per-class AP@50 array
            for i in range(len(per_class_p)):
                cname = class_names.get(i, f"class_{i}")
                f.write(f"  {cname:<20s} {per_class_p[i]:>10.4f} {per_class_r[i]:>10.4f} {per_class_ap50[i]:>10.4f}\n")
        except Exception as e:
            f.write(f"  (Per-class data not available: {e})\n")

        f.write("\n" + "=" * 60 + "\n")

    print(f"\n✅ Metrics saved to: {summary_path}")
    print(f"   Precision : {precision:.4f}")
    print(f"   Recall    : {recall:.4f}")
    print(f"   F1-Score  : {f1:.4f}")
    print(f"   mAP@50    : {map50:.4f}")
    print(f"   mAP@50-95 : {map50_95:.4f}")

    # ── Copy evaluation plots ──────────────────────────────────────────
    os.makedirs(EVAL_PLOTS_DIR, exist_ok=True)
    val_results_dir = os.path.join(RESULTS_DIR, "val_results")
    if os.path.isdir(val_results_dir):
        for plot_file in glob.glob(os.path.join(val_results_dir, "*.png")):
            shutil.copy2(plot_file, EVAL_PLOTS_DIR)
        print(f"   📊 Evaluation plots copied to: {EVAL_PLOTS_DIR}")

    # ══════════════════════════════════════════════════════════════════
    #  PART 2: Visual Predictions on Test Images
    # ══════════════════════════════════════════════════════════════════
    print(f"\n🖼️  Running inference on test images...")

    if not os.path.isdir(TEST_IMAGES_DIR):
        print(f"   ⚠️  Test images directory not found: {TEST_IMAGES_DIR}")
        return

    pred_results = model.predict(
        source=TEST_IMAGES_DIR,
        conf=0.25,              # Confidence threshold
        iou=0.45,               # NMS IoU threshold
        save=True,              # Save annotated images
        project=RESULTS_DIR,
        name="predictions",
        exist_ok=True,
        max_det=20,             # Max detections per image
        line_width=2,           # Bounding box line width
        show_labels=True,       # Show class names
        show_conf=True,         # Show confidence scores
    )

    print(f"   ✅ Predictions saved to: {os.path.join(RESULTS_DIR, 'predictions')}")

    # ── Final summary ──────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  ✅  Evaluation Complete!")
    print(f"  📄 Metrics         : {summary_path}")
    print(f"  📊 Plots           : {EVAL_PLOTS_DIR}")
    print(f"  🖼️  Predictions     : {os.path.join(RESULTS_DIR, 'predictions')}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    evaluate_model()
