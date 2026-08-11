"""
=============================================================================
FoodVision Phase 3 — Step 1: Model Training
=============================================================================
Purpose : Train a YOLOv8 object-detection model on the FoodVision dataset.
Model   : YOLOv8n (nano) — lightweight, fast to train.
Output  :
  • Training logs + plots        → runs/train_initial/
  • Best & last model weights    → weights/best.pt, weights/last.pt
=============================================================================
"""

import os
import sys
import shutil
from ultralytics import YOLO

# ── Configuration ──────────────────────────────────────────────────────────
DATA_YAML    = r"D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\data.yaml"
PROJECT_DIR  = r"D:\Multifood Project\FoodVision_Phase3_Submission"
RUNS_DIR     = os.path.join(PROJECT_DIR, "runs")
WEIGHTS_DIR  = os.path.join(PROJECT_DIR, "weights")

# Training hyperparameters (adjust as needed)
EPOCHS       = 50        # Number of training epochs (start with 50)
BATCH_SIZE   = 16        # Batch size (8 / 16 / 32 depending on GPU memory)
IMG_SIZE     = 640       # Image size (YOLOv8 default)
MODEL_NAME   = "yolov8n.pt"  # Pre-trained model variant
RUN_NAME     = "train_initial"
# ───────────────────────────────────────────────────────────────────────────


def train_model():
    """Train YOLOv8 on the FoodVision dataset."""

    print("=" * 70)
    print("  FoodVision — Model Training (Step 1)")
    print("=" * 70)

    # ── Verify dataset ─────────────────────────────────────────────────
    if not os.path.isfile(DATA_YAML):
        print(f"\n❌ FATAL: data.yaml not found at:\n   {DATA_YAML}")
        print("   Please run 0_Validate_Dataset.py first.")
        sys.exit(1)

    # ── Load pre-trained model ─────────────────────────────────────────
    print(f"\n📦 Loading pre-trained model: {MODEL_NAME}")
    model = YOLO(MODEL_NAME)

    # ── Start training ─────────────────────────────────────────────────
    print(f"\n🚀 Starting training...")
    print(f"   Epochs     : {EPOCHS}")
    print(f"   Batch Size : {BATCH_SIZE}")
    print(f"   Image Size : {IMG_SIZE}x{IMG_SIZE}")
    print(f"   Data YAML  : {DATA_YAML}")
    print(f"   Output     : {os.path.join(RUNS_DIR, RUN_NAME)}")
    print()

    results = model.train(
        data=DATA_YAML,
        epochs=EPOCHS,
        imgsz=IMG_SIZE,
        batch=BATCH_SIZE,
        project=RUNS_DIR,
        name=RUN_NAME,
        exist_ok=True,
        pretrained=True,
        optimizer="auto",      # Let YOLO pick the best optimizer
        verbose=True,
        plots=True,            # Generate loss curves, PR curves, etc.
        save=True,             # Save checkpoints
        save_period=-1,        # Save only best and last (no intermediate)
        patience=20,           # Early stopping patience
        cos_lr=True,           # Cosine learning-rate scheduler
    )

    # ── Copy weights to submission folder ──────────────────────────────
    train_weights_dir = os.path.join(RUNS_DIR, RUN_NAME, "weights")
    os.makedirs(WEIGHTS_DIR, exist_ok=True)

    for wt_file in ("best.pt", "last.pt"):
        src = os.path.join(train_weights_dir, wt_file)
        dst = os.path.join(WEIGHTS_DIR, wt_file)
        if os.path.isfile(src):
            shutil.copy2(src, dst)
            print(f"   ✅ Copied {wt_file} → {dst}")
        else:
            print(f"   ⚠️  {wt_file} not found at {src}")

    # ── Print summary ──────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  ✅  Training Complete!")
    print(f"  📂 Results  : {os.path.join(RUNS_DIR, RUN_NAME)}")
    print(f"  📂 Weights  : {WEIGHTS_DIR}")
    print(f"  📊 Plots    : Check results.png, confusion_matrix.png in results dir")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    train_model()
