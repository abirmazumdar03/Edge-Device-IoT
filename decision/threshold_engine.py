import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)

# decision/threshold_engine.py

from config.device_config import THRESHOLDS

def evaluate(vitals: dict) -> dict:
    """
    Evaluate vitals at the edge and decide NORMAL vs CRITICAL.
    """

    hr = vitals.get("heart_rate")
    spo2 = vitals.get("spo2")

    if hr is not None:
        if hr < THRESHOLDS["heart_rate"]["min"]:
            return {"status": "CRITICAL", "reason": "LOW_HEART_RATE"}
        if hr > THRESHOLDS["heart_rate"]["max"]:
            return {"status": "CRITICAL", "reason": "HIGH_HEART_RATE"}

    if spo2 is not None:
        if spo2 < THRESHOLDS["spo2"]["min"]:
            return {"status": "CRITICAL", "reason": "LOW_SPO2"}

    return {"status": "NORMAL", "reason": "ALL_VITALS_NORMAL"}

