"""Operator-facing recommendations derived from analysis flags."""

_ACTIONS = {
    "temperature_c": "Check the incubator setpoint and re-take the reading after 10 minutes.",
    "ph": "Verify buffer preparation and recalibrate the pH probe.",
    "flow_ml_min": "Prime the tubing and confirm the pump is running before continuing the run.",
    "dissolved_oxygen_mg_l": "Increase the oxygen setpoint or shorten the perfusion loop.",
    "pressure_kpa": "Inspect the chip outlet for occlusion and reduce the pump rate.",
}


def recommendations_for(analysis):
    """Map each analysis flag to a concrete operator action."""
    recs = [_ACTIONS.get(flag["parameter"], "Review the flagged parameter and repeat the measurement.") for flag in analysis.get("flags", [])]
    if analysis.get("status") == "normal":
        recs.append("Readings are inside the configured prototype bands; continue the run.")
    return recs
