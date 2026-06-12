import time
import threading

class DoSDetector:

    def __init__(self):

        self.connection_times = []
        self.lock = threading.Lock()

    def record_connection(self):

        with self.lock:
            self.connection_times.append(time.time())

    def get_traffic_level(self):

        with self.lock:

            current_time = time.time()

            self.connection_times = [
                t for t in self.connection_times
                if current_time - t < 30
            ]

            traffic_count = len(self.connection_times)

            if traffic_count < 10:
                return "LOW"

            elif traffic_count < 20:
                return "MEDIUM"

            else:
                return "HIGH"