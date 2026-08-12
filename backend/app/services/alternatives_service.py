"""
FoodVision Smart Food Alternatives & Healthy Swap Engine
Suggests healthier, lower-calorie, or higher-protein swaps for detected foods
along with exact numerical calorie/macro deltas and rationale.
"""

from typing import List, Dict, Any

FOOD_SWAP_DATABASE = {
    "bread_slice": {
        "swap_name": "Whole Wheat / Seeded Bread",
        "icon": "🍞",
        "calorie_delta": -15,
        "protein_delta": +1.5,
        "fiber_delta": +2.0,
        "reason": "Swapping refined white bread for whole wheat adds double the fiber and slows glucose absorption."
    },
    "roti": {
        "swap_name": "Multigrain / Oats Roti",
        "icon": "🫓",
        "calorie_delta": -20,
        "protein_delta": +2.0,
        "fiber_delta": +2.5,
        "reason": "Multigrain flour provides a lower Glycemic Index (GI) and keeps you full longer."
    },
    "drink": {
        "swap_name": "Sparkling Water with Lemon or Green Tea",
        "icon": "🍋",
        "calorie_delta": -45,
        "protein_delta": 0,
        "fiber_delta": 0,
        "reason": "Eliminates 100% of liquid added sugars while boosting hydration."
    },
    "pizza_slice": {
        "swap_name": "Thin-Crust Cauliflower Crust Pizza",
        "icon": "🍕",
        "calorie_delta": -90,
        "protein_delta": +3.0,
        "fiber_delta": +3.0,
        "reason": "Cuts refined carbs by 50% while delivering a full serving of vegetables."
    },
    "rice": {
        "swap_name": "Brown Rice or Cauliflower Rice",
        "icon": "🍚",
        "calorie_delta": -70,
        "protein_delta": +1.0,
        "fiber_delta": +3.5,
        "reason": "Cauliflower rice drops total carbohydrates dramatically while adding micronutrients."
    },
    "pulao": {
        "swap_name": "Quinoa Pulao or Vegetable Brown Rice Pulao",
        "icon": "🍛",
        "calorie_delta": -50,
        "protein_delta": +4.0,
        "fiber_delta": +3.0,
        "reason": "Quinoa is a complete protein source containing all 9 essential amino acids."
    }
}

class AlternativesEngine:
    def suggest_swaps(self, per_instance: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        suggestions = []
        seen_classes = set()
        
        for inst in per_instance:
            cls_name = inst.get("class_name")
            if not cls_name or cls_name in seen_classes:
                continue
                
            swap = FOOD_SWAP_DATABASE.get(cls_name)
            if swap:
                seen_classes.add(cls_name)
                suggestions.append({
                    "original_food": inst.get("food_name", cls_name.title()),
                    "swap_name": swap["swap_name"],
                    "icon": swap["icon"],
                    "calorie_savings": abs(swap["calorie_delta"]) if swap["calorie_delta"] < 0 else 0,
                    "protein_gain_g": swap["protein_delta"],
                    "fiber_gain_g": swap["fiber_delta"],
                    "reason": swap["reason"]
                })
                
        return suggestions

alternatives_engine = AlternativesEngine()
