"""
FoodVision Taxonomy & Entity Mapping Service
Decouples visual YOLO detection classes from database nutrition entities.
Enables coarse visual classes (e.g. flatbread) to resolve into precise
nutrition entities (e.g. roti, chapati, naan) based on aliases, regional context, or user preferences.
"""

import os
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path

TAXONOMY_FILE = Path(__file__).resolve().parent.parent.parent.parent / "nutrition_db" / "taxonomy" / "food_taxonomy.yaml"

class TaxonomyService:
    def __init__(self, taxonomy_path: Path = TAXONOMY_FILE):
        self.taxonomy_path = taxonomy_path
        self.taxonomy_data = {}
        self.visual_mappings = {}
        self._load_taxonomy()

    def _load_taxonomy(self):
        if not self.taxonomy_path.exists():
            # Fallback inline defaults if file not present
            self.visual_mappings = {
                "roti": "roti_chapati",
                "egg": "egg_boiled",
                "drink": "beverage_generic",
                "fruits": "banana_raw",
                "vegetables": "vegetables_mixed_cooked",
                "salad": "salad_mixed_raw",
                "pizza_slice": "pizza_cheese",
                "pulao": "pulao_rice",
                "bread_slice": "white_bread_slice",
                "rice": "white_rice_cooked"
            }
            return

        with open(self.taxonomy_path, "r", encoding="utf-8") as f:
            self.taxonomy_data = yaml.safe_load(f) or {}

        self.visual_mappings = self.taxonomy_data.get("visual_class_mappings", {})

    def resolve_visual_class(self, visual_class_name: str, regional_alias: Optional[str] = None) -> Dict[str, Any]:
        """
        Maps a YOLO visual class to its target nutrition entity.
        If a regional alias is specified (e.g., chapati instead of roti), resolves the specific entity.
        """
        target_entity_key = self.visual_mappings.get(visual_class_name, visual_class_name)
        
        # Search taxonomy categories for entity details
        categories = self.taxonomy_data.get("categories", {})
        for cat_key, cat_data in categories.items():
            entities = cat_data.get("nutrition_entities", {})
            
            # Check if regional alias directly matches an entity or alias
            if regional_alias:
                alias_lower = regional_alias.lower()
                for ent_key, ent_val in entities.items():
                    aliases = [a.lower() for a in ent_val.get("aliases", [])]
                    if alias_lower == ent_key.lower() or alias_lower in aliases:
                        return {
                            "visual_class": visual_class_name,
                            "nutrition_entity_key": ent_key,
                            "category": cat_data.get("display_name"),
                            "entity_data": ent_val,
                            "resolved_via": "regional_alias"
                        }
            
            if target_entity_key in entities:
                return {
                    "visual_class": visual_class_name,
                    "nutrition_entity_key": target_entity_key,
                    "category": cat_data.get("display_name"),
                    "entity_data": entities[target_entity_key],
                    "resolved_via": "default_mapping"
                }

        # Fallback if not in taxonomy
        return {
            "visual_class": visual_class_name,
            "nutrition_entity_key": target_entity_key,
            "category": "General Foods",
            "entity_data": {},
            "resolved_via": "fallback"
        }

    def get_supported_visual_classes(self) -> List[str]:
        return list(self.visual_mappings.keys())

taxonomy_service = TaxonomyService()
