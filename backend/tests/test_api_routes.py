"""
Unit & Integration Test for FoodVision REST API Endpoints (v1)
Verifies API contracts for Web Dashboard & Mobile Applications.
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.main import app

client = TestClient(app)

def test_api_routes():
    print("Testing REST API Endpoints (v1) for Web & Mobile Applications...")
    
    # 1. Test system health
    resp_health = client.get("/api/health")
    assert resp_health.status_code == 200
    assert resp_health.json()["status"] == "online"
    print("  [GET /api/health] -> PASSED [OK]")
    
    # 2. Test taxonomy list
    resp_tax = client.get("/api/v1/taxonomy")
    assert resp_tax.status_code == 200
    assert "roti" in resp_tax.json()["supported_visual_classes"]
    print("  [GET /api/v1/taxonomy] -> PASSED [OK]")
    
    # 3. Test taxonomy resolve
    resp_res = client.get("/api/v1/taxonomy/resolve?visual_class=roti&alias=chapati")
    assert resp_res.status_code == 200
    assert resp_res.json()["resolved"]["nutrition_entity_key"] == "roti_chapati"
    print("  [GET /api/v1/taxonomy/resolve] -> PASSED [OK]")
    
    # 4. Test health calculation POST
    health_payload = {
        "weight_kg": 75.0,
        "height_cm": 175.0,
        "age_years": 25,
        "gender": "male",
        "activity_level": "moderate",
        "goal": "weight_loss"
    }
    resp_hcalc = client.post("/api/v1/health/calculate", json=health_payload)
    assert resp_hcalc.status_code == 200
    res_data = resp_hcalc.json()["health"]
    assert res_data["bmi"]["bmi"] == 24.49
    assert res_data["bmr_kcal"] == 1723.8
    assert res_data["tdee_kcal"] == 2671.9
    print("  [POST /api/v1/health/calculate] -> PASSED [OK]")
    
    print("\nALL API ROUTES INTEGRATION TESTS PASSED! [OK]")

if __name__ == "__main__":
    test_api_routes()
