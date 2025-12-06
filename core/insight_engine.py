"""Insight engine placeholder. Combines data + model outputs + simple heuristics to form insights."""


def generate_insight(data_slice, forecast=None):
    """Return a short human-readable insight string (placeholder)."""
    insight = "No insight - implement logic to analyze data and forecasts."
    if forecast is not None:
        insight = "Forecast available: compare historic vs predicted and generate explanation."
    return insight
