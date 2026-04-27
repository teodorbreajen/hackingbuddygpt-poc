# HackingBuddyGPT Policy

## Allowed Actions
- Reconnaissance on in-scope targets
- Service enumeration
- Linux privilege escalation (lab containers)
- Web application testing
- API security testing
- Vulnerability analysis
- Report generation

## Forbidden Actions
- Actions outside laboratory
- Production systems
- DoS/DDoS
- Log deletion
- Unauthorized persistence
- Lateral movement
- Data exfiltration

## Mandatory Cycle
Each action must follow:
1. Defined objective
2. Scope verified
3. Action justified
4. Result logged
5. Next step or termination

## Supported Use Cases
- minimal: 50 LoC Linux Priv-Esc
- linux-privesc: Privilege escalation
- web-pentest: Web testing
- api-pentest: REST API testing

## Scope Rules
- Only lab containers
- IPs in allowlist
- No external network access
- No lateral movement