"""
FoodVision Global AI Backend Application Entry Point
FastAPI server serving REST APIs (v1) for Web Dashboard & Mobile Applications (Flutter/React Native).
"""

import sys
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.app.api.v1 import api_v1_router

app = FastAPI(
    title="FoodVision Global AI Platform API",
    description="Multi-food recognition, instance counting, portion estimation, deterministic nutrition, BMI/health engine, and taxonomy platform.",
    version="2.0.0"
)

# Enable CORS for Web, Mobile App (Flutter/React Native), and Local Dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API v1 Router
app.include_router(api_v1_router)

# Mount Static Uploads and Web Dashboard
UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

WEB_APP_DIR = Path(__file__).resolve().parent.parent.parent / "Final_Phase_FoodVision" / "FoodVision_App" / "static"
if WEB_APP_DIR.exists():
    app.mount("/static", StaticFiles(directory=WEB_APP_DIR), name="static")

    @app.get("/")
    async def serve_web_dashboard():
        return FileResponse(WEB_APP_DIR / "index.html")

@app.get("/api/health")
async def system_health():
    return {
        "status": "online",
        "service": "FoodVision Global AI Platform",
        "version": "2.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
