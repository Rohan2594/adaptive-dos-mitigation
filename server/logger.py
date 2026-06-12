from datetime import datetime
import os

LOG_FILE = "logs/server.log"

def write_log(
    status,
    ip,
    traffic
):

    os.makedirs(
        "logs",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    log_entry = (
        f"{timestamp} | "
        f"{status} | "
        f"{ip} | "
        f"TRAFFIC={traffic}\n"
    )

    with open(
        LOG_FILE,
        "a"
    ) as file:

        file.write(log_entry)