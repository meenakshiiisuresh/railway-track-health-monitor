"""
Railway Track Sensor Calibration Module
"""

class SensorCalibrator:
    def __init__(self, baseline_temp=25.0):
        self.baseline_temp = baseline_temp
        self.drift_rate = 0.02

    def calibrate_vibration(self, raw_value, current_temp):
        temp_diff = current_temp - self.baseline_temp
        compensation = 1 + (self.drift_rate * temp_diff / 100)
        return raw_value / compensation

    def calibrate_strain(self, raw_value, current_temp):
        temp_diff = current_temp - self.baseline_temp
        compensation = 1 - (self.drift_rate * temp_diff / 100)
        return raw_value / compensation

def check_track_health(vibration, strain, temperature):
    alerts = []
    if vibration > 4.0:
        alerts.append("CRITICAL: High vibration detected")
    elif vibration > 2.5:
        alerts.append("WARNING: Elevated vibration")
    if strain > 800:
        alerts.append("CRITICAL: High strain detected")
    elif strain > 500:
        alerts.append("WARNING: High strain")
    if temperature > 65:
        alerts.append("WARNING: Track overheating")
    return alerts if alerts else ["Track health: NORMAL"]

if __name__ == "__main__":
    cal = SensorCalibrator()
    vib = cal.calibrate_vibration(4.2, 35.0)
    strain = cal.calibrate_strain(520, 35.0)
    print("Vibration:", vib)
    print("Strain:", strain)
    print(check_track_health(vib, strain, 35.0))