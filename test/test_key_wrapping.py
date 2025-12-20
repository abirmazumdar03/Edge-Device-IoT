import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)

from sensor.fake_sensor import FakeSensor
from decision.threshold_engine import evaluate
from envelope.builder import build_plaintext
from crypto.encryptor import encrypt_payload
from crypto.key_wrap import wrap_aes_key
from crypto.dev_doctor_keys import generate_doctor_keypair

# Setup
sensor = FakeSensor()
doctor_keys = generate_doctor_keypair()

# Pipeline
vitals = sensor.read()
decision = evaluate(vitals)
plaintext = build_plaintext(vitals, decision)

encrypted = encrypt_payload(plaintext)
wrapped = wrap_aes_key(encrypted["aes_key"], doctor_keys["public_key"])

print("✔ AES key wrapped successfully")
print("Wrapped key size:", len(wrapped["wrapped_key"]))
print("Ephemeral public key present:", wrapped["ephemeral_pub_key"] is not None)

