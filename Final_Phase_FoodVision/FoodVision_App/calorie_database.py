CALORIE_DATABASE = {
    "roti": {
        "calories_per_serving": 120,
        "serving_size": "1 piece (40g)",
        "protein_g": 3.5,
        "carbs_g": 18,
        "fat_g": 3.7,
        "icon": "🫓"
    },
    "egg": {
        "calories_per_serving": 78,
        "serving_size": "1 large egg (50g)",
        "protein_g": 6.3,
        "carbs_g": 0.6,
        "fat_g": 5.3,
        "icon": "🥚"
    },
    "drink": {
        "calories_per_serving": 45,
        "serving_size": "1 glass (240ml)",
        "protein_g": 0,
        "carbs_g": 11,
        "fat_g": 0,
        "icon": "🥤"
    },
    "fruits": {
        "calories_per_serving": 60,
        "serving_size": "1 cup (150g)",
        "protein_g": 1,
        "carbs_g": 15,
        "fat_g": 0.3,
        "icon": "🍎"
    },
    "vegetables": {
        "calories_per_serving": 35,
        "serving_size": "1 cup (130g)",
        "protein_g": 2,
        "carbs_g": 7,
        "fat_g": 0.3,
        "icon": "🥦"
    },
    "salad": {
        "calories_per_serving": 120,
        "serving_size": "1 bowl (200g)",
        "protein_g": 3,
        "carbs_g": 10,
        "fat_g": 7,
        "icon": "🥗"
    },
    "pizza_slice": {
        "calories_per_serving": 285,
        "serving_size": "1 slice (107g)",
        "protein_g": 12,
        "carbs_g": 36,
        "fat_g": 10,
        "icon": "🍕"
    },
    "pulao": {
        "calories_per_serving": 250,
        "serving_size": "1 plate (200g)",
        "protein_g": 6,
        "carbs_g": 40,
        "fat_g": 8,
        "icon": "🍛"
    },
    "bread_slice": {
        "calories_per_serving": 79,
        "serving_size": "1 slice (30g)",
        "protein_g": 2.7,
        "carbs_g": 13,
        "fat_g": 1,
        "icon": "🍞"
    },
    "rice": {
        "calories_per_serving": 206,
        "serving_size": "1 cup cooked (158g)",
        "protein_g": 4.3,
        "carbs_g": 45,
        "fat_g": 0.4,
        "icon": "🍚"
    }
}

def get_calorie_info(class_name: str) -> dict:
    """Return calorie info for a food class, or defaults if unknown."""
    return CALORIE_DATABASE.get(class_name, {
        "calories_per_serving": 100,
        "serving_size": "1 serving",
        "icon": "🍽️"
    })
