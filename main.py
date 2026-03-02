import sys
from app.core.engine import MedicalEdgeEngine

def start_medical_orchestrator():
    """
    The 'Ignition' of the Edge Side project.
    Initializes the engine and starts the infinite health-monitoring loop.
    """
    try:
        # 1. Initialize the Brain
        # This automatically sets up the Sensor, Encryptor, and Transmitter
        engine = MedicalEdgeEngine()
        
        # 2. Start the heartbeat loop (e.g., every 5 seconds)
        engine.run_forever(interval_seconds=5)

    except KeyboardInterrupt:
        # Graceful shutdown if you press Ctrl+C on the Pi
        print("\n🛑 SHUTDOWN: Medical Edge Orchestrator stopped by user.")
        sys.exit(0)
        
    except Exception as e:
        # Fail-safe ignition error handling
        print(f"🔥 FATAL_BOOT_ERROR: The engine failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_medical_orchestrator()