# config/device_config.py

DEVICE_ID = "pi-edge-001"
SERVER_URL = "http://127.0.0.1:5000/api/v1/upload"

THRESHOLDS = {
    "heart_rate": {
        "min": 60,
        "max": 100
    },
    "spo2": {
        "min": 95
    }
}

