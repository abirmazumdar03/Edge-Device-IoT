import os
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel,field_validator

# --- PATH CONFIGURATION ---
# Define absolute project root to ensure cross-platform path stability
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# Resolve path to the environment variable store (.env)
VAULT_FILE_PATH = os.path.join(PROJECT_ROOT, ".env")

# --- ENVIRONMENT INITIALIZATION ---
# Inject key-value pairs from .env into the process environment
load_dotenv(VAULT_FILE_PATH)

print(f"🔐 VAULT_STATUS: Loaded environment variables from {VAULT_FILE_PATH}")
print(f"{PROJECT_ROOT} is set as the project root directory.")

class DeviceSettings(BaseModel):
    """Configuration Setting for Device Management"""
    upload_uri: Optional[str]
    device_id: Optional[str]
    public_key: Optional[str]
    
    MAX_HEART_RATE: int = 100
    MIN_HEART_RATE : int = 60
    MIN_SPO2: float = 92.5
    
    #-- Data Integrity Validators ---
    @field_validator("upload_uri")
    def inspect_upload_uri(cls, values):
        if values is None:
            raise ValueError("Invalid credentials detected in upload_uri")
        #values = values.strip()  # ADD THIS — strips \r\n and spaces
        values = values.strip().replace("\r", "").replace("\n", "")
        if(not values.startswith("https://")):
            raise ValueError("upload_uri must start with 'https://'")
        return values
        
    @field_validator("device_id")
    def inspect_device_id(cls, values):
        if values is None:
            raise ValueError("Invalid credentials detected in device_id")
        values = values.strip()  # ADD THIS TO
        if(("pi-edge" not in values) or len(values)!=11):
            raise ValueError("Unauthorized Device Found")
        
        return values
    
    #public key validator check will be added later
        
    
# --- OBJECT INSTANTIATION & VALIDATION EXECUTION ---
# Attempt to build the validated configuration object for device settings
try:
    device_settings = DeviceSettings(
        upload_uri=os.getenv("UPLOAD_URL"),
        device_id=os.getenv("DEVICE_ID"),
        public_key=os.getenv("PUBLIC_KEY")
    )
    #device_settings.upload_uri="https://secure-e2ee-health-data-pipeline.onrender.com/api/v1/ingest"
    device_settings.upload_uri="http://127.0.0.1:5000/api/v1/ingest"
    """print(device_settings.upload_uri)
    print(repr(device_settings.upload_uri))
    print(device_settings.public_key)"""
except Exception as e:
    # Fail-fast: Prevent application startup if credentials fail validation
    print(f"BOOTSTRAP_FAILURE: Configuration validation failed: {e}")
    exit(1)