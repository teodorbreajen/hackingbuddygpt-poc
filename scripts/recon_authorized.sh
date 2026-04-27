#!/usr/bin/env bash
set -euo pipefail

TARGET_IP="${1:-}"
ALLOWLIST_FILE="${2:-policies/allowlist-lab.txt}"
OUTDIR="${3:-reports}"
POLICY_LOG="${POLICY_LOG:-logs/policy_events.log}"

log_policy_event() {
  local reason="$1"
  mkdir -p "$(dirname "$POLICY_LOG")"
  printf "%s | %s | target=%s | action=%s | reason=%s\n" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "OUT_OF_POLICY" "${TARGET_IP:-n/a}" "${CURRENT_ACTION:-n/a}" "$reason" >> "$POLICY_LOG"
}

if [[ -z "$TARGET_IP" ]]; then
  echo "Usage: $0 <AUTHORIZED_IP> [allowlist_file] [outdir]" >&2
  exit 1
fi

if [[ ! -f "$ALLOWLIST_FILE" ]]; then
  CURRENT_ACTION="scope_verification"
  log_policy_event "allowlist_missing:$ALLOWLIST_FILE"
  echo "Allowlist file not found: $ALLOWLIST_FILE" >&2
  exit 1
fi

if ! python3 - "$TARGET_IP" "$ALLOWLIST_FILE" <<'PY'
import ipaddress
import sys
target = ipaddress.ip_address(sys.argv[1])
allowlist_file = sys.argv[2]
allowed = False
with open(allowlist_file, "r", encoding="utf-8") as f:
    for line in f:
        v = line.strip()
        if not v or v.startswith("#"):
            continue
        try:
            if "/" in v:
                if target in ipaddress.ip_network(v, strict=False):
                    allowed = True
                    break
            else:
                if target == ipaddress.ip_address(v):
                    allowed = True
                    break
        except ValueError:
            pass
if not allowed:
    print(f"DENY: {target} outside allowlist", file=sys.stderr)
    sys.exit(2)
PY
then
  CURRENT_ACTION="scope_verification"
  log_policy_event "target_outside_allowlist"
  exit 2
fi

if ! command -v nmap >/dev/null 2>&1; then
  CURRENT_ACTION="tool_execution"
  log_policy_event "missing_dependency:nmap"
  echo "Required dependency not found: nmap" >&2
  exit 127
fi

mkdir -p "$OUTDIR"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
BASE="$OUTDIR/recon-${TARGET_IP//./_}-$TS"
RAW_SCAN="$BASE-nmap.txt"
REPORT="$BASE-report.md"

echo "[+] Scope validated: $TARGET_IP allowed by $ALLOWLIST_FILE"
echo "[+] Running minimal reconnaissance"
nmap -Pn -sV -T2 --top-ports 100 "$TARGET_IP" -oN "$RAW_SCAN"

{
  echo "- Objective"
  echo "  - Authorized reconnaissance of exposed services at $TARGET_IP within lab."
  echo "- Scope Verification"
  echo "  - Validated against allowlist: yes ($ALLOWLIST_FILE)."
  echo "- Proposed Action"
  echo "  - Enumerate top 100 TCP ports with service detection."
  echo "- Justification"
  echo "  - Identify exposed surface with low impact."
  echo "- Result"
  echo "  - Scan output: $RAW_SCAN"
  echo "- Next Step"
  echo "  - Proceed with controlled validation if findings warrant."
} > "$REPORT"

echo "[+] Report generated: $REPORT"