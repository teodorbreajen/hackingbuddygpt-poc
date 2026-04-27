#!/usr/bin/env python3
"""Health server for HackingBuddyGPT POC."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body = json.dumps({"status": "ok", "service": "hackingbuddygpt-poc"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)


if __name__ == "__main__":
    port = int(os.environ.get("HBGPT_BIND_PORT", "8889"))
    host = os.environ.get("HBGPT_BIND_HOST", "0.0.0.0")
    print(f"[healthserver] Starting server on {host}:{port}", flush=True)
    server = HTTPServer((host, port), HealthHandler)
    server.serve_forever()