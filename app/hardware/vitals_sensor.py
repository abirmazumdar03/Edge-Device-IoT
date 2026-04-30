import random
import time
from app.hardware.base_sensor import BaseSensor
from app.config.settings import device_settings

class FakeVitalsSensor(BaseSensor):
    """
    Simulates a physical PPG sensor.
    Generates realistic data within the project's safety boundaries.
    """
    def read(self) -> dict:
        # Generate random values near the thresholds defined in settings.py
        # This allows you to test 'Alert' logic vs 'Normal' logic
        return {
            "heart_rate": random.randint(device_settings.MIN_HEART_RATE - 5, 
                                         device_settings.MAX_HEART_RATE + 20),
            "spo2": round(random.uniform(90.0, 100.0), 1)
        }

class RealVitalsSensor(BaseSensor):
    """
    The 'Plug' for your future hardware.
    Replace the pass with your I2C/SMBus logic once the sensor arrives.
    """
    def __init__(self):
        # Placeholder for I2C bus initialization (e.g., smbus2)
        pass

    def read(self) -> dict:
        # TODO: Implement actual I2C register reading here
        # For now, this acts as a placeholder
        raise NotImplementedError("Physical sensor not yet connected.")

def get_sensor(mock_mode: bool = True) -> BaseSensor:
    """
    The Factory: Switches between 'Simulation' and 'Live' hardware.
    """
    return FakeVitalsSensor() if mock_mode else RealVitalsSensor()