from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from pathlib import Path
from datetime import datetime
import json

from .services.ai_service import model_status, train_demo_model, predict_demo
from .services.carbon_service import calculate_carbon
from .services.uncertainty_service import confidence_class
from .services.validation_service import priority_points
from .services.report_service import build_report
from .services.gee_service import gee_status

app = FastAPI(
    title="Blue Carbon MRV API",
    version="1.0.0",
    description="AI-assisted mangrove monitoring, carbon estimation, uncertainty and field validation."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CarbonRequest(BaseModel):
    changed_area_ha: float = Field(ge=0)
    carbon_factor_tco2e_per_ha: float = Field(default=150.0, gt=0)
    lower_factor: float = Field(default=100.0, gt=0)
    upper_factor: float = Field(default=220.0, gt=0)

class ValidationRequest(BaseModel):
    points: List[dict]

@app.get("/")
def root():
    return {"system": "Blue Carbon MRV", "status": "running", "time": datetime.utcnow().isoformat()}

@app.get("/api/health")
def health():
    return {
        "backend": "ok",
        "ai_model": model_status(),
        "gee": gee_status(),
        "database": "SQLite-ready"
    }

@app.get("/api/layers/{year}")
def layers(year: int):
    # Demo GeoJSON structure. Replace geometries with GEE/raster-derived outputs.
    return {
        "year": year,
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"class": "mangrove", "confidence": 0.93},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[74.70,13.00],[74.76,13.00],[74.76,13.06],[74.70,13.06],[74.70,13.00]]]
                }
            },
            {
                "type": "Feature",
                "properties": {"class": "mangrove", "confidence": 0.81},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[74.78,12.97],[74.84,12.97],[74.84,13.02],[74.78,13.02],[74.78,12.97]]]
                }
            }
        ]
    }

@app.get("/api/change")
def change():
    return {
        "baseline_year": 2021,
        "monitoring_year": 2025,
        "potential_loss_ha": 32.0,
        "potential_gain_ha": 11.0,
        "stable_ha": 385.0,
        "confidence": {"high": 0.62, "medium": 0.27, "low": 0.11}
    }

@app.post("/api/carbon")
def carbon(req: CarbonRequest):
    return calculate_carbon(
        req.changed_area_ha,
        req.carbon_factor_tco2e_per_ha,
        req.lower_factor,
        req.upper_factor
    )

@app.get("/api/uncertainty")
def uncertainty():
    return {
        "legend": [
            {"label": "High confidence", "min": 0.80, "max": 1.0},
            {"label": "Medium confidence", "min": 0.50, "max": 0.80},
            {"label": "Low confidence", "min": 0.0, "max": 0.50}
        ],
        "summary": "Confidence is derived from model prediction probability in this prototype."
    }

@app.get("/api/validation-points")
def validation():
    pts = priority_points()
    return {"count": len(pts), "points": pts}

@app.post("/api/model/train-demo")
def train():
    return train_demo_model()

@app.post("/api/model/predict")
def predict(features: List[float]):
    if len(features) != 7:
        raise HTTPException(400, "Expected 7 features: B2, B3, B4, B8, NDVI, VV, VH")
    return predict_demo(features)

@app.get("/api/evidence")
def evidence():
    return {
        "ledger": [
            {"item": "Satellite", "value": "Sentinel-1 / Sentinel-2", "status": "planned"},
            {"item": "Baseline", "value": "2021", "status": "configured"},
            {"item": "Monitoring", "value": "2025", "status": "configured"},
            {"item": "AI", "value": "Random Forest", "status": "configured"},
            {"item": "Resolution", "value": "30 m final carbon calculations", "status": "configured"},
            {"item": "Carbon pools", "value": "Above-ground biomass + soil carbon to 1 m", "status": "configured"},
            {"item": "Audit", "value": "Source, model version, probability, area, formula and assumptions", "status": "configured"},
        ]
    }

@app.get("/api/report")
def report():
    path = build_report()
    return {"report": str(path), "message": "Report generated on the server."}
