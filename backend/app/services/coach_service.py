"""
FoodVision AI Nutrition Coach Agent
Receives verified deterministic nutrition calculations, meal health score,
and user health goals to provide personalized, motivational, actionable coaching advice.
Never fabricates numerical facts - interprets verified platform calculations.
"""

from typing import Dict, Any, List, Optional

class CoachAgent:
    def generate_coaching_advice(
        self,
        meal_totals: Dict[str, Any],
        per_instance: List[Dict[str, Any]],
        score_data: Dict[str, Any],
        user_health: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        
        cals = meal_totals.get("total_calories", 0)
        protein = meal_totals.get("total_protein_g", 0)
        carbs = meal_totals.get("total_carbs_g", 0)
        fat = meal_totals.get("total_fat_g", 0)
        score = score_data.get("score", 70)
        grade = score_data.get("grade", "B")
        
        goal = "maintenance"
        target_cals = 2000
        if user_health and "target_calories_kcal" in user_health:
            target_cals = user_health["target_calories_kcal"]
            goal = user_health.get("profile", {}).get("goal", "maintenance")
            
        pct_of_daily = round((cals / target_cals) * 100, 1) if target_cals > 0 else 0
        
        # Build tailored headline
        if score >= 85:
            headline = "🌟 Excellent Meal Choice!"
        elif score >= 70:
            headline = "👍 Good Balanced Meal"
        elif score >= 50:
            headline = "⚖️ Moderate Balance Meal"
        else:
            headline = "🎯 Room for Improvement"
            
        # Build goal-specific coaching summary
        goal_advice = []
        if goal in ["weight_loss", "fat_loss"]:
            goal_advice.append(f"This meal is {cals} kcal ({pct_of_daily}% of your daily {target_cals} kcal weight loss target).")
            if protein >= 20:
                goal_advice.append("Great job prioritizing high protein! High protein preserves lean muscle while in a calorie deficit.")
            else:
                goal_advice.append("Tip: Boosting protein in your next meal will help prevent hunger cravings later today.")
        elif goal in ["muscle_gain", "weight_gain"]:
            goal_advice.append(f"This meal provides {cals} kcal and {protein}g protein toward your muscle gain target.")
            if protein >= 25:
                goal_advice.append("Solid protein intake for muscle protein synthesis (MPS).")
        else:
            goal_advice.append(f"This meal accounts for {pct_of_daily}% of your standard daily calorie intake.")
            
        # Specific food notes
        food_names = [inst.get("food_name", "") for inst in per_instance]
        food_summary = ", ".join(food_names)
        
        return {
            "headline": headline,
            "meal_score": score,
            "meal_grade": grade,
            "coaching_summary": " ".join(goal_advice),
            "key_takeaways": score_data.get("reasons", []),
            "detected_foods_summary": f"Detected: {food_summary}",
            "disclaimer": "FoodVision AI Coach provides lifestyle guidance. Consult a registered dietitian for clinical medical therapy."
        }

coach_agent = CoachAgent()
