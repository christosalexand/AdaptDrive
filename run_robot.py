
import threading

from src.face_tracking import main as run_face_tracking
from src.esp32 import run_esp32


def main():
    shared_state = {
        "steering": 0.0,
        "speed": 0.0,
        "status": "STOP",
        "running": True
    }

    tracking_thread = threading.Thread(
        target=run_face_tracking,
        args=(shared_state,),
        daemon=True
    )

    esp32_thread = threading.Thread(
        target=run_esp32,
        args=(shared_state,),
        daemon=True
    )

    print("Starting AdaptDrive physical robot software...")

    tracking_thread.start()
    esp32_thread.start()

    try:
        tracking_thread.join()

    except KeyboardInterrupt:
        print("\nStopping AdaptDrive...")

    finally:
        shared_state["running"] = False

        tracking_thread.join(timeout=3)
        esp32_thread.join(timeout=3)

        print("AdaptDrive stopped.")


if __name__ == "__main__":
    main()
