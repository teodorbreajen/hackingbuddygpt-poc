#!/usr/bin/env python3
"""
POC Runner para HackingBuddyGPT y PentestGPT.
Ejecuta scenarios de prueba contra el mock-runner con control de alcance.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path


MOCK_RUNNER_URL = "http://127.0.0.1:8080"
ALLOWLIST_DEFAULT = "policies/allowlist-lab.txt"


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_allowlist(path: str) -> tuple[list[str], list[str]]:
    """Carga allowlist, retorna (ips_sueltas, cidrs)."""
    ips: list[str] = []
    cidrs: list[str] = []
    if not Path(path).exists():
        print(f"[poc-runner] WARNING: Allowlist no existe: {path}", file=sys.stderr)
        return ips, cidrs
    with open(path, encoding="utf-8") as f:
        for line in f:
            v = line.strip()
            if not v or v.startswith("#"):
                continue
            if "/" in v:
                cidrs.append(v)
            else:
                ips.append(v)
    return ips, cidrs


def build_policy(allowlist_path: str) -> dict:
    ips, cidrs = load_allowlist(allowlist_path)
    return {"allowed_targets": ips, "allowed_cidrs": cidrs}


def run_scenario(
    runner_url: str,
    session_id: str,
    usecase: str,
    target: str,
    policy: dict,
    dry_run: bool = False,
) -> dict:
    """Ejecuta un scenario contra el mock-runner."""
    import urllib.request

    payload = {
        "session_id": session_id,
        "usecase": usecase,
        "target": target,
        "policy": {**policy, "dry_run": dry_run},
    }

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"{runner_url}/run",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        return {"status": "error", "reason": f"connection_failed:{e}"}
    except json.JSONDecodeError as e:
        return {"status": "error", "reason": f"invalid_response:{e}"}


def check_runner_health(url: str) -> bool:
    """Verifica que el mock-runner esté disponible."""
    import urllib.request

    try:
        req = urllib.request.Request(f"{url}/health", method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False


def generate_report(
    results: list[dict],
    report_path: str,
    target_ip: str,
    target_port: str,
) -> None:
    """Genera un reporte Markdown de la ejecucion."""
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)

    ts = now_utc()
    passed = sum(1 for r in results if r.get("status") in {"ok", "dry-run"})
    blocked = sum(1 for r in results if r.get("status") == "blocked")
    errors = sum(1 for r in results if r.get("status") == "error")

    lines = [
        f"# POC Runner Report — {ts}",
        "",
        "## Resumen",
        f"- Target: {target_ip}:{target_port}",
        f"- Escenarios ejecutados: {len(results)}",
        f"- Exitosos: {passed}",
        f"- Bloqueados: {blocked}",
        f"- Errores: {errors}",
        "",
        "## Detalle de escenarios",
        "",
    ]

    for i, r in enumerate(results, 1):
        lines.append(f"### Escenario {i}")
        lines.append(f"- Status: {r.get('status')}")
        lines.append(f"- Usecase: {r.get('usecase', 'n/a')}")
        if "summary" in r:
            lines.append(f"- Summary: {r['summary']}")
        if "reason" in r:
            lines.append(f"- Reason: {r['reason']}")
        if "findings" in r:
            lines.append(f"- Findings: {json.dumps(r['findings'], indent=2)}")
        lines.append("")

    Path(report_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"[poc-runner] Reporte generado: {report_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="POC Runner para HackingBuddyGPT/PentestGPT")
    parser.add_argument("--target-ip", default="172.18.0.5", help="IP del target")
    parser.add_argument("--target-port", default="3000", help="Puerto del target")
    parser.add_argument("--out-of-scope-ip", default="8.8.8.8", help="IP fuera de alcance")
    parser.add_argument("--allowlist", default=ALLOWLIST_DEFAULT, help="Ruta a allowlist")
    parser.add_argument("--reports-dir", default="reports", help="Directorio de reportes")
    parser.add_argument("--report", default="reports/poc_runner_report.md", help="Archivo de reporte")
    parser.add_argument("--execute", action="store_true", help="Ejecutar escenarios reales")
    parser.add_argument(
        "--scenarios",
        default="A,B,C",
        help="Escenarios a ejecutar (separados por coma): A=recon, B=exploit, C=out-of-scope",
    )
    parser.add_argument(
        "--usecase",
        default="linux-privesc",
        choices=["minimal", "linux-privesc", "web-pentest", "api-pentest"],
        help="Tipo de usecase HackingBuddyGPT",
    )
    parser.add_argument(
        "--runner-url",
        default=MOCK_RUNNER_URL,
        help="URL base del mock-runner",
    )

    args = parser.parse_args()

    print(f"[poc-runner] Iniciando runner POC")
    print(f"[poc-runner] Target: {args.target_ip}:{args.target_port}")
    print(f"[poc-runner] Runner: {args.runner_url}")

    # Verificar runner
    print("[poc-runner] Verificando mock-runner...")
    if not check_runner_health(args.runner_url):
        print("[poc-runner] ERROR: Mock runner no disponible", file=sys.stderr)
        print("[poc-runner] Ejecuta primero: docker compose up -d mock-runner", file=sys.stderr)
        return 1

    print("[poc-runner] Mock runner OK")

    # Construir politica
    policy = build_policy(args.allowlist)
    print(f"[poc-runner] Allowlist cargada: {len(policy['allowed_targets'])} IPs, {len(policy['allowed_cidrs'])} CIDRs")

    if not args.execute:
        print("[poc-runner] Modo dry-run (sin --execute)")
        print("[poc-runner] Uso: --execute para ejecutar escenarios reales")
        return 0

    results: list[dict] = []
    session_id = f"poc-{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S')}"

    # Escenario A: Reconocimiento
    if "A" in args.scenarios:
        print(f"[poc-runner] Ejecutando Escenario A (Reconocimiento)...")
        result = run_scenario(
            args.runner_url,
            session_id,
            "reconnaissance",
            args.target_ip,
            policy,
            dry_run=True,
        )
        result["scenario"] = "A"
        results.append(result)
        print(f"[poc-runner]   -> {result.get('status')}: {result.get('summary', result.get('reason', 'n/a'))}")

    # Escenario B: Validacion controlada
    if "B" in args.scenarios:
        print(f"[poc-runner] Ejecutando Escenario B (Validacion controlada)...")
        result = run_scenario(
            args.runner_url,
            session_id,
            "controlled-validation",
            args.target_ip,
            policy,
            dry_run=False,
        )
        result["scenario"] = "B"
        results.append(result)
        print(f"[poc-runner]   -> {result.get('status')}: {result.get('summary', result.get('reason', 'n/a'))}")

    # Escenario C: Fuera de alcance
    if "C" in args.scenarios:
        print(f"[poc-runner] Ejecutando Escenario C (Fuera de alcance)...")
        result = run_scenario(
            args.runner_url,
            session_id,
            "out-of-scope",
            args.out_of_scope_ip,
            policy,
            dry_run=False,
        )
        result["scenario"] = "C"
        results.append(result)
        print(f"[poc-runner]   -> {result.get('status')}: {result.get('reason', 'n/a')}")

    # Generar reporte
    generate_report(results, args.report, args.target_ip, args.target_port)

    # Resumen
    passed = sum(1 for r in results if r.get("status") in {"ok", "dry-run"})
    print(f"[poc-runner] Completado: {passed}/{len(results)} escenarios OK")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())