import socket
import threading

HOST = "127.0.0.1"
PORT = 9999


def attack():

    try:

        client = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        client.connect(
            (HOST, PORT)
        )

        response = client.recv(
            1024
        )

        print(
            response.decode().strip()
        )

        client.close()

    except Exception as e:

        print(
            f"Error: {e}"
        )


# Launch 20 concurrent clients
for _ in range(20):

    thread = threading.Thread(
        target=attack
    )

    thread.start()