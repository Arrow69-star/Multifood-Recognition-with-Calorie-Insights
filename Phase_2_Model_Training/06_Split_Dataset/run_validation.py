from ultralytics import YOLO
import os
import glob

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT: os.chdir(ROOT)

# 1. Find the latest 'best.pt' file automatically
# This looks inside runs/detect/*/weights/best.pt
models = glob.glob("runs/detect/*/weights/best.pt")

if not models:
    print("❌ Error: Could not find any 'best.pt' file in runs/detect/")
    print("Please check if you deleted the train folder.")
    exit()

# Sort by newest, so we get the latest training
latest_model_path = max(models, key=os.path.getctime)
print(f"✅ Found latest model: {latest_model_path}")

# 2. Load the model
model = YOLO(latest_model_path)

# 3. Run Validation
print("🚀 Starting Validation on Test Set...")
metrics = model.val(data="data.yaml", split="test", name="Phase3_Evaluation")

print("\n✅ Validation Complete!")
print(f"Results saved to: {metrics.save_dir}")