# envelope/final_envelope.py

import time
import base64
from config.device_config import DEVICE_ID


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("utf-8")


def build_final_envelope(
    encrypted_payload: dict,
    wrapped_key: dict,
    alert: bool
) -> dict:
    """
    Builds the final encrypted envelope that leaves the edge device.
    """

    return {
        "meta": {
            "device_id": DEVICE_ID,
            "alert": alert,
            "timestamp": time.time()
        },
        "crypto": {
            "ciphertext": _b64(encrypted_payload["ciphertext"]),
            "nonce": _b64(encrypted_payload["nonce"]),
            "tag": _b64(encrypted_payload["tag"]),
            "wrapped_key": _b64(wrapped_key["wrapped_key"]),
            "wrap_nonce": _b64(wrapped_key["wrap_nonce"]),
            "wrap_tag": _b64(wrapped_key["wrap_tag"]),
            "ephemeral_pub_key": wrapped_key["ephemeral_pub_key"]
        }
    }
