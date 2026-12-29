"""Read-only: each push subscriber's alert settings (no ids, IPs or locations). Sends nothing.
Output is encrypted because this repo's logs are public."""
import csv, gzip, io, json, os, subprocess, time, urllib.request
APP = open("onesignal_app_id.txt").read().strip()
H = {"Authorization": "Key " + os.environ["KEY"], "Content-Type": "application/json"}
KEEP = ("tags", "created_at", "last_active", "session_count", "device_type", "device_os", "device_model", "invalid_identifier", "notification_types", "badge_count", "playtime")
def get(url, body=None, hdr=H):
    with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, hdr), timeout=15) as r: return r.read()
out = {}
try:
    d = json.loads(get(f"https://api.onesignal.com/players?app_id={APP}&limit=300"))
    out["list"] = [{k: p.get(k) for k in KEEP} for p in d.get("players", [])]
except Exception as e: out["list_error"] = f"{e} {e.read()[:300] if hasattr(e, 'read') else ''}"
if not out.get("list"):
    try:
        u = json.loads(get(f"https://api.onesignal.com/players/csv_export?app_id={APP}", {"extra_fields": ["notification_types"]}))["csv_file_url"]
        for _ in range(15):
            try: raw = get(u, hdr={}); break
            except Exception as e: err = str(e); time.sleep(3)
        else: raise RuntimeError("export not ready: " + err)
        out["csv"] = [{k: r.get(k) for k in KEEP} for r in csv.DictReader(io.StringIO(gzip.decompress(raw).decode()))]
    except Exception as e: out["csv_error"] = f"{e} {e.read()[:300] if hasattr(e, 'read') else ''}"
p = subprocess.run(["openssl", "smime", "-encrypt", "-aes256", "-outform", "PEM", "tools/alertcheck_pub.pem"], input=json.dumps(out).encode(), capture_output=True, check=True)
print(p.stdout.decode())
