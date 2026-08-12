"""
Unit Test for FoodVision Taxonomy & Entity Mapping Service
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.services.taxonomy_service import taxonomy_service

def test_taxonomy_service():
    print("Testing Taxonomy & Entity Mapping Service...")
    
    # 1. Test default mapping (roti -> roti_chapati)
    res_default = taxonomy_service.resolve_visual_class("roti")
    print(f"Roti Default Mapping: {res_default['visual_class']} -> {res_default['nutrition_entity_key']} ({res_default['category']})")
    assert res_default['nutrition_entity_key'] == "roti_chapati"
    assert res_default['resolved_via'] == "default_mapping"
    
    # 2. Test regional alias resolution (bread_slice with alias 'toast')
    res_alias = taxonomy_service.resolve_visual_class("bread_slice", regional_alias="toast")
    print(f"Bread Slice Toast Alias Mapping: -> {res_alias['nutrition_entity_key']} ({res_alias['resolved_via']})")
    assert res_alias['nutrition_entity_key'] == "white_bread_slice"
    assert res_alias['resolved_via'] == "regional_alias"
    
    # 3. Test list supported visual classes
    classes = taxonomy_service.get_supported_visual_classes()
    print(f"Supported Visual Classes ({len(classes)}): {classes}")
    assert "roti" in classes
    assert "bread_slice" in classes
    
    print("\nTAXONOMY SERVICE TEST PASSED! [OK]")

if __name__ == "__main__":
    test_taxonomy_service()
