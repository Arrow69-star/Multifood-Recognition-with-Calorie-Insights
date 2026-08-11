def estimate_portion(bbox: dict, image_width: int, image_height: int) -> dict:
    """
    Estimate portion size based on bounding box area ratio.
    
    Args:
        bbox: {"x1": int, "y1": int, "x2": int, "y2": int}
        image_width: int
        image_height: int
    
    Returns:
        {"size": "Small"|"Medium"|"Large", "multiplier": float}
    """
    bbox_area = (bbox["x2"] - bbox["x1"]) * (bbox["y2"] - bbox["y1"])
    image_area = image_width * image_height
    ratio = bbox_area / image_area if image_area > 0 else 0

    if ratio < 0.04:
        return {"size": "Small", "multiplier": 0.7}
    elif ratio < 0.12:
        return {"size": "Medium", "multiplier": 1.0}
    else:
        return {"size": "Large", "multiplier": 1.3}
