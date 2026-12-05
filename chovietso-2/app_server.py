"""Compatibility entry point for the Chợ Việt Số Flask application.

The application is implemented entirely in Python. The main Flask app lives
in server.py; this file exposes the same WSGI application under app_server:app.
"""
from server import app

__all__ = ["app"]

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
