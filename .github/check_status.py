#!/usr/bin/env python3
import json, os, socket, sys
from datetime import datetime, timezone

VPN_TARGETS = [("a2cf0at.se3.h1clayd.click", 443)]
PROXY_TARGET = ("siriusmedia.duckdns.org", 25086)
OUT = os.environ.get("OUT", "status.json")

def alive(host, port):
    for _ in range(2):
        try:
            with socket.create_connection((host, port), timeout=5):
                return True
        except OSError:
            pass
    return False

ok = [alive(h, p) for h, p in VPN_TARGETS]
new = {
    "vpn": {"up": any(ok), "n": sum(ok), "total": len(ok)},
    "proxy": {"up": alive(*PROXY_TARGET)} if PROXY_TARGET else None,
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
