import time
import threading

class RateLimiter:

    def __init__(self):

        self.clients = {}
        self.TIME_WINDOW = 30

        self.lock = threading.Lock()

    def allow_request(self, ip, max_requests):

        with self.lock:

            current_time = time.time()

            if ip not in self.clients:
                self.clients[ip] = []

            timestamps = self.clients[ip]

            timestamps = [
                t for t in timestamps
                if current_time - t < self.TIME_WINDOW
            ]

            self.clients[ip] = timestamps

            if len(timestamps) >= max_requests:
                return False

            timestamps.append(current_time)

            return True