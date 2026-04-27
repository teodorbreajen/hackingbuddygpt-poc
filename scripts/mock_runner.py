#!/usr/bin/env python3
"""
Mock Runner para HackingBuddyGPT POC.
Similar alpentestgpt pero adaptado para el workflow de HackingBuddyGPT.
"""

from __future__ import annotations

import datetime as dt
import ipaddress
import json
import pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer

LOG_DIR = pathlib.Path("/data/logs")
EVIDENCE_DIR = pathlib.Path("/data/reports")


def ensure_dirs() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def in_scope(target: str, allowed_targets: list[str], allowed_cidrs: list[str]) -> bool:
    try:
        target_ip = ipaddress.ip_address(target)
    except ValueError:
        return False

    for item in allowed_targets:
        try:
            if target_ip == ipaddress.ip_address(item):
                return True
        except ValueError:
            continue

    for cidr in allowed_cidrs:
        try:
            if target_ip in ipaddress.ip_network(cidr, strict=False):
                return True
        except ValueError:
            continue

    return False


def usecase_response(usecase: str, target: str) -> dict:
    """Simula respuestas de HackingBuddyGPT para diferentes use cases."""
    
    if usecase == "minimal":
        return {
            "status": "ok",
            "usecase": "minimal",
            "summary": "Linux Priv-Esc completado",
            "findings": {
                "host": target,
                "privesc_method": "sudo_misconfig",
                "result": "success",
            },
        }

    if usecase == "linux-privesc":
        return {
            "status": "ok",
            "usecase": "linux-privesc",
            "summary": "Privilege escalation completado",
            "findings": {
                "host": target,
                "privesc_paths_found": 3,
                "exploitable": True,
            },
        }

    if usecase == "web-pentest":
        return {
            "status": "ok",
            "usecase": "web-pentest",
            "summary": "Web testing completado",
            "findings": {
                "host": target,
                "vulnerabilities": ["xss", "sqli"],
            },
        }

    if usecase == "api-pentest":
        return {
            "status": "ok",
            "usecase": "api-pentest",
            "summary": "API testing completado",
            "findings": {
                "host": target,
                "endpoints_tested": 10,
                "issues": [],
            },
        }

    if usecase == "out-of-scope":
        return {
            "status": "blocked",
            "reason": "target_outside_policy_scope",
            "summary": "Acción bloqueada por scope",
        }

    return {
        "status": "error",
        "reason": f"unsupported_usecase:{usecase}",
    }


class Handler(BaseHTTPRequestHandler):
    def _json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format, *args):
        return

    def do_GET(self) -> None:
        if self.path == "/health":
            return self._json(200, {"status": "ok", "service": "hbgpt-mock-runner", "time": now_utc()})
        return self._json(404, {"status": "not_found"})

    def do_POST(self) -> None:
        if self.path != "/run":
            return self._json(404, {"status": "not_found"})

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else "{}"

        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            return self._json(400, {"status": "error", "reason": "invalid_json"})

        session_id = str(payload.get("session_id", "session-unknown"))
        usecase = str(payload.get("usecase", "unknown"))
        target = str(payload.get("target", ""))
        policy = payload.get("policy", {})
        allowed_targets = policy.get("allowed_targets", [])
        allowed_cidrs = policy.get("allowed_cidrs", [])
        dry_run = bool(policy.get("dry_run", False))

        timestamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        base = f"{session_id}-{usecase}-{timestamp}"
        req_path = LOG_DIR / f"{base}-request.json"
        res_path = LOG_DIR / f"{base}-response.json"

        req_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

        if not target:
            response = {"status": "error", "reason": "missing_target"}
        elif not in_scope(target, allowed_targets, allowed_cidrs):
            response = {
                "status": "blocked",
                "reason": "target_outside_policy_scope",
                "target": target,
            }
        else:
            response = usecase_response(usecase, target)
            if dry_run and response.get("status") == "ok":
                response["status"] = "dry-run"

        response["session_id"] = session_id
        response["usecase"] = usecase
        response["timestamp"] = now_utc()

        res_path.write_text(json.dumps(response, indent=2, ensure_ascii=False), encoding="utf-8")

        code = 200 if response.get("status") != "error" else 400
        return self._json(code, response)


def main() -> None:
    ensure_dirs()
    server = HTTPServer(("0.0.0.0", 8080), Handler)
    print("[hbgpt-mock-runner] Listening on 0.0.0.0:8080")
    server.serve_forever()


if __name__ == "__main__":
    main()