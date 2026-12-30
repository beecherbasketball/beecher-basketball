import json, os, sys, urllib.request
APP = open("onesignal_app_id.txt").read().strip()
for i in sys.argv[1:]:
    d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.onesignal.com/notifications/{i}?app_id={APP}", headers={"Authorization": "Key " + os.environ["KEY"]}), timeout=15))
    print("STAT", d["headings"]["en"], {k: d.get(k) for k in ("successful", "failed", "errored", "remaining", "converted", "completed_at")})
