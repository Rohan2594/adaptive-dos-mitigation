import time
import threading


class Blacklist:

    def __init__(self):

        self.blocked_ips = {}
        self.lock = threading.Lock()

        self.BAN_DURATION = 60

    def add(self, ip):

        with self.lock:

            expiry_time = (
                time.time() +
                self.BAN_DURATION
            )

            self.blocked_ips[ip] = expiry_time

    def is_blocked(self, ip):

        with self.lock:

            if ip not in self.blocked_ips:
                return False

            expiry = self.blocked_ips[ip]

            if time.time() > expiry:

                del self.blocked_ips[ip]

                return False

            return True

    def get_remaining_time(self, ip):

        with self.lock:

            if ip not in self.blocked_ips:
                return 0

            return int(
                self.blocked_ips[ip]
                - time.time()
            )

    def get_active_bans(self):

        with self.lock:

            current = time.time()

            expired = []

            for ip, expiry in self.blocked_ips.items():

                if current > expiry:

                    expired.append(ip)

            for ip in expired:

                del self.blocked_ips[ip]

            return len(self.blocked_ips)