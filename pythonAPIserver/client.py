"""
client.py - safe test client for local development

This script sends a small number of timed requests to a server running on
localhost:5000. It's intended for local development and load testing only on
systems you own or have permission to test.

Usage:
    python client.py

Notes:
- Uses timeouts and error handling so requests won't hang indefinitely.
- Prints response status and body for each request.
"""

import requests
import time

SERVER = "http://127.0.0.1:5000"
TIMEOUT = 1  # seconds


def safe_get(path="/"):
    url = SERVER + path
    try:
        r = requests.get(url, timeout=TIMEOUT)
        print(f"GET {path} -> {r.status_code}: {r.text!r}")
    except requests.RequestException as e:
        print(f"GET {path} failed: {e}")


def safe_post(path="/goodbye", data="msg"):
    url = SERVER + path
    try:
        r = requests.post(url, data=data, timeout=TIMEOUT)
        print(f"POST {path} -> {r.status_code}: {r.text!r}")
    except requests.RequestException as e:
        print(f"POST {path} failed: {e}")


if __name__ == "__main__":
    print("Running safe client against", SERVER)
    safe_get("/")
    time.sleep(0.2)
    safe_get("/healthz")
    time.sleep(0.2)
    safe_post("/goodbye", data="hello")

# do a for loop or while loop to repeat the calling of routes to try and overwhelm server