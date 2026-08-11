"""
=============================================================================
FoodVision Phase 3 — Step 3: Fine-Tuning & Before/After Comparison
=============================================================================
Purpose : Fine-tune the trained YOLOv8 model with adjusted hyperparameters
          and produce an automated comparison of metrics.
Changes from initial training:
  • Learning rate     : 0.01 → 0.005 (halved for finer updates)
  • Final LR factor   : default → 0.01 (lower final LR)
  • Epochs            : 50 → 80 (more training time)
  • Augmentations     : Enhanced (rotation, flip, HSV, mosaic, scale)
Outputs :
  • runs/fine_tune/            — Fine-tuned training logs & weights
  • results/comparison_report.txt   — Before vs After metrics table
  • results/comparison_chart.png    — Bar chart of metric improvements
=============================================================================
"""

import os
import sys
import shutil
import csv
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
from ultralytics import YOLO

# ── Configuration ──────────────────────────────────────────────────────────
DATA_YAML       = r"D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\data.yaml"
PROJECT_DIR     = r"D:\Multifood Project\FoodVision_Phase3_Submission"
RUNS_DIR        = os.path.join(PROJECT_DIR, "runs")
WEIGHTS_DIR     = os.path.join(PROJECT_DIR, "weights")
RESULTS_DIR     = os.path.join(PROJECT_DIR, "results")

# Model from initial training
INITIAL_BEST    = os.path.join(WEIGHTS_DIR, "best.pt")

# Fine-tuning hyperparameters
FT_EPOCHS       = 80
FT_BATCH        = 16
FT_IMGSZ        = 640
FT_LR0          = 0.005     # Halved from default 0.01
FT_LRF          = 0.01      # Lower final learning rate
FT_RUN_NAME     = "fine_tune"
# ───────────────────────────────────────────────────────────────────────────


def get_metrics(model, data_yaml):
    """Run validation and return a dict of key metrics."""
    metrics = model.val(data=data_yaml, split="test", verbose=False)
    p = metrics.box.mp
    r = metrics.box.mr
    f1 = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
    return {
        "Precision":  round(p, 4),
        "Recall":     round(r, 4),
        "F1-Score":   round(f1, 4),
        "mAP@50":     round(metrics.box.map50, 4),
        "mAP@50-95":  round(metrics.box.map, 4),
    }


