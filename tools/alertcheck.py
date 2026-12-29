"""Read-only: delivery totals for given OneSignal notification ids. Sends nothing. Totals only (logs are public)."""
import json, os, sys, urllib.request
APP = open("onesignal_app_id.txt").read().strip()
for i in sys.argv[1:]:
    req = urllib.request.Request(f"https://api.onesignal.com/notifications/{i}?app_id={APP}", headers={"Authorization": "Key " + os.environ["KEY"]})
    try:
        with urllib.request.urlopen(req) as r: d = json.load(r)
    except urllib.error.HTTPError as e:
        print(i, "HTTP", e.code, e.read()[:200]); continue
    print((d.get("headings") or {}).get("en"), "|", json.dumps({k: d.get(k) for k in ("successful", "failed", "errored", "remaining", "received", "converted", "canceled", "queued_at", "completed_at", "ttl", "url", "platform_delivery_stats")}))
