# crypto/encryptor.py

import json
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


def encrypt_payload(plaintext: dict) -> dict:
    """
    Encrypts plaintext payload using AES-EAX.
    Returns ciphertext and the AES session key.
    """

    aes_key = get_random_bytes(16)  # 128-bit session key

    plaintext_bytes = json.dumps(plaintext).encode("utf-8")

    cipher = AES.new(aes_key, AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(plaintext_bytes)

    return {
        "aes_key": aes_key,        # will be wrapped for doctor
        "ciphertext": ciphertext,
        "nonce": cipher.nonce,
        "tag": tag
    }

