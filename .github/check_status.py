#!/usr/bin/env python3
import json, os, socket, sys
from datetime import datetime, timezone

HOST = os.environ.get("HOST", "siriusmedia.duckdns.org")
VPN_PORTS = [int(x) for x in os.environ.get("VPN_PORTS", "25668,25687,25702").split(",") if x]
PROXY_PORT = int(os.environ.get("PROXY_PORT", "25086"))
OUT = os.environ.get("OUT", "status.json")

def alive(port):
    for _ in range(2):
        try:
            with socket.create_connection((HOST, port), timeout=5):
                return True
        except OSError:
            pass
    return False

ok = [alive(p) for p in VPN_PORTS]
new = {
    "vpn": {"up": any(ok), "n": sum(ok), "total": len(ok)},
    "proxy": {"up": alive(PROXY_PORT)} if PROXY_PORT else None,
}
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

old = {}
try:
    old = json.load(open(OUT, encoding="utf-8"))
except Exception:
    pass

same = old.get("vpn") == new["vpn"] and old.get("proxy") == new["proxy"]
age_h = 1e9
if old.get("checked"):
    t = datetime.strptime(old["checked"], "%Y-%m-%dT%H:%M:%SZ")
    t = t.replace(tzinfo=timezone.utc)
    age_h = (datetime.now(timezone.utc) - t).total_seconds() / 3600
if same and age_h < 6:
    print("без изменений")
    sys.exit(0)

new["changed"] = old.get("changed", now) if same else now
new["checked"] = now
json.dump(new, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("обновлено:", new)
