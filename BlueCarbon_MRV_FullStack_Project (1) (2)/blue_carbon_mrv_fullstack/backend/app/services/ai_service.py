from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib

MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "rf_demo.joblib"
_model = None

def _make_demo_data():
    rng = np.random.default_rng(7)
    X = rng.normal(size=(300, 7))
    # Synthetic relationship only for pipeline testing.
    score = 1.5*X[:,4] + 0.8*X[:,3] - 0.6*X[:,5] + 0.3*X[:,6]
    y = (score > 0.2).astype(int)
    return X, y

def train_demo_model():
    global _model
    X, y = _make_demo_data()
    _model = RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")
    _model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(_model, MODEL_PATH)
    return {"status": "trained", "samples": len(X), "model": "RandomForestClassifier"}

def _load():
    global _model
    if _model is None:
        if MODEL_PATH.exists():
            _model = joblib.load(MODEL_PATH)
        else:
            train_demo_model()
    return _model

def model_status():
    return {"name": "Random Forest", "ready": MODEL_PATH.exists() or _model is not None}

def predict_demo(features):
    model = _load()
    x = np.array(features, dtype=float).reshape(1, -1)
    pred = int(model.predict(x)[0])
    probs = model.predict_proba(x)[0]
    confidence = float(max(probs))
    return {
        "class": "mangrove" if pred == 1 else "non-mangrove",
        "probability": confidence,
        "confidence_class": (
            "high" if confidence >= 0.80 else
            "medium" if confidence >= 0.50 else "low"
        )
    }
