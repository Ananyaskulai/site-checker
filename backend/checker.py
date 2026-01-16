import requests
from datetime import datetime
from backend.email_alert import send_email_alert
import json
import os

def log_uptime(site, status, response_time):
    filename = "backend/uptime_data.json"
    data = []

    if os.path.exists(filename):
        with open(filename, "r") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                print("Error decoding JSON data, initializing an empty list.")
                data = []

    data.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "site": site,
        "status": status,
        "response_time": response_time
    })

    with open(filename, "w") as f:
        json.dump(data[-50:], f, indent=4)

def check_site(site, sender_email, sender_password, receiver_email):
    site = site.strip().replace('\r', '').replace('\n', '')

    if not site.startswith("http://") and not site.startswith("https://"):
        site = "https://" + site

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:115.0) Gecko/20100101 Firefox/115.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Cache-Control": "no-cache"
    }

    try:
        response = requests.get(site, timeout=10, headers=headers, allow_redirects=True)
        response_time = round(response.elapsed.total_seconds() * 1000, 2)
        print(f"Checked {site} - Status Code: {response.status_code}, Response Time: {response_time}ms")

        if 200 <= response.status_code < 400:
            status = "Up"
        else:
            status = f"Down ({response.status_code})"
            send_email_alert(sender_email, sender_password, receiver_email,
                             f"Website Down Alert: {site}",
                             f"The site {site} is down (Status Code: {response.status_code})")

    except requests.exceptions.RequestException as e:
        status = "Down"
        response_time = 0
        print(f"Exception for {site}: {e}")
        send_email_alert(sender_email, sender_password, receiver_email,
                         f"Website Unreachable: {site}",
                         f"The site {site} is unreachable.\nError: {str(e)}")

    log_uptime(site, status, response_time)
    return status, response_time
