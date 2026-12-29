"""One-time test: one timed alert to the project owner's phone only. Aborts unless exactly one device clearly matches."""
import json, os, time, urllib.request
APP = open("onesignal_app_id.txt").read().strip()
H = {"Authorization": "Key " + os.environ["KEY"], "Content-Type": "application/json"}
AT = 1798588380  # 2026-12-29 23:53:00 UTC
assert time.time() < AT - 20, "too late, nothing sent"
def call(url, body=None):
    with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode() if body else None, H), timeout=15) as r: return json.load(r)
ps = call(f"https://api.onesignal.com/players?app_id={APP}&limit=300")["players"]
m = [p for p in ps if p.get("session_count", 0) > 500]
assert len(m) == 1 and m[0].get("tags", {}).get("boys") == "1" and not m[0]["invalid_identifier"], "no single match, nothing sent"
B = "https://beecherbasketball.github.io/beecher-basketball/"
r = call("https://api.onesignal.com/notifications", {"app_id": APP, "target_channel": "push", "include_subscription_ids": [m[0]["id"]],
    "idempotency_key": "0f3b8a52-6d0e-4c1b-9a37-5e2c7d1f4a03", "send_after": "2026-12-29 23:53:00 GMT+0000",
    "headings": {"en": "Alert test with the app open"}, "contents": {"en": "Only your phone gets this."}, "url": B + "boys/", "chrome_web_icon": B + "icon-192.png"})
print("TEST", r.get("id"), r.get("errors"))
