import requests
import json
from typing import Any
from app.models.schemas import SecureHealthPacket
from app.config.settings import device_settings

class DataTransmitter:
    """
    The 'Postman' of the Edge Device.
    Handles the delivery of encrypted medical envelopes to the Cloud.
    """
    def __init__(self):
        # Pulls the URL validated by your Pydantic settings
        self.endpoint = device_settings.upload_uri
        self.timeout = 10  # Standard timeout to prevent the Pi from hanging

    def deliver(self, packet: SecureHealthPacket) -> bool:
        """
        Sends the 'Ripe' envelope to the Flask Orchestrator.
        """
        try:
            # 1. Convert the Pydantic model to a standard JSON payload
            # This ensures we follow the 'Agreement' perfectly
            payload = packet.model_dump()

            # 2. Transmit via HTTPS POST
            response = requests.post(
                self.endpoint,
                json=payload,
                timeout=self.timeout
            )

            # 3. Handle the Handshake
            if response.status_code in [200, 201]:
                return True
            else:
                # Logging specific errors without exposing data
                print(f"TRANSMISSION_DENIED: Server responded with {response.status_code}")
                return False

        except requests.exceptions.RequestException as e:
            # Handle network outages (Internet down, Server unreachable)
            print(f"NETWORK_FAILURE: Could not reach the Cloud Vault: {e}")
            return False