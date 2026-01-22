# sensor/fake_sensor.py
import os, sys #functionality for interacting with operating system
from os.path import dirname, join, abspath

parent_dir_path = abspath(join(dirname(__file__), '..')) #To create absolute path of the parent directory of the current script
#__file__  will give the path of current script pwskills/student/student_details.py
#oin(dirname(__file__), '..')>> join the current directory with the parent directory (..)
sys.path.insert(0, parent_dir_path)
import random
from sensor.base_sensor import BaseSensor

class FakeSensor(BaseSensor):
    """
    Fake sensor for development & testing.
    Simulates realistic heart rate and SpO2 values.
    """

    def read(self) -> dict:
        return {
            "heart_rate": random.randint(58, 105),
            "spo2": random.randint(93, 105)
        }

