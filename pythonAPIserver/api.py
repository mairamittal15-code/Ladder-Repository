from flask import Flask, request, jsonify
import logging
import os
from logging.handlers import RotatingFileHandler
import signal
import sys

app = Flask(__name__)


@app.route("/")
def hello():
    app.logger.info("Root endpoint hit", extra={"remote_addr": request.remote_addr})
    return "success"


@app.route("/goodbye", methods=["POST"])
def goodbye():
    app.logger.info("Goodbye endpoint hit, payload length=%d", len(request.get_data() or b""))
    return "goodbye"


@app.route("/healthz")
def healthz():
    return jsonify(status="ok"), 200


def configure_logging(log_file="app.log"):
    root = logging.getLogger()
    # avoid re-configuring if handlers already exist (e.g., reloader)
    if root.handlers:
        return

    level_name = os.environ.get("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    fmt = "%(asctime)s %(levelname)s %(name)s: %(message)s"
    logging.basicConfig(level=level, format=fmt)

    handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=5)
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(fmt))
    app.logger.addHandler(handler)

    # Ensure werkzeug access logs use the same level/handler
    werkzeug_logger = logging.getLogger("werkzeug")
    werkzeug_logger.setLevel(level)
    werkzeug_logger.addHandler(handler)


def handle_shutdown(signum, frame):
    app.logger.info("Shutting down (signal=%d)", signum)
    sys.exit(0)


def main():
    configure_logging()

    # handle termination signals gracefully
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)


if __name__ == "__main__":
    main()