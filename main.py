import sys
from dotenv import load_dotenv  # ADD
import os                        # ADD
load_dotenv()                    # ADD

from app.core.engine import MedicalEdgeEngine

def start_medical_orchestrator():
    print("DEBUG URL:", os.getenv("UPLOAD_URL"))  # ADD - remove after fix
    try:
        engine = MedicalEdgeEngine()
        engine.run_forever(interval_seconds=5)
    except KeyboardInterrupt:
        print("\n🛑 SHUTDOWN: Medical Edge Orchestrator stopped by user.")
        sys.exit(0)
    except Exception as e:
        print(f"🔥 FATAL_BOOT_ERROR: The engine failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_medical_orchestrator()