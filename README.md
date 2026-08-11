# Secure E2EE Health Data Pipeline — Flask Server

Cloud-side Flask backend for a **Secure Remote Health Monitoring System**, built
as part of the Product Development Lab (CS6070), National Institute of
Technology Rourkela.

This service sits between the edge device (Raspberry Pi + MAX30102 sensor,
encrypting vitals on-device) and the doctor-facing dashboard. It **ingests and
stores encrypted health packets without decrypting them**, triggers real-time
alerts for critical readings, and exposes a **separate, KMS-backed decryption
endpoint** for revealing plaintext vitals to authorized callers.

> Companion repo (edge/device side): [Edge-Device-IoT (Dev branch)](https://github.com/abirmazumdar03/Edge-Device-IoT/tree/Dev)

---

## What this server actually does

| Concern              | How it's handled here                                                        |
|-----------------------|-------------------------------------------------------------------------------|
| Receive data           | `POST /api/v1/ingest` accepts a JSON envelope from the Pi                    |
| Validate structure     | Strict Pydantic schemas (`MasterEnvelope`, `Metadata`, `CryptoBlob`) — extra/unexpected fields are **rejected outright** |
| Store data             | Encrypted payload + metadata written to MongoDB Atlas (`medical_data_vault.health_events`) — no plaintext vitals at rest |
| Alert on critical vitals | If `meta.alert` is `True`, the server publishes a no-medical-data alert (device ID, timestamp, record ID) to AWS SNS |
| Decrypt on demand      | `POST /api/v1/decrypt` accepts a `CryptoBlob`, uses **AWS KMS (ECDH key agreement)** to derive the shared secret, unwraps the AES session key, and decrypts the payload — this is the *only* code path in this repo that ever produces plaintext vitals |
| Health check           | `GET /health` — used by the hosting platform (e.g. AWS App Runner) for liveness probes |

The ingestion path is intentionally "blind": it stores and forwards ciphertext
without ever touching key material. Decryption is isolated into its own
endpoint, routed through AWS KMS, so plaintext access depends on whatever
authentication/network policy sits in front of `/api/v1/decrypt` (e.g. only
the doctor dashboard, over an authenticated channel, should be able to call
it) rather than on anything this Flask app enforces by itself.

## Architecture in this pipeline

```
Raspberry Pi (AES-256-GCM encrypt, ECDH + HKDF key wrap)
        │  HTTPS POST
        ▼
Flask Server  ── /api/v1/ingest ──► Pydantic validation ──► MongoDB (ciphertext + metadata)
        │                                                          │
        │                                              alert == True?
        │                                                          ▼
        │                                                     AWS SNS (SMS/email, no medical data)
        │
        └── /api/v1/decrypt ──► AWS KMS (ECDH derive_shared_secret) ──► AES unwrap + decrypt ──► plaintext vitals (returned only to the caller)
```

## Tech stack

| Layer          | Technology                                          |
|----------------|-------------------------------------------------------|
| Web framework  | Flask (application factory + blueprints)              |
| Validation     | Pydantic v2                                            |
| Database       | MongoDB Atlas (`pymongo`)                              |
| Alerting       | AWS SNS (`boto3`)                                       |
| Key management | AWS KMS — ECDH key agreement (`boto3`)                  |
| Crypto (unwrap/decrypt) | `pycryptodome` (AES-GCM, HKDF/SHA-256)          |
| Config/secrets | `python-dotenv` + Pydantic-validated settings          |
| Hosting        | Designed for AWS App Runner (health-check endpoint included); any WSGI host works |

## Project structure

```
flask_app/
├── app/
│   ├── __init__.py           # Application factory — registers blueprints,
│   │                          #   attaches MongoService / SNSService / KMSService
│   │                          #   to the app object, exposes / and /health
│   ├── config.py              # Loads & validates secrets from .env via Pydantic
│   ├── models/
│   │   └── schemas.py         # Metadata, CryptoBlob, MasterEnvelope (Pydantic)
│   ├── routes/
│   │   ├── ingest.py          # POST /api/v1/ingest
│   │   └── decrypt.py         # POST /api/v1/decrypt
│   └── services/
│       ├── mongo_services.py  # MongoDB connection + insert/format helpers
│       ├── kms_service.py     # AWS KMS ECDH derive + AES unwrap/decrypt
│       └── sns_service.py     # AWS SNS alert publishing
├── run.py                     # Application entrypoint
├── requirements.txt
├── blueprint.md                # Design notes
├── guide.md                    # Design notes
├── .env                        # Local secrets (not committed)
└── .gitignore
```

## API reference

### `GET /`
Basic service info (name, version, status, available endpoints).

### `GET /health`
Liveness check for the hosting platform. Always returns:
```json
{ "status": "healthy", "service": "blind_server", "message": "All systems operational" }
```

### `POST /api/v1/ingest`
Receives one encrypted health reading from the edge device.

**Request body** (validated against `MasterEnvelope`):
```json
{
  "meta": {
    "device_id": "edge-pi-01",
    "alert": false,
    "timestamp": 1780512600.0
  },
  "crypto": {
    "ciphertext": "<base64>",
    "nonce": "<base64>",
    "tag": "<base64>",
    "wrapped_key": "<base64>",
    "wrap_nonce": "<base64>",
    "wrap_tag": "<base64>",
    "ephemeral_pub_key": "<PEM-encoded ephemeral public key>"
  }
}
```

Notes on validation:
- `device_id` must contain both `"edge"` and `"pi"` and have exactly two
  hyphens — anything else is rejected as an unauthorized device.
- `timestamp` must be a non-negative Unix timestamp no earlier than the year
  2000 (guards against a Pi with a reset/broken clock).
- The schema uses `extra: "forbid"` — any unexpected top-level field causes
  the whole request to be rejected.

**Server behavior:**
1. Parses and validates the JSON body.
2. Converts the numeric `timestamp` into an IST-aware `event_date`.
3. Inserts the full record (ciphertext + metadata) into MongoDB.
4. If `meta.alert` is `true`, publishes a critical alert (device ID,
   timestamp, Mongo record ID — **no vitals**) to AWS SNS.
5. Returns `201` with the inserted record's ID.

**Responses:**
- `201` — `{ "status": "success", "receipt_id": "<mongo_id>" }`
- `400` — schema validation failed (`ve.errors()` details included)
- `500` — internal error (Mongo/SNS failure, etc.)

### `POST /api/v1/decrypt`
Reveals plaintext vitals for a single encrypted payload. Intended to be
called only by an authorized party (e.g. the doctor dashboard) — this
endpoint itself does not implement its own auth layer in this repo, so it
must be protected at the deployment/network layer (VPC, IAM-authenticated
gateway, mTLS, etc.) in any real deployment.

**Request body:**
```json
{
  "crypto": {
    "ciphertext": "<base64>",
    "nonce": "<base64>",
    "tag": "<base64>",
    "wrapped_key": "<base64>",
    "wrap_nonce": "<base64>",
    "wrap_tag": "<base64>",
    "ephemeral_pub_key": "<PEM-encoded ephemeral public key>"
  }
}
```

**Server behavior:**
1. Validates `crypto` against `CryptoBlob`.
2. Uses AWS KMS `derive_shared_secret` (ECDH) with the ephemeral public key to
   recompute the shared secret against the KMS-held private key.
3. Derives the wrap key via HKDF (SHA-256, context `"medical-packet-wrap"`).
4. Unwraps the AES session key (AES-GCM) and decrypts the ciphertext.
5. Returns the plaintext vitals as JSON.

**Responses:**
- `200` — `{ "status": "success", "vitals": { ... } }`
- `400` — schema validation failed
- `500` — decryption/internal error

## Getting started

### Prerequisites
- Python 3.10+
- A MongoDB Atlas cluster (or compatible MongoDB instance)
- An AWS account with:
  - An SNS topic with SMS/email subscriptions for doctor alerts
  - A KMS key (asymmetric, ECDH-capable) holding the "doctor" key material
  - IAM credentials scoped to `sns:Publish` and `kms:DeriveSharedSecret`
    (least privilege — nothing broader is needed by this service)

### Installation
```bash
git clone https://github.com/abirmazumdar03/Secure-E2EE-Health-Data-Pipeline.git
cd Secure-E2EE-Health-Data-Pipeline
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Configuration
Create a `.env` file in the project root (loaded automatically by
`app/config.py`):

```env
MONGO_URI=your_mongodb_atlas_connection_string
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_SNS_TOPIC_ARN=arn:aws:sns:ap-south-1:xxxxxxxx:your-topic
AWS_REGION=ap-south-1
AWS_KMS_ID=your_kms_key_id
```

Notes:
- `AWS_REGION` is currently **hard-validated to `ap-south-1`** in
  `config.py` — requests with any other region value will fail startup.
- All required secrets must be present and contain no whitespace, or the app
  will refuse to boot (`SecretCredentials` validation via Pydantic).
- If any service (Mongo/SNS/KMS) fails to initialize, the app **fails fast**
  and exits rather than starting in a partially-working state.

### Running locally
```bash
python run.py
```

The service exposes:
- `http://localhost:<PORT>/` — service info
- `http://localhost:<PORT>/health` — health check
- `http://localhost:<PORT>/api/v1/ingest` — ingestion endpoint
- `http://localhost:<PORT>/api/v1/decrypt` — decryption endpoint

### Deploying
The `/health` endpoint is specifically included for platforms that run
liveness probes (e.g. **AWS App Runner**, which polls it periodically and
restarts the service if it stops responding with `200`). Any standard WSGI
host works — point it at `run.py`, and inject the environment variables above
as secrets rather than committing `.env`.

## Security model

- **Encrypt at source, not in the cloud**: the Pi encrypts every reading with
  AES-256-GCM before transmission; this server only ever receives ciphertext
  on `/ingest`.
- **Blind storage**: MongoDB documents contain ciphertext + metadata only —
  no plaintext vitals are ever persisted.
- **Alerts carry no medical data**: SNS payloads contain only
  `device_id`, `DateTime`, and a fixed severity string.
- **Decryption is isolated and key-management-backed**: plaintext is only
  ever produced inside `kms_service.py`, using a shared secret derived
  through AWS KMS's ECDH operation — the private key material never leaves
  KMS, and this server never stores or logs a derived key or plaintext value.
- **Strict schema enforcement**: both endpoints use Pydantic models with
  `extra: "forbid"` (on the master envelope) and field-level validators
  (device ID format, timestamp sanity), rejecting malformed or suspicious
  payloads before they reach the database or KMS.
- **Fail-fast configuration**: missing/malformed secrets or a failed
  service connection prevents the app from starting at all.

## Known documentation gaps / deployment considerations

- The design slides for this project reference a Raspberry Pi 3 Model B; the
  actual edge device used is a **Raspberry Pi 2B** — see the companion
  edge-device repo for accurate hardware details.
- `/api/v1/decrypt` does not implement its own authentication/authorization
  — in production this must sit behind an access-controlled layer (IAM-
  authenticated API Gateway, mTLS, VPC-only access, etc.) so that only the
  authorized doctor dashboard can reach it.

## Future scope
- Integration with real, certified medical sensor hardware
- AI-based predictive health alerts (beyond static threshold logic)
- Authentication/authorization layer in front of `/api/v1/decrypt`

## Author
**Abir Mazumdar** (225CS2004), Dept. of Computer Science and Engineering,
NIT Rourkela — under the supervision of **Dr. Bibhudatta Sahoo**.
