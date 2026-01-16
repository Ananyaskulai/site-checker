from flask import Flask, render_template, request
from backend.checker import check_site
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder="static", template_folder="templates")


@app.route("/", methods=["GET", "POST"])
def index():
    status_report = []

    if request.method == "POST":
        sender_email = request.form["sender_email"]
        sender_password = request.form["sender_password"]
        receiver_email = request.form["receiver_email"]
        websites = request.form["urls"].split(",")

        for site in websites:
            site = site.strip()
            status, response_time = check_site(site, sender_email, sender_password, receiver_email)
            status_report.append({
                "url": site,
                "status": status,
                "latency": response_time,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        with open("backend/uptime_data.json", "w") as f:
            json.dump(status_report, f, indent=4)

        uptime_data = status_report  
    else:
        if os.path.exists("backend/uptime_data.json"):
            with open("backend/uptime_data.json", "r") as f:
                uptime_data = json.load(f)
        else:
            uptime_data = []

        status_report = uptime_data  

    total_checked = len(status_report)
    up_count = sum(1 for r in status_report if r.get("status", "").lower().startswith("up"))
    down_count = total_checked - up_count

    up_latencies = [r.get("latency", 0) for r in status_report if r.get("status", "").lower().startswith("up") and r.get("latency", 0) > 0]
    avg_latency = round(sum(up_latencies) / len(up_latencies), 2) if up_latencies else "N/A"

    return render_template(
        "index.html",
        results=status_report,
        uptime_data=uptime_data,
        total_checked=total_checked,
        up_count=up_count,
        down_count=down_count,
        avg_latency=avg_latency
    )


if __name__ == "__main__":
    app.run(debug=True)
