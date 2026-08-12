"""
Unit Test for FoodVision Health Engine
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.services.health_service import health_engine

def test_health_engine():
    print("Testing Health Engine...")
    
    # Sample male profile: 75 kg, 175 cm, 25 years, moderate activity, weight loss
    profile = health_engine.calculate_full_profile(
        weight_kg=75.0,
        height_cm=175.0,
        age_years=25,
        gender="male",
        activity_level="moderate",
        goal="weight_loss"
    )
    
    print(f"BMI: {profile['bmi']['bmi']} ({profile['bmi']['category']})")
    print(f"BMR: {profile['bmr_kcal']} kcal")
    print(f"TDEE: {profile['tdee_kcal']} kcal")
    print(f"Target Calories (Weight Loss): {profile['target_calories_kcal']} kcal")
    print(f"Ideal Weight Range: {profile['ideal_weight']['min_ideal_kg']} kg - {profile['ideal_weight']['max_ideal_kg']} kg")
    print(f"Target Macros: Protein {profile['target_macros']['protein_g']}g, Carbs {profile['target_macros']['carbs_g']}g, Fat {profile['target_macros']['fat_g']}g")
    
    assert profile['bmi']['bmi'] == 24.49, f"BMI mismatch: {profile['bmi']['bmi']}"
    assert profile['bmi']['category'] == "Normal Weight"
    assert profile['bmr_kcal'] == 1723.8, f"BMR mismatch: {profile['bmr_kcal']}"
    assert profile['tdee_kcal'] == 2671.9, f"TDEE mismatch: {profile['tdee_kcal']}"
    assert profile['target_calories_kcal'] == 2171.9, f"Target calories mismatch: {profile['target_calories_kcal']}"

    print("\nHEALTH ENGINE TEST PASSED! [OK]")

if __name__ == "__main__":
    test_health_engine()
