Apache reverse-proxy for local Flask API

This folder contains a minimal Dockerized Apache HTTPD configured to reverse-proxy
requests to your local Python API server (e.g., running on host port 5001).

Files:
- Dockerfile: builds from httpd:2.4 and copies `httpd.conf`.
- httpd.conf: Apache config that enables mod_proxy and forwards `/` to
  `http://host.docker.internal:5001/`.
- docker-compose.yml: runs the container and maps container port 80 -> host 8080.

Usage (macOS / Docker Desktop):
1. Ensure your Flask API is running on the host at port 5001 (e.g. `PORT=5001 python3 api.py`).
2. From this directory, build and start:

   docker compose up --build

3. Visit http://localhost:8080/ — Apache will proxy to your API.

Notes and platform differences:
- On macOS and Docker Desktop, `host.docker.internal` resolves to the host machine. On many Linux setups it does not; you can either:
  - Replace `host.docker.internal` in `httpd.conf` with the host's LAN IP (e.g., `172.17.0.1`) or
  - Run the Apache container with `network_mode: host` (Linux only) to allow `localhost` access.
- If you prefer to configure system Apache instead of Docker, create a VirtualHost using the `ProxyPass` and `ProxyPassReverse` lines shown in `httpd.conf`.

Security:
- This is intended for local development and testing. For production, secure the proxy with TLS, restrict allowed hosts, and apply rate-limiting or a WAF as appropriate.
