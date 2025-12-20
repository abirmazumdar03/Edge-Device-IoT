import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)

# envelope/builder.py

import time
from config.device_config import DEVICE_ID


def build_plaintext(vitals: dict, decision: dict) -> dict:
    """
    Builds the final plaintext payload before encryption.
    """

    return {
        "device_id": DEVICE_ID,
        "timestamp": time.time(),
        "vitals": vitals,
        "decision": decision
    }