def generate_comparison_chart(before, after, save_path):
    """Create a grouped bar chart comparing before/after metrics."""
    labels = list(before.keys())
    before_vals = [before[k] for k in labels]
    after_vals  = [after[k] for k in labels]

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    bars1 = ax.bar([i - width/2 for i in x], before_vals, width,
                   label="Before (Initial Training)", color="#FF6B6B", edgecolor="white")
    bars2 = ax.bar([i + width/2 for i in x], after_vals, width,
                   label="After (Fine-Tuned)", color="#4ECDC4", edgecolor="white")

    # Add value labels on bars
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                f"{bar.get_height():.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_ylabel("Score", fontsize=12)
    ax.set_title("FoodVision — Fine-Tuning Comparison", fontsize=14, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
    print(f"   📊 Comparison chart saved to: {save_path}")


def fine_tune():
    """Fine-tune the model and compare results."""

    print("=" * 70)
    print("  FoodVision — Fine-Tuning & Comparison (Step 3)")
    print("=" * 70)

    # ── Verify initial model exists ────────────────────────────────────
    if not os.path.isfile(INITIAL_BEST):
        print(f"\n❌ FATAL: best.pt not found at:\n   {INITIAL_BEST}")
        print("   Run 1_Model_Training.py first.")
        sys.exit(1)

    # ── BEFORE metrics ─────────────────────────────────────────────────
    print("\n📊 Evaluating BEFORE fine-tuning metrics...")
    model_before = YOLO(INITIAL_BEST)
    before_metrics = get_metrics(model_before, DATA_YAML)
    print("   Before metrics:")
    for k, v in before_metrics.items():
        print(f"     {k:<15s}: {v}")

    # ── Fine-tune ──────────────────────────────────────────────────────
    ft_weights_dir = os.path.join(RUNS_DIR, FT_RUN_NAME, "weights")
    ft_best = os.path.join(ft_weights_dir, "best.pt")

    if os.path.exists(ft_best):
        print(f"\nℹ️  Existing fine-tuned model found at {ft_best}")
        print("   Skipping training phase and proceeding to comparison...")
        model_ft = YOLO(ft_best)
    else:
        print(f"\n🔧 Starting fine-tuning...")
        print(f"   Epochs       : {FT_EPOCHS}")
        print(f"   Batch Size   : {FT_BATCH}")
        print(f"   Image Size   : {FT_IMGSZ}x{FT_IMGSZ}")
        print(f"   Learning Rate: {FT_LR0} (initial) → {FT_LR0 * FT_LRF} (final)")
        print(f"   Augmentations: rotation=10°, fliplr=0.5, flipud=0.1, mosaic=1.0, scale=0.5")
        print()

        model_ft = YOLO(INITIAL_BEST)
        results = model_ft.train(
            data=DATA_YAML,
            epochs=FT_EPOCHS,
            imgsz=FT_IMGSZ,
            batch=FT_BATCH,
            lr0=FT_LR0,
            lrf=FT_LRF,
            project=RUNS_DIR,
            name=FT_RUN_NAME,
            exist_ok=True,
            plots=True,
            save=True,
            patience=25,
            cos_lr=True,
            # ── Enhanced Augmentations ──
            mosaic=1.0,         # Mosaic augmentation probability
            fliplr=0.5,         # Horizontal flip probability
            flipud=0.1,         # Vertical flip probability
            degrees=10.0,       # Rotation range (±10°)
            scale=0.5,          # Scale augmentation factor
            hsv_h=0.015,        # HSV-Hue augmentation
            hsv_s=0.7,          # HSV-Saturation augmentation
            hsv_v=0.4,          # HSV-Value augmentation
        )

    # ── Copy fine-tuned weights ────────────────────────────────────────
    for wt_file in ("best.pt", "last.pt"):
        src = os.path.join(ft_weights_dir, wt_file)
        dst = os.path.join(WEIGHTS_DIR, f"fine_tuned_{wt_file}")
        if os.path.isfile(src):
            shutil.copy2(src, dst)
            print(f"   ✅ Copied {wt_file} → {dst}")

    # ── AFTER metrics ──────────────────────────────────────────────────
    print("\n📊 Evaluating AFTER fine-tuning metrics...")
    ft_best = os.path.join(ft_weights_dir, "best.pt")
    if os.path.isfile(ft_best):
        model_after = YOLO(ft_best)
    else:
        model_after = model_ft  # Fallback
    after_metrics = get_metrics(model_after, DATA_YAML)
    print("   After metrics:")
    for k, v in after_metrics.items():
        print(f"     {k:<15s}: {v}")

    # ══════════════════════════════════════════════════════════════════
    #  Comparison Report
    # ══════════════════════════════════════════════════════════════════
    os.makedirs(RESULTS_DIR, exist_ok=True)
    report_path = os.path.join(RESULTS_DIR, "comparison_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("=" * 65 + "\n")
        f.write("  FoodVision — Fine-Tuning Comparison Report\n")
        f.write("=" * 65 + "\n\n")
        f.write("  Initial Training Config:\n")
        f.write("    Epochs=50, LR=auto, ImgSz=640, Augmentation=default\n\n")
        f.write("  Fine-Tuning Config:\n")
        f.write(f"    Epochs={FT_EPOCHS}, LR0={FT_LR0}, LRF={FT_LRF}, ImgSz={FT_IMGSZ}\n")
        f.write("    Augmentation: mosaic=1.0, fliplr=0.5, flipud=0.1,\n")
        f.write("                  degrees=10, scale=0.5, hsv_h=0.015\n\n")
        f.write("-" * 65 + "\n")
        f.write(f"  {'Metric':<15s} {'Before':>10s} {'After':>10s} {'Change':>10s} {'Status':>10s}\n")
        f.write("-" * 65 + "\n")
        for key in before_metrics:
            b = before_metrics[key]
            a = after_metrics[key]
            diff = a - b
            status = "✅ Better" if diff > 0 else ("⚠️ Worse" if diff < 0 else "➖ Same")
            f.write(f"  {key:<15s} {b:>10.4f} {a:>10.4f} {diff:>+10.4f} {status:>10s}\n")
        f.write("-" * 65 + "\n\n")

        # Overall assessment
        map_improved = after_metrics["mAP@50"] >= before_metrics["mAP@50"]
        if map_improved:
            f.write("  🎯 CONCLUSION: Fine-tuning IMPROVED model performance.\n")
            f.write(f"     mAP@50 improved by {after_metrics['mAP@50'] - before_metrics['mAP@50']:+.4f}\n")
        else:
            f.write("  ℹ️  CONCLUSION: Fine-tuning did not significantly improve mAP@50.\n")
            f.write("     This can happen when the initial training already converged well.\n")
            f.write("     The model may still show improvements in per-class accuracy\n")
            f.write("     or bounding-box tightness. Check the per-class results.\n")
        f.write("\n" + "=" * 65 + "\n")

    print(f"\n✅ Comparison report saved to: {report_path}")

    # ── Comparison bar chart ───────────────────────────────────────────
    chart_path = os.path.join(RESULTS_DIR, "comparison_chart.png")
    generate_comparison_chart(before_metrics, after_metrics, chart_path)

    # ── Final summary ──────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  ✅  Fine-Tuning Complete!")
    print(f"  📄 Report : {report_path}")
    print(f"  📊 Chart  : {chart_path}")
    print(f"  📂 Weights: {WEIGHTS_DIR}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    fine_tune()
