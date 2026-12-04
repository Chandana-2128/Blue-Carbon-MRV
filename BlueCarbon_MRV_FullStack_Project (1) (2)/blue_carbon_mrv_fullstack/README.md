# Blue Carbon MRV — Full-Stack AI Prototype

AI-Assisted Blue Carbon MRV for Mangroves.

## Architecture
React + Leaflet frontend
        |
        | REST API
        v
FastAPI backend
        |
        +-- AI: Random Forest
        +-- Change detection
        +-- Carbon calculation
        +-- Uncertainty engine
        +-- Validation-point ranking
        +-- Evidence ledger
        |
        +-- Google Earth Engine adapter (optional, credentials required)

## Quick start

### Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API: http://localhost:8000
Docs: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown by npm.

The frontend defaults to the FastAPI API at http://localhost:8000.

## AI training
The included `/api/model/train-demo` endpoint trains a Random Forest on a small synthetic demonstration dataset so the entire pipeline can be tested without satellite credentials.

For real mangrove classification, replace the demo training data with Sentinel-1/Sentinel-2 features and field/GMW labels.

## Google Earth Engine
The backend includes an adapter boundary for GEE. To use real Earth Engine processing, configure authentication/project settings and implement the project-specific collection/query in `app/services/gee_service.py`. Do not put service-account keys into GitHub.

## Important
Map polygons and demo carbon values in this starter are illustrative. They are not certified carbon accounting results and must be replaced by actual processed satellite data and documented carbon assumptions before scientific reporting.
