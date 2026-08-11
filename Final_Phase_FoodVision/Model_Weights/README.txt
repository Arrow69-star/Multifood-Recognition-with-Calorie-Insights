FoodVision Model Weights Directory

This folder contains the trained model weights for the FoodVision project.

1. `best.pt`
   This is the best weights file from the initial training (Phase 2), trained for 50 epochs.

2. `fine_tuned_best.pt`
   This is the best weights file from the fine-tuning stage (Phase 3), where the model was trained for an additional 80 epochs with adjusted hyperparameters.
   This is the primary model used in the final web application because of its significantly better performance (98.2% mAP@50).
