def analyze_reading(data):
    """Transparent prototype rules; not a clinically or biologically validated AI model."""
    flags = []
    temp = data["temperature_c"]
    ph = data["ph"]
    flow = data.get("flow_ml_min")
    oxygen = data.get("dissolved_oxygen_mg_l")
    pressure = data.get("pressure_kpa")

    if not 35.0 <= temp <= 38.0:
        flags.append({"parameter":"temperature_c","level":"warning","message":"Temperature is outside the configurable 35–38 °C prototype band."})
    if not 7.0 <= ph <= 7.6:
        flags.append({"parameter":"ph","level":"warning","message":"pH is outside the configurable 7.0–7.6 prototype band."})
    if flow is not None and flow <= 0:
        flags.append({"parameter":"flow_ml_min","level":"critical","message":"No flow reported; inspect tubing, pump and sensor."})
    if oxygen is not None and oxygen < 4:
        flags.append({"parameter":"dissolved_oxygen_mg_l","level":"warning","message":"Dissolved oxygen is below the configurable prototype threshold."})
    if pressure is not None and pressure > 50:
        flags.append({"parameter":"pressure_kpa","level":"warning","message":"Pressure is above the configurable prototype threshold."})

    level = "normal"
    if any(x["level"] == "critical" for x in flags):
        level = "critical"
    elif flags:
        level = "warning"

    return {
        "status": level,
        "flag_count": len(flags),
        "flags": flags,
        "summary": "Review flagged readings." if flags else "No configured threshold violations detected.",
        "model_note": "Rule-based baseline only; validate thresholds with your supervisor and experimental protocol."
    }
