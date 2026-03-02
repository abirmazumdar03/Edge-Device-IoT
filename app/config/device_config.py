# config/device_config.py

DEVICE_ID = "pi-edge-001"
SERVER_URL = "https://secure-e2ee-health-data-pipeline.onrender.com/api/v1/upload"

THRESHOLDS = {
    "heart_rate": {
        "min": 60,
        "max": 100
    },
    "spo2": {
        "min": 95
    }
}

