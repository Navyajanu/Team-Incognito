"""Prototype rule-based analysis of organ-on-chip telemetry.

This is deliberately transparent rule logic, not a validated AI/clinical model.
Adjust the threshold bands with your supervisor and experimental protocol.
"""

TEMP_MIN_C, TEMP_MAX_C = 35.0, 38.0
PH_MIN, PH_MAX = 7.0, 7.6
DO_MIN_MG_L = 4.0
PRESSURE_MAX_KPA = 50.0


def analyze_reading(data):
    """Return flags for any reading outside the configured prototype bands."""
    flags = []

    temp = data["temperature_c"]
    ph = data["ph"]
    flow = data.get("flow_ml_min")
    oxygen = data.get("dissolved_oxygen_mg_l")
    pressure = data.get("pressure_kpa")

    if not TEMP_MIN_C <= temp <= TEMP_MAX_C:
        flags.append({
            "parameter": "temperature_c",
            "level": "warning",
            "message": "Temperature is outside the configurable 35-38 C prototype band.",
        })
    if not PH_MIN <= ph <= PH_MAX:
        flags.append({
            "parameter": "ph",
            "level": "warning",
            "message": "pH is outside the configurable 7.0-7.6 prototype band.",
        })
    if flow is not None and flow <= 0:
        flags.append({
            "parameter": "flow_ml_min",
            "level": "critical",
            "message": "No flow reported; inspect tubing, pump and sensor.",
        })
    if oxygen is not None and oxygen < DO_MIN_MG_L:
        flags.append({
            "parameter": "dissolved_oxygen_mg_l",
            "level": "warning",
            "message": "Dissolved oxygen is below the configurable prototype threshold.",
        })
    if pressure is not None and pressure > PRESSURE_MAX_KPA:
        flags.append({
            "parameter": "pressure_kpa",
            "level": "warning",
            "message": "Pressure is above the configurable prototype threshold.",
        })

    level = "normal"
    if any(flag["level"] == "critical" for flag in flags):
        level = "critical"
    elif flags:
        level = "warning"

    return {
        "status": level,
        "flag_count": len(flags),
        "flags": flags,
        "summary": "Review flagged readings." if flags else "No configured threshold violations detected.",
        "model_note": "Rule-based baseline only; validate thresholds with your supervisor and experimental protocol.",
    }
