"""Simulated fluid-control device.

Safe prototype default: nothing is wired to real hardware. The pump state below
exists only so the API and dashboard have something realistic to talk to.
"""

_state = {"pump": "OFF"}


def device_status():
    return {
        "device": "simulated-organ-on-chip",
        "pump": _state["pump"],
        "note": "Simulated device; no GPIO or hardware output is activated.",
    }


def set_pump(action, duration_seconds):
    """Record a pump command and return the result row payload."""
    _state["pump"] = action
    return {
        "action": action,
        "duration_seconds": duration_seconds,
        "mode": "simulated",
    }
