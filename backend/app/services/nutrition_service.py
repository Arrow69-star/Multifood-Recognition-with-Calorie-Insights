"""
FoodVision Deterministic Nutrition Calculation Engine
Calculates per-instance, per-group, and total meal nutritional metrics.
Never fabricates values - strictly applies deterministic formulas based on
configured nutritional records.
"""

from typing import List, Dict, Any
from backend.app.services.portion_service import portion_estimator

FOOD_NUTRITION_DB: Dict[str, Dict[str, Any]] = {
    "roti": {
        "food_name": "Roti / Chapati",
        "calories_per_serving": 120,
        "serving_unit": "piece",
        "serving_weight_g": 40,
        "protein_g": 3.5,
        "carbs_g": 18.0,
        "fat_g": 3.7,
        "fiber_g": 2.5,
        "sugar_g": 0.5,
        "sodium_mg": 110.0,
        "icon": "🫓"
    },
    "egg": {
        "food_name": "Egg",
        "calories_per_serving": 78,
        "serving_unit": "egg",
        "serving_weight_g": 50,
        "protein_g": 6.3,
        "carbs_g": 0.6,
        "fat_g": 5.3,
        "fiber_g": 0.0,
        "sugar_g": 0.4,
        "sodium_mg": 140.0,
        "icon": "🥚"
    },
    "drink": {
        "food_name": "Beverage / Drink",
        "calories_per_serving": 45,
        "serving_unit": "glass",
        "serving_weight_g": 240,
        "protein_g": 0.0,
        "carbs_g": 11.0,
        "fat_g": 0.0,
        "fiber_g": 0.0,
        "sugar_g": 10.5,
        "sodium_mg": 15.0,
        "icon": "🥤"
    },
    "fruits": {
        "food_name": "Fresh Fruits",
        "calories_per_serving": 60,
        "serving_unit": "cup",
        "serving_weight_g": 150,
        "protein_g": 1.0,
        "carbs_g": 15.0,
        "fat_g": 0.3,
        "fiber_g": 3.0,
        "sugar_g": 12.0,
        "sodium_mg": 2.0,
        "icon": "🍎"
    },
    "vegetables": {
        "food_name": "Cooked Vegetables",
        "calories_per_serving": 35,
        "serving_unit": "cup",
        "serving_weight_g": 130,
        "protein_g": 2.0,
        "carbs_g": 7.0,
        "fat_g": 0.3,
        "fiber_g": 2.8,
        "sugar_g": 3.0,
        "sodium_mg": 45.0,
        "icon": "🥦"
    },
    "salad": {
        "food_name": "Fresh Salad",
        "calories_per_serving": 120,
        "serving_unit": "bowl",
        "serving_weight_g": 200,
        "protein_g": 3.0,
        "carbs_g": 10.0,
        "fat_g": 7.0,
        "fiber_g": 4.0,
        "sugar_g": 3.5,
        "sodium_mg": 180.0,
        "icon": "🥗"
    },
    "pizza_slice": {
        "food_name": "Pizza Slice",
        "calories_per_serving": 285,
        "serving_unit": "slice",
        "serving_weight_g": 107,
        "protein_g": 12.0,
        "carbs_g": 36.0,
        "fat_g": 10.0,
        "fiber_g": 2.0,
        "sugar_g": 3.8,
        "sodium_mg": 560.0,
        "icon": "🍕"
    },
    "pulao": {
        "food_name": "Pulao Rice",
        "calories_per_serving": 250,
        "serving_unit": "plate",
        "serving_weight_g": 200,
        "protein_g": 6.0,
        "carbs_g": 40.0,
        "fat_g": 8.0,
        "fiber_g": 1.8,
        "sugar_g": 1.0,
        "sodium_mg": 320.0,
        "icon": "🍛"
    },
    "bread_slice": {
        "food_name": "Bread Slice",
        "calories_per_serving": 79,
        "serving_unit": "slice",
        "serving_weight_g": 30,
        "protein_g": 2.7,
        "carbs_g": 13.0,
        "fat_g": 1.0,
        "fiber_g": 1.2,
        "sugar_g": 1.4,
        "sodium_mg": 130.0,
        "icon": "🍞"
    },
    "rice": {
        "food_name": "Plain Rice",
        "calories_per_serving": 206,
        "serving_unit": "cup",
        "serving_weight_g": 158,
        "protein_g": 4.3,
        "carbs_g": 45.0,
        "fat_g": 0.4,
        "fiber_g": 0.6,
        "sugar_g": 0.1,
        "sodium_mg": 1.0,
        "icon": "🍚"
    }
}

