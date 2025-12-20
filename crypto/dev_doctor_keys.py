#ONLY — will be replaced by AWS KMS

from Crypto.PublicKey import ECC

def generate_doctor_keypair():
    key = ECC.generate(curve="P-256")
    return {
        "private_key": key,
        "public_key": key.public_key()
    }

