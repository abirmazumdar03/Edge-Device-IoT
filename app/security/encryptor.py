import json
import base64
from Crypto.PublicKey import ECC
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes
from app.models.schemas import HealthVitals, CryptoBlob

class MedicalEncryptor:
    def __init__(self, doctor_public_key_pem: str):
        """
        Initializes the vault with the Doctor's Permanent Public Key.
        """
        self.doctor_public_key = ECC.import_key(doctor_public_key_pem)

    def _derive_wrapping_key(self):
        """
        PHASE 3.1 & 3.2: ECDH Handshake + HKDF 'Cleaning'
        Generates an Ephemeral Key Pair and derives the shared Wrapping Key.
        """
        # 1. Generate Ephemeral Key Pair for the Pi (NIST P-256)
        pi_ephemeral_key = ECC.generate(curve='P-256')
        
        # 2. Perform ECDH: Pi's Private + Doctor's Public = Shared Secret
        # The 'point_at_infinity' check is handled internally by pycryptodome
        shared_secret_point = pi_ephemeral_key.d * self.doctor_public_key.pointQ
        shared_secret_bytes = int(shared_secret_point.x).to_bytes(32, byteorder='big')

        # 3. Clean the secret via HKDF to create the 256-bit Wrapping Key
        wrapping_key = HKDF(
            master=shared_secret_bytes,
            key_len=32,
            salt=None,
            hashmod=SHA256,
            context=b"medical-packet-wrap"
        )

        return wrapping_key, pi_ephemeral_key.public_key()

    def encrypt_vitals(self, vitals: HealthVitals) -> CryptoBlob:
        """
        The Core Journey: Vitals -> Encrypted Suitcase (E2EE)
        """
        # 1. Generate the random 256-bit Session Key (The 'Tool')
        session_key = get_random_bytes(32)
        cipher_aes = AES.new(session_key, AES.MODE_GCM) # Nonce generated automatically
        
        # 2. Encrypt the Vitals
        data_bytes = json.dumps(vitals.model_dump()).encode()
        ciphertext, tag = cipher_aes.encrypt_and_digest(data_bytes)

        # 3. Derive the Wrapping Key and Pi's Ephemeral Public Key
        wrapping_key, pi_public_key = self._derive_wrapping_key()

        # 4. Wrap the Session Key (Encrypting the Tool)
        # Using GCM for the key wrap ensures integrity of the key itself
        wrap_cipher = AES.new(wrapping_key, AES.MODE_GCM)
        wrapped_key, wrap_tag = wrap_cipher.encrypt_and_digest(session_key)

        # 5. Export Ephemeral Public Key for the Doctor's Dashboard
        public_key_pem = pi_public_key.export_key(format='PEM')

        # 6. Return the standardized Ripe object
        return CryptoBlob(
            ciphertext=base64.b64encode(ciphertext).decode(),
            nonce=base64.b64encode(cipher_aes.nonce).decode(),
            tag=base64.b64encode(tag).decode(),
            wrapped_key=base64.b64encode(wrapped_key).decode(),
            wrap_nonce=base64.b64encode(wrap_cipher.nonce).decode(),
            wrap_tag=base64.b64encode(wrap_tag).decode(),
            ephemeral_pub_key=public_key_pem
        )