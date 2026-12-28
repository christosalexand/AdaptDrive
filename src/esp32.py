
import socket
import time


ESP32_IP = "192.168.4.1"
ESP32_PORT = 5000


def run_esp32(shared_state):
    while shared_state["running"]:
        client = None

        try:
            client = socket.create_connection(
                (ESP32_IP, ESP32_PORT),
                timeout=3
            )

            print("\nConnected to AdaptDrive ESP32")

            while shared_state["running"]:
                steering = shared_state["steering"]
                speed = shared_state["speed"]

                command = (
                    f"STEER {steering:.3f} "
                    f"SPEED {speed:.3f}\n"
                )

                client.sendall(command.encode())
                time.sleep(0.05)

            client.sendall(b"STOP\n")

        except (OSError, ConnectionError) as error:
            if shared_state["running"]:
                print(f"\nESP32 connection error: {error}")
                time.sleep(2)

        finally:
            if client is not None:
                client.close()

    print("\nESP32 communication stopped.")