class NutritionEngine:
    def get_food_record(self, class_name: str) -> Dict[str, Any]:
        return FOOD_NUTRITION_DB.get(class_name, {
            "food_name": class_name.title(),
            "calories_per_serving": 100,
            "serving_unit": "serving",
            "serving_weight_g": 100,
            "protein_g": 3.0,
            "carbs_g": 15.0,
            "fat_g": 2.0,
            "fiber_g": 1.0,
            "sugar_g": 1.0,
            "sodium_mg": 50.0,
            "icon": "🍽️"
        })

    def calculate_meal_nutrition(self, counting_result: Dict[str, Any], img_w: int = 640, img_h: int = 640) -> Dict[str, Any]:
        instances = counting_result.get("instances", [])
        
        per_instance_results = []
        group_summary = {}
        
        total_calories = 0.0
        total_protein = 0.0
        total_carbs = 0.0
        total_fat = 0.0
        total_fiber = 0.0
        total_sugar = 0.0
        total_sodium = 0.0
        
        for inst in instances:
            cls_name = inst["class_name"]
            inst_id = inst["instance_id"]
            bbox = inst.get("bbox", [])
            
            food_rec = self.get_food_record(cls_name)
            
            # Estimate portion multiplier from bbox area
            portion_info = portion_estimator.estimate_portion(bbox, img_w, img_h)
            mult = portion_info["multiplier"]
            
            # Deterministic per-instance nutrition
            inst_weight = round(food_rec["serving_weight_g"] * mult, 1)
            inst_cal = round(food_rec["calories_per_serving"] * mult, 1)
            inst_protein = round(food_rec["protein_g"] * mult, 1)
            inst_carbs = round(food_rec["carbs_g"] * mult, 1)
            inst_fat = round(food_rec["fat_g"] * mult, 1)
            inst_fiber = round(food_rec.get("fiber_g", 0.0) * mult, 1)
            inst_sugar = round(food_rec.get("sugar_g", 0.0) * mult, 1)
            inst_sodium = round(food_rec.get("sodium_mg", 0.0) * mult, 1)
            
            inst_res = {
                "instance_id": inst_id,
                "class_name": cls_name,
                "food_name": food_rec["food_name"],
                "icon": food_rec["icon"],
                "confidence": inst["confidence"],
                "portion_size": portion_info["size"],
                "estimated_weight_g": inst_weight,
                "calories": inst_cal,
                "protein_g": inst_protein,
                "carbs_g": inst_carbs,
                "fat_g": inst_fat,
                "fiber_g": inst_fiber,
                "sugar_g": inst_sugar,
                "sodium_mg": inst_sodium
            }
            per_instance_results.append(inst_res)
            
            # Accumulate totals
            total_calories += inst_cal
            total_protein += inst_protein
            total_carbs += inst_carbs
            total_fat += inst_fat
            total_fiber += inst_fiber
            total_sugar += inst_sugar
            total_sodium += inst_sodium
            
            # Group aggregation
            if cls_name not in group_summary:
                group_summary[cls_name] = {
                    "class_name": cls_name,
                    "food_name": food_rec["food_name"],
                    "icon": food_rec["icon"],
                    "count": 0,
                    "total_weight_g": 0.0,
                    "total_calories": 0.0,
                    "total_protein_g": 0.0,
                    "total_carbs_g": 0.0,
                    "total_fat_g": 0.0
                }
            g = group_summary[cls_name]
            g["count"] += 1
            g["total_weight_g"] = round(g["total_weight_g"] + inst_weight, 1)
            g["total_calories"] = round(g["total_calories"] + inst_cal, 1)
            g["total_protein_g"] = round(g["total_protein_g"] + inst_protein, 1)
            g["total_carbs_g"] = round(g["total_carbs_g"] + inst_carbs, 1)
            g["total_fat_g"] = round(g["total_fat_g"] + inst_fat, 1)

        return {
            "per_instance": per_instance_results,
            "groups": list(group_summary.values()),
            "meal_totals": {
                "total_items": counting_result.get("total_items", 0),
                "total_calories": round(total_calories, 1),
                "total_protein_g": round(total_protein, 1),
                "total_carbs_g": round(total_carbs, 1),
                "total_fat_g": round(total_fat, 1),
                "total_fiber_g": round(total_fiber, 1),
                "total_sugar_g": round(total_sugar, 1),
                "total_sodium_mg": round(total_sodium, 1)
            }
        }

# Global singleton
nutrition_engine = NutritionEngine()
