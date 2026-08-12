"""
FoodVision Health Engine
Calculates BMI, BMR (Mifflin-St Jeor), TDEE, Ideal Body Weight, and Target Macros.
Fully deterministic and individually testable.
"""

from typing import Dict, Any, Optional

class HealthEngine:
    ACTIVITY_MULTIPLIERS = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9
    }

    def calculate_bmi(self, weight_kg: float, height_cm: float) -> Dict[str, Any]:
        if height_cm <= 0 or weight_kg <= 0:
            raise ValueError("Height and weight must be positive numbers.")
            
        height_m = height_cm / 100.0
        bmi = round(weight_kg / (height_m ** 2), 2)
        
        if bmi < 18.5:
            category = "Underweight"
            color = "#3b82f6"
        elif 18.5 <= bmi < 25.0:
            category = "Normal Weight"
            color = "#10b981"
        elif 25.0 <= bmi < 30.0:
            category = "Overweight"
            color = "#f59e0b"
        else:
            category = "Obese"
            color = "#ef4444"
            
        return {
            "bmi": bmi,
            "category": category,
            "color_code": color,
            "height_cm": height_cm,
            "weight_kg": weight_kg
        }

    def calculate_bmr(self, weight_kg: float, height_cm: float, age_years: int, gender: str) -> float:
        gender = gender.lower()
        if gender not in ["male", "female"]:
            gender = "male"
            
        base_bmr = (10.0 * weight_kg) + (6.25 * height_cm) - (5.0 * age_years)
        if gender == "male":
            bmr = base_bmr + 5.0
        else:
            bmr = base_bmr - 161.0
            
        return round(bmr, 1)

    def calculate_tdee(self, bmr: float, activity_level: str = "moderate") -> float:
        multiplier = self.ACTIVITY_MULTIPLIERS.get(activity_level.lower(), 1.55)
        return round(bmr * multiplier, 1)

    def calculate_ideal_weight_range(self, height_cm: float) -> Dict[str, float]:
        height_m = height_cm / 100.0
        min_weight = round(18.5 * (height_m ** 2), 1)
        max_weight = round(24.9 * (height_m ** 2), 1)
        return {
            "min_ideal_kg": min_weight,
            "max_ideal_kg": max_weight
        }

    def calculate_full_profile(
        self,
        weight_kg: float,
        height_cm: float,
        age_years: int,
        gender: str,
        activity_level: str = "moderate",
        goal: str = "maintenance"
    ) -> Dict[str, Any]:
        bmi_data = self.calculate_bmi(weight_kg, height_cm)
        bmr = self.calculate_bmr(weight_kg, height_cm, age_years, gender)
        tdee = self.calculate_tdee(bmr, activity_level)
        ideal_range = self.calculate_ideal_weight_range(height_cm)
        
        goal_key = goal.lower()
        if goal_key in ["weight_loss", "fat_loss"]:
            target_calories = round(tdee - 500.0, 1)
        elif goal_key in ["muscle_gain", "weight_gain"]:
            target_calories = round(tdee + 300.0, 1)
        else:
            target_calories = tdee
            
        # Target macros (Protein 30%, Carbs 40%, Fat 30%)
        protein_g = round((target_calories * 0.30) / 4.0, 1)
        carbs_g = round((target_calories * 0.40) / 4.0, 1)
        fat_g = round((target_calories * 0.30) / 9.0, 1)
        
        return {
            "bmi": bmi_data,
            "bmr_kcal": bmr,
            "tdee_kcal": tdee,
            "target_calories_kcal": target_calories,
            "ideal_weight": ideal_range,
            "target_macros": {
                "protein_g": protein_g,
                "carbs_g": carbs_g,
                "fat_g": fat_g
            },
            "profile": {
                "age": age_years,
                "gender": gender,
                "activity_level": activity_level,
                "goal": goal
            }
        }

health_engine = HealthEngine()
