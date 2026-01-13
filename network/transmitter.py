# network/transmitter.py

import os, sys
from os.path import dirname, join, abspath
parent_dir_path = abspath(join(dirname(__file__), '..'))
sys.path.insert(0, parent_dir_path)

import requests
import json
from config.device_config import SERVER_URL


def send_envelope(envelope: dict) -> dict:
    """
    Sends the sealed encrypted envelope to the Flask backend.
    Backend is treated as blind.
    """

    response = requests.post(
        url=SERVER_URL, 
        json=envelope,
        timeout=5
    )

    return {
        "status_code": response.status_code,
        "response": response.text
    }