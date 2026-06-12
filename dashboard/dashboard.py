from flask import Flask, render_template
import os
import json

app = Flask(__name__)

LOG_FILE = "logs/server.log"
STATUS_FILE = "dashboard/status.json"


@app.route("/")
def home():

    total_requests = 0
    allowed = 0
    blocked = 0

    logs = []

    if os.path.exists(LOG_FILE):

        with open(
            LOG_FILE,
            "r"
        ) as f:

            logs = f.readlines()

            total_requests = len(logs)

            for line in logs:

                if "ACCEPTED" in line:
                    allowed += 1

                if (
                    "BLOCKED" in line
                    or "BLACKLISTED" in line
                    or "TEMP_BANNED" in line
                ):
                    blocked += 1

    traffic_level = "LOW"

    if total_requests > 50:

        traffic_level = "HIGH"

    elif total_requests > 20:

        traffic_level = "MEDIUM"

    active_bans = 0

    if os.path.exists(
        STATUS_FILE
    ):

        with open(
            STATUS_FILE,
            "r"
        ) as f:

            data = json.load(f)

            active_bans = data.get(
                "active_bans",
                0
            )

    attack_status = (
        "ATTACK DETECTED"
        if active_bans > 0
        else "SAFE"
    )

    logs.reverse()

    return render_template(
        "index.html",
        total_requests=total_requests,
        allowed=allowed,
        blocked=blocked,
        traffic_level=traffic_level,
        active_bans=active_bans,
        attack_status=attack_status,
        logs=logs[:20]
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True
    )