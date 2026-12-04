def calculate_carbon(area_ha, central_factor, lower_factor, upper_factor):
    central = area_ha * central_factor
    lower = area_ha * lower_factor
    upper = area_ha * upper_factor
    return {
        "changed_area_ha": area_ha,
        "central_tco2e": round(central, 2),
        "lower_tco2e": round(lower, 2),
        "upper_tco2e": round(upper, 2),
        "formula": "changed area (ha) × carbon factor (tCO2e/ha)",
        "note": "Replace factors with documented project/site assumptions."
    }
