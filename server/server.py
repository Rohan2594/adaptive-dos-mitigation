import socket
import threading
import json

from rate_limiter import RateLimiter
from dos_detector import DoSDetector
from logger import write_log
from blacklist import Blacklist

HOST = "0.0.0.0"
PORT = 9999

STATUS_FILE = "dashboard/status.json"

limiter = RateLimiter()
detector = DoSDetector()
blacklist = Blacklist()

print_lock = threading.Lock()
request_lock = threading.Lock()


def safe_print(message):
    with print_lock:
        print(message)


def update_status():

    data = {
        "active_bans":
        blacklist.get_active_bans()
    }

    with open(
        STATUS_FILE,
        "w"
    ) as f:

        json.dump(data, f)


server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((HOST, PORT))
server.listen(100)

safe_print("=" * 50)
safe_print("Adaptive DoS Mitigation Server Started")
safe_print(f"Listening on Port {PORT}")
safe_print("=" * 50)


def handle_client(client_socket, addr):

    ip = addr[0]

    try:

        update_status()

        with request_lock:

            if blacklist.is_blocked(ip):

                update_status()

                remaining = (
                    blacklist.get_remaining_time(ip)
                )

                client_socket.send(
                    (
                        f"TEMP BANNED "
                        f"({remaining}s left)\n"
                    ).encode()
                )

                return

            detector.record_connection()

            traffic = (
                detector.get_traffic_level()
            )

            if traffic == "LOW":
                max_requests = 10

            elif traffic == "MEDIUM":
                max_requests = 5

            else:
                max_requests = 3

            if not limiter.allow_request(
                ip,
                max_requests
            ):

                blacklist.add(ip)

                update_status()

                safe_print(
                    f"[TEMP BANNED] {ip}"
                )

                write_log(
                    "TEMP_BANNED",
                    ip,
                    traffic
                )

                client_socket.send(
                    b"TEMP BANNED (60s)\n"
                )

                return

        safe_print(
            f"[ACCEPTED] {ip} | "
            f"Traffic={traffic} | "
            f"Limit={max_requests}"
        )

        write_log(
            "ACCEPTED",
            ip,
            traffic
        )

        response = (
            f"ALLOWED | "
            f"Traffic={traffic}\n"
        )

        client_socket.send(
            response.encode()
        )

    except Exception as e:

        safe_print(
            f"[ERROR] {ip}: {e}"
        )

    finally:

        client_socket.close()


while True:

    try:

        client_socket, addr = (
            server.accept()
        )

        thread = threading.Thread(
            target=handle_client,
            args=(client_socket, addr)
        )

        thread.daemon = True
        thread.start()

    except KeyboardInterrupt:

        safe_print(
            "\nServer shutting down..."
        )

        break

    except Exception as e:

        safe_print(
            f"[SERVER ERROR] {e}"
        )

server.close()