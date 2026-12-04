def confidence_class(probability: float):
    if probability >= 0.80:
        return "high"
    if probability >= 0.50:
        return "medium"
    return "low"
