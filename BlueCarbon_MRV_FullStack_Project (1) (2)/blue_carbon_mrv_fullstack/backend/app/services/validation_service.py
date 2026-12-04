def priority_points():
    return [
        {
            "id": 1, "lat": 13.0341, "lon": 74.7312,
            "predicted_class": "mangrove", "confidence": 0.43,
            "reason": "Low confidence + possible change"
        },
        {
            "id": 2, "lat": 13.0174, "lon": 74.8128,
            "predicted_class": "non-mangrove", "confidence": 0.48,
            "reason": "Class boundary + model uncertainty"
        },
        {
            "id": 3, "lat": 12.9912, "lon": 74.7914,
            "predicted_class": "mangrove", "confidence": 0.57,
            "reason": "Change hotspot requiring field check"
        }
    ]
