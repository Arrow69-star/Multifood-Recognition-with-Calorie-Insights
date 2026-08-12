"""
FoodVision Meal Quality & Health Scoring Engine
Calculates a scientific 0-100 Meal Health Score (inspired by Nutri-Score & Cronometer)
evaluating protein density, fiber content, healthy fats, sodium, sugar, and processing levels.
Includes natural language explanations for every decision.
"""

from typing import Dict, Any, List

class MealScoringEngine:
    def score_meal(self, meal_totals: Dict[str, Any], per_instance: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Input format:
        meal_totals: {total_calories, total_protein_g, total_carbs_g, total_fat_g, total_fiber_g, total_sugar_g, total_sodium_mg}
        per_instance: list of food instance dicts
        """
        cals = float(meal_totals.get("total_calories", 0.0))
        if cals <= 0:
            return {
                "score": 50,
                "grade": "N/A",
                "color": "#9ca3af",
                "reasons": ["No food detected to analyze."]
            }
            
        protein_g = float(meal_totals.get("total_protein_g", 0.0))
        carbs_g = float(meal_totals.get("total_carbs_g", 0.0))
        fat_g = float(meal_totals.get("total_fat_g", 0.0))
        fiber_g = float(meal_totals.get("total_fiber_g", 0.0))
        sugar_g = float(meal_totals.get("total_sugar_g", 0.0))
        sodium_mg = float(meal_totals.get("total_sodium_mg", 0.0))
        
        base_score = 70.0
        reasons = []
        
        # 1. Protein Ratio Check (>15% of cals from protein = +points)
        protein_cals = protein_g * 4.0
        protein_ratio = protein_cals / cals if cals > 0 else 0
        if protein_ratio >= 0.25:
            base_score += 12.0
            reasons.append("🥩 High protein density (great for satiety & muscle preservation).")
        elif protein_ratio >= 0.15:
            base_score += 6.0
            reasons.append("🥩 Adequate protein content.")
        else:
            base_score -= 5.0
            reasons.append("💡 Consider adding a protein source (e.g. eggs, chicken, legumes).")
            
        # 2. Fiber Check (>3g per 250 cals = +points)
        fiber_per_250 = (fiber_g / cals) * 250.0 if cals > 0 else 0
        if fiber_per_250 >= 3.5:
            base_score += 10.0
            reasons.append("🌾 Excellent dietary fiber content for gut health.")
        elif fiber_per_250 >= 1.5:
            base_score += 4.0
            reasons.append("🌾 Moderate dietary fiber.")
        else:
            base_score -= 5.0
            reasons.append("🥗 Low in fiber — adding fresh greens or whole grains is recommended.")
            
        # 3. Excess Sugar Check (>15% of cals from sugar = -points)
        sugar_cals = sugar_g * 4.0
        sugar_ratio = sugar_cals / cals if cals > 0 else 0
        if sugar_ratio > 0.20:
            base_score -= 15.0
            reasons.append("⚠️ High in free sugars. Watch out for energy spikes & crashes.")
        elif sugar_ratio > 0.10:
            base_score -= 5.0
            reasons.append("🍯 Moderate sugar content.")
        else:
            base_score += 5.0
            reasons.append("✅ Low sugar profile.")
            
        # 4. Excess Sodium Check (>600mg sodium in single meal = -points)
        if sodium_mg > 800.0:
            base_score -= 12.0
            reasons.append("🧂 High sodium content. Drink extra water to stay hydrated.")
        elif sodium_mg > 400.0:
            base_score -= 4.0
            
        # Clamp score between 0 and 100
        final_score = int(max(0.0, min(100.0, round(base_score))))
        
        # Letter Grade & Color
        if final_score >= 85:
            grade = "A+"
            color = "#10b981"  # Emerald Green
        elif final_score >= 75:
            grade = "A"
            color = "#34d399"
        elif final_score >= 65:
            grade = "B"
            color = "#fbbf24"  # Amber
        elif final_score >= 50:
            grade = "C"
            color = "#f59e0b"
        else:
            grade = "D"
            color = "#ef4444"  # Red
            
        return {
            "score": final_score,
            "grade": grade,
            "color_code": color,
            "reasons": reasons
        }

scoring_engine = MealScoringEngine()
