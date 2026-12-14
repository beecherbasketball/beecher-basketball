"""Daily subscriber count via OneSignal's audience estimate (sends nothing). Writes stats/subscribers.json."""
import json, os, urllib.request, datetime
APP = open("onesignal_app_id.txt").read().strip()
KEY = os.environ["KEY"]
def est(filters=None):
    body = {"app_id": APP, "included_segments": ["All"], "target_channel": "push"}
    if filters: body["filters"] = filters
    req = urllib.request.Request("https://api.onesignal.com/notifications/count-unsaved", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Key " + KEY})
    with urllib.request.urlopen(req) as r:
        d = json.loads(r.read()); print(filters, d); return d.get("count", d.get("recipients"))
tag = lambda t: [{"field": "tag", "key": t, "relation": "=", "value": "1"}]
now = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)
row = {"date": now.date().isoformat(), "time": now.strftime("%H:%M CT"), "total": est(), "girls": est(tag("girls")), "boys": est(tag("boys"))}
p = "stats/subscribers.json"; os.makedirs("stats", exist_ok=True)
hist = json.load(open(p)) if os.path.exists(p) else []
hist = [h for h in hist if h["date"] != row["date"]] + [row]
json.dump(hist[-120:], open(p, "w"), indent=1)
print(row)
