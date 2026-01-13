# crypto/key_wrap.py

from Crypto.PublicKey import ECC
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import HKDF
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

def wrap_aes_key(aes_key: bytes, doctor_public_key: ECC.EccKey) -> dict:
    """
    Wraps AES key so only doctor can recover it.
    Uses ECDH + HKDF + AES-EAX.
    """

    # Ephemeral key (generated per payload)
    ephemeral_key = ECC.generate(curve="P-256")

    # Shared secret (ECDH)
    shared_secret = ephemeral_key.d * doctor_public_key.pointQ

    # Derive wrapping key
    """wrap_key = HKDF(
        master=shared_secret.x.to_bytes(),
        key_len=16,
        salt=b"",
        hashmod=SHA256
    )"""
    
    wrap_key = HKDF(
        master=shared_secret.x.to_bytes(32, 'big'), # Force 32-byte padding
        key_len=16,
        salt=b"",
        hashmod=SHA256
    )

    # Encrypt (wrap) AES key
    cipher = AES.new(wrap_key, AES.MODE_EAX)
    wrapped_key, tag = cipher.encrypt_and_digest(aes_key)

    return {
        "ephemeral_pub_key": ephemeral_key.public_key().export_key(format="PEM"),
        "wrapped_key": wrapped_key,
        "wrap_nonce": cipher.nonce,
        "wrap_tag": tag
    }


