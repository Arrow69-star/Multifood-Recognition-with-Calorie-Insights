# FoodVision Phase 3 — Prototyping Submission

---

## 📁 Folder Structure

```
FoodVision_Phase3_Submission/
├── 0_Validate_Dataset.py       # Step 0: Dataset integrity check
├── 1_Model_Training.py         # Step 1: Train YOLOv8 on food dataset
├── 2_Model_Evaluation.py       # Step 2: Evaluate model & generate outputs
├── 3_Fine_Tuning.py            # Step 3: Fine-tune & compare results
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── weights/                    # Model weights (populated after training)
│   ├── best.pt
│   ├── last.pt
│   ├── fine_tuned_best.pt
│   └── fine_tuned_last.pt
├── runs/                       # Training logs (populated after training)
│   ├── train_initial/
│   └── fine_tune/
└── results/                    # Evaluation outputs (populated after eval)
    ├── metrics_summary.txt
    ├── comparison_report.txt
    ├── comparison_chart.png
    ├── evaluation_plots/
    └── predictions/
```

---
 Setup & Execution

# Prerequisites
- Python 3.8+
- GPU with CUDA support (recommended)
- Dataset from Phase 2 at: `D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\`


---

# Dataset Info

| Property | Value |
|---|---|
| Source Path | `D:\Multifood Project\Phase_2_Model_Training\06_Split_Dataset\` |
| Config File | `data.yaml` |
| Train Images | 320 |
| Test Images  | ~80 |
| Classes | 10 (roti, egg, drink, fruits, vegetables, salad, pizza_slice, pulao, bread_slice, rice) |

---
