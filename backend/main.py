from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from typing import Optional
from .schemas import TelemetryIn, ControlIn, ExperimentIn
from .database import init_db, save_telemetry, latest_telemetry, save_control, list_controls, create_experiment, list_experiments
from .services.analysis import analyze_reading
from .services.recommendations import recommendations_for
from .services.device import device_status, set_pump

app = FastAPI(
    title="Organ-on-Chip Backend API",
    description="Prototype backend for telemetry, AI-assisted analysis, experiments and fluid-control commands.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to your frontend URL before deployment.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"project": "Organ-on-Chip System", "api": "running", "docs": "/docs"}

@app.get("/api/health")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.get("/api/device/status")
def get_device_status():
    return device_status()

@app.post("/api/telemetry")
def ingest_telemetry(payload: TelemetryIn):
    record = save_telemetry(payload.model_dump())
    analysis = analyze_reading(payload.model_dump())
    return {"message": "Telemetry received", "reading": record, "analysis": analysis}

@app.get("/api/telemetry/latest")
def get_latest_telemetry():
    result = latest_telemetry()
    if not result:
        raise HTTPException(status_code=404, detail="No telemetry has been recorded yet")
    return result

@app.get("/api/dashboard")
def dashboard():
    latest = latest_telemetry()
    if not latest:
        return {"status": "waiting_for_data", "latest": None, "analysis": None, "recommendations": []}
    analysis = analyze_reading(latest)
    return {
        "status": "online",
        "latest": latest,
        "analysis": analysis,
        "recommendations": recommendations_for(analysis)
    }

@app.post("/api/ai/analyze")
def ai_analyze(payload: TelemetryIn):
    data = payload.model_dump()
    result = analyze_reading(data)
    return {"analysis_type": "prototype_rule_based", "result": result,
            "recommendations": recommendations_for(result)}

@app.post("/api/control/pump")
def control_pump(payload: ControlIn):
    # Safe prototype default: simulated device only. No GPIO output is activated.
    result = set_pump(payload.action, payload.duration_seconds)
    saved = save_control(result)
    return {"command": saved, "device": device_status()}

@app.get("/api/control/history")
def control_history(limit: int = 20):
    return {"items": list_controls(max(1, min(limit, 100)))}

@app.post("/api/experiments")
def new_experiment(payload: ExperimentIn):
    return create_experiment(payload.model_dump())

@app.get("/api/experiments")
def experiments(limit: int = 50):
    return {"items": list_experiments(max(1, min(limit, 200)))}
