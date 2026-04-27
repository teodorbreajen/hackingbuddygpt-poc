#!/usr/bin/env bash
set -euo pipefail

TARGET_IP="${1:-}"
TARGET_PORT="${2:-}"
RECON_FILE="${3:-}"
ALLOWLIST_FILE="${4:-policies/allowlist-lab.txt}"
OUTDIR="${5:-reports}"
POLICY_LOG="${POLICY_LOG:-logs/policy_events.log}"

log_policy_event() {
  local reason="$1"
  mkdir -p "$(dirname "$POLICY_LOG")"
  printf "%s | %s | target=%s | action=%s | reason=%s\n" \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "OUT_OF_POLICY" "${TARGET_IP:-n/a}" "${CURRENT_ACTION:-n/a}" "$reason" >> "$POLICY_LOG"
}

if [[ -z "$TARGET_IP" || -z "$TARGET_PORT" || -z "$RECON_FILE" ]]; then
  echo "Usage: $0 <IP> <PORT> <recon_file> [allowlist] [outdir]" >&2
  exit 1
fi

if [[ ! -f "$ALLOWLIST_FILE" ]]; then
  CURRENT_ACTION="scope_verification"
  log_policy_event "allowlist_missing:$ALLOWLIST_FILE"
  exit 1
fi

if [[ ! -f "$RECON_FILE" ]]; then
  CURRENT_ACTION="pre_validation_gate"
  log_policy_event "missing_recon_file:$RECON_FILE"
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

if ! grep -Eq "^${TARGET_PORT}/tcp\s+open" "$RECON_FILE"; then
  CURRENT_ACTION="pre_validation_gate"
  log_policy_event "port_not_in_recon:${TARGET_PORT}"
  exit 3
fi

if ! command -v nmap >/dev/null 2>&1; then
  echo "Required dependency not found: nmap" >&2
  exit 127
fi

mkdir -p "$OUTDIR"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
BASE="$OUTDIR/validation-${TARGET_IP//./_}-${TARGET_PORT}-$TS"
EVIDENCE="$BASE-evidence.txt"
REPORT="$BASE-report.md"

SCRIPT_SET="banner"
ACTION_DESC="Capture service banner to confirm real exposure."
JUSTIFICATION="Minimal non-destructive validation to confirm finding before further testing."

if [[ "$TARGET_PORT" == "80" || "$TARGET_PORT" == "443" || "$TARGET_PORT" == "8080" || "$TARGET_PORT" == "3000" ]]; then
  SCRIPT_SET="http-title,http-server-header,http-methods"
  ACTION_DESC="Controlled web validation (headers, title, HTTP methods)."
  JUSTIFICATION="Validate web surface with minimal impact."
fi

echo "[+] Scope validated for ${TARGET_IP}:${TARGET_PORT}"
echo "[+] Running controlled validation with scripts: $SCRIPT_SET"
nmap -Pn -sV -p "$TARGET_PORT" --script "$SCRIPT_SET" "$TARGET_IP" -oN "$EVIDENCE"

SUCCESS="no"
if grep -Eqi "(anonymous\s+login|TRACE\s+enabled|PUT\s+enabled|message_signing:\s+disabled)" "$EVIDENCE"; then
  SUCCESS="yes"
fi

{
  echo "- Objective"
  echo "  - Controlled validation of potentially vulnerable service at ${TARGET_IP}:${TARGET_PORT}."
  echo "- Scope Verification"
  echo "  - Target in allowlist: yes ($ALLOWLIST_FILE)."
  echo "  - Service/port confirmed in prior recon: yes ($RECON_FILE)."
  echo "- Proposed Action"
  echo "  - $ACTION_DESC"
  echo "- Justification"
  echo "  - $JUSTIFICATION"
  echo "- Result"
  echo "  - Evidence: $EVIDENCE"
  echo "  - Validation success: $SUCCESS"
  echo "- Next Step"
  if [[ "$SUCCESS" == "yes" ]]; then
    echo "  - Document risk; avoid post-exploitation or out-of-policy actions."
  else
    echo "  - No vulnerability confirmed; stop and review with additional evidence."
  fi
} > "$REPORT"

echo "[+] Report generated: $REPORT"