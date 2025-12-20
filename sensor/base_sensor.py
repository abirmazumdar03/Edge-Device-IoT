# sensor/base_sensor.py

from abc import ABC, abstractmethod

class BaseSensor(ABC):
    """
    Abstract base class for all sensor implementations.
    """

    @abstractmethod
    def read(self) -> dict:
        """
        Returns a dictionary of vital readings.
        Example:
        {
            "heart_rate": 78,
            "spo2": 97
        }
        """
        pass

