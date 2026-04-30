from pydantic import BaseModel, Field

# 1. Internal Logic: Raw Vitals before Encryption
class HealthVitals(BaseModel):
    """
    Represents the 'Pulse' captured by the sensor.
    Validation ensures we don't encrypt glitchy data.
    """
    heart_rate: int = Field(..., gt=30, lt=220)  # Must be a realistic human pulse
    spo2: float = Field(..., ge=70, le=100)        # Valid oxygen saturation range

# 2. Agreement Part A: The Metadata Header
class PacketMeta(BaseModel):
    """
    The 'Passport' of the packet. 
    Visible to the Flask server for routing and alerts.
    """
    device_id: str
    alert: bool
    timestamp: float

# 3. Agreement Part B: The Secure Vault
class CryptoBlob(BaseModel):
    """
    The 'Suitcase' containing the E2EE medical data.
    Strictly follows the cryptographic contract.
    """
    ciphertext: str
    nonce: str
    tag: str
    wrapped_key: str
    wrap_nonce: str
    wrap_tag: str
    ephemeral_pub_key: str

# 4. The Final "Ripe" Envelope (The Contract)
class SecureHealthPacket(BaseModel):
    """
    The final object sent to the Cloud via transmitter.py.
    This is the ONLY format the Flask server will accept.
    """
    meta: PacketMeta
    crypto: CryptoBlob