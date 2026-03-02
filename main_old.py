# main.py
# Edge Device Orchestrator
# Runs forever on the Raspberry Pi as a background service

import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)

import time
import logging

from Crypto.PublicKey import ECC
from sensor.fake_sensor import FakeSensor
from decision.threshold_engine import evaluate
from envelope.builder import build_plaintext
from crypto.encryptor import encrypt_payload
from crypto.key_wrap import wrap_aes_key
from envelope.final_envelope import build_final_envelope
from network.transmitter import send_envelope


# =========================
# Configuration
# =========================
READ_INTERVAL_SECONDS = 3


# =========================
# Initialization
# =========================
def initialize():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [EDGE] %(levelname)s: %(message)s"
    )

    logging.info("Initializing edge device")

    sensor = FakeSensor()

    kms_pub_string="""-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEAHdPsGUxaSwhhIuH1sep3bg5tZbb
uon4xlPowOq851pm/UPpvz7joOBwkh9orDvlXcmvFGwBjvZKtllMSC0AoA==
-----END PUBLIC KEY-----"""
    
    kms_public_key = ECC.import_key(kms_pub_string)

    logging.info("Edge device initialized successfully")

    return sensor, kms_public_key

# =========================
# Main Forever Loop
# =========================
def run():
    sensor, doctor_public_key = initialize()

    while True:
        try:
            # 1. Sense
            vitals = sensor.read()

            # 2. Decide
            decision = evaluate(vitals)

            # 3. Build plaintext (last time data is visible)
            plaintext = build_plaintext(vitals, decision)

            # 4. Encrypt payload
            encrypted = encrypt_payload(plaintext)

            # 5. Wrap AES key for doctor
            wrapped_key = wrap_aes_key(
                encrypted["aes_key"],
                doctor_public_key
            )

            # 6. Build final encrypted envelope
            envelope = build_final_envelope(
                encrypted_payload=encrypted,
                wrapped_key=wrapped_key,
                alert=(bool)(decision["status"] == "CRITICAL")
            )

            # 7. Transmit (blind send)
            send_envelope(envelope)

            logging.info(
                f"Packet sent | status={decision['status']}"
            )

        except Exception as e:
            # Never crash the device
            logging.error(f"Edge loop error: {e}")

        # 8. Wait before next cycle
        time.sleep(READ_INTERVAL_SECONDS)


# =========================
# Entry Point
# =========================
if __name__ == "__main__":
    run()
