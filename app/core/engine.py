import time
from datetime import datetime
from app.config.settings import device_settings
from app.models.schemas import HealthVitals, PacketMeta, SecureHealthPacket
from app.hardware.vitals_sensor import get_sensor
from app.security.encryptor import MedicalEncryptor
from app.network.transmitter import DataTransmitter

class MedicalEdgeEngine:
    """
    The 'Brain' of the Raspberry Pi.
    Orchestrates the lifecycle of a heartbeat from sensing to delivery.
    """
    def __init__(self):
        # 1. Initialize Hardware (Defaults to Mock mode until your sensor arrives)
        self.sensor = get_sensor(mock_mode=True)
        
        # 2. Initialize Security Vault with the Doctor's Public Key
        self.encryptor = MedicalEncryptor(device_settings.public_key)
        
        # 3. Initialize the Network Postman
        self.transmitter = DataTransmitter()

    def _evaluate_medical_thresholds(self, vitals: HealthVitals) -> bool:
        """
        Applies logic to decide if the Cloud should trigger an emergency alert.
        Uses the 'Rules' established in settings.py.
        """
        if vitals.heart_rate > device_settings.MAX_HEART_RATE:
            return True
        if vitals.heart_rate < device_settings.MIN_HEART_RATE:
            return True
        if vitals.spo2 < device_settings.MIN_SPO2:
            return True
        return False

    def execute_cycle(self):
        """
        A single end-to-end heartbeat journey.
        """
        try:
            # PHASE 1: SENSING (Read raw data from nerves)
            raw_reading = self.sensor.read()
            
            # PHASE 2: VALIDATION (Apply Pydantic agreement)
            vitals = HealthVitals(**raw_reading)
            
            # PHASE 3: ALERT DECISION (Apply medical rules)
            is_alert = self._evaluate_medical_thresholds(vitals)
            
            # PHASE 4: ENCRYPTION (Lock data in the vault)
            # Transforms raw vitals into an E2EE CryptoBlob
            crypto_envelope = self.encryptor.encrypt_vitals(vitals)
            
            # PHASE 5: PACKAGING (Assemble the final secure packet)
            meta = PacketMeta(
                device_id=device_settings.device_id,
                alert=is_alert,
                timestamp=time.time()
            )
            
            secure_packet = SecureHealthPacket(meta=meta, crypto=crypto_envelope)
            
            # PHASE 6: TRANSMISSION (Hand off to the postman)
            success = self.transmitter.deliver(secure_packet)
            
            if success:
                print(f"[{datetime.now()}] SUCCESS: Packet sent. Alert Status: {is_alert}")
            else:
                print(f"[{datetime.now()}] WARNING: Delivery failed. Retrying next cycle...")

        except Exception as e:
            # Ensures the Pi doesn't crash if one cycle fails (e.g. sensor glitch)
            print(f"[{datetime.now()}] ENGINE_ERROR: Cycle aborted: {e}")

    def run_forever(self, interval_seconds: int = 5):
        """
        The main infinite loop for the Edge Device.
        """
        print(f"🏥 Medical Edge Engine Active | ID: {device_settings.device_id}")
        while True:
            self.execute_cycle()
            time.sleep(interval_seconds)