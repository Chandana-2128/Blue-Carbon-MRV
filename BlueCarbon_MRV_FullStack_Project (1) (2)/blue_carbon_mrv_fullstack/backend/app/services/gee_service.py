import os

def gee_status():
    configured = bool(os.getenv("GEE_PROJECT"))
    return {
        "provider": "Google Earth Engine",
        "configured": configured,
        "message": "Configure GEE_PROJECT and authentication before production processing."
    }

def get_sentinel_data(aoi, start_date, end_date):
    # Integration boundary for Earth Engine.
    # Add ee.Initialize() and collection filtering here after authentication.
    raise NotImplementedError("GEE adapter is intentionally separated from the demo pipeline.")
