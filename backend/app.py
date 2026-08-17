"""
Railway Track Health Monitoring - Backend API
FastAPI application for sensor data and anomaly detection
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from anomaly_detector import TrackAnomalyDetector
from sensor_calibration import SensorCalibrator

app = FastAPI(
    title="Railway Track Health Monitor API",
    description="Real-time track health monitoring and anomaly detection",
    version="1.0.0"
)

# Initialize components
calibrator = SensorCalibrator()
detector = TrackAnomalyDetector(contamination=0.05)

# Dummy training data for demo
import numpy as np
np.random.seed(42)
training_data = np.random.normal(loc=[2.0, 400, 30], scale=[0.3, 50, 5], size=(100, 3))
detector.train(training_data)

class SensorData(BaseModel):
    track_id: str
    raw_vibration: float
    raw_strain: float
    temperature: float

class HealthResponse(BaseModel):
    track_id: str
    calibrated_vibration: float
    calibrated_strain: float
    temperature: float
    health_status: List[str]
    anomaly_result: Optional[dict] = None

@app.get("/")
def root():
    return {
        "message": "Railway Track Health Monitoring System",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "services": ["sensor", "ml-detector"]}

@app.post("/api/v1/track-health", response_model=HealthResponse)
def check_track_health(data: SensorData):
    try:
        # Calibrate sensor readings
        cal_vib = calibrator.calibrate_vibration(data.raw_vibration, data.temperature)
        cal_strain = calibrator.calibrate_strain(data.raw_strain, data.temperature)
        
        # Check basic health thresholds
        from sensor_calibration import check_track_health
        health_status = check_track_health(cal_vib, cal_strain, data.temperature)
        
        # AI anomaly detection
        sensor_features = [cal_vib, cal_strain, data.temperature]
        anomaly_result = detector.predict(sensor_features)
        
        return HealthResponse(
            track_id=data.track_id,
            calibrated_vibration=round(cal_vib, 4),
            calibrated_strain=round(cal_strain, 4),
            temperature=data.temperature,
            health_status=health_status,
            anomaly_result=anomaly_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)