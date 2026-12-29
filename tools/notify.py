"""Fan alerts through OneSignal. Runs in GitHub Actions (see .github/workflows/notify.yml).

MODE=push    : compares each team's schedule (bg-state in girls/boys index.html) before and after the push
               and sends "Final" alerts for games that just got a score. Also sends any manual lines
               'notify <girls|boys|both>: Title | Body' found in the pushed commit messages.
MODE=gameday : sends "Game day" alerts for today's games (Central time), with the preview's first sentence.
"""
import hashlib, json, os, re, subprocess, sys, urllib.request, datetime
BASE = "https://beecherbasketball.github.io/beecher-basketball/"
TEAMS = ("girls", "boys")
APP = open("onesignal_app_id.txt").read().strip() if os.path.exists("onesignal_app_id.txt") else ""
KEY = os.environ.get("KEY", "")

def state(html):
    m = re.search(r'<script id="?bg-state"?[^>]*>(.*?)</script>', html or "", re.S)
    try: return json.loads(m.group(1)) if m else {}
    except Exception: return {}

def at_rev(rev, path):
    try: return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
    except Exception: return ""

def first_sentence(t):
    t = (t or "").strip().split("\n")[0]
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return (m.group(1) if m else t)[:180]

def send(team, title, body, hash_=""):
    teams = ["girls", "boys"] if team == "both" else [team]
    filters = []
    for i, t in enumerate(teams):
        if i: filters.append({"operator": "OR"})
        filters.append({"field": "tag", "key": t, "relation": "=", "value": "1"})
    data = {"app_id": APP, "target_channel": "push", "filters": filters,
            "headings": {"en": title}, "contents": {"en": body or title},
            "url": BASE + ("boys/" if team == "boys" else "girls/") + hash_,
            "chrome_web_icon": BASE + "icon-192.png",
            # without its own topic, OneSignal lets each new alert replace the last one
            "web_push_topic": hashlib.sha256(f"{team}|{title}|{datetime.date.today()}".encode()).hexdigest()[:24]}
    print("SEND", team, "|", title, "|", body)
    if os.environ.get("DRY"): return 0
    if not KEY: print("  FAILED: ONESIGNAL_API_KEY secret missing"); return 1
    req = urllib.request.Request("https://api.onesignal.com/notifications", json.dumps(data).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Key " + KEY})
    try:
        with urllib.request.urlopen(req) as r: print("  ->", r.status, r.read()[:200]); return 0
    except urllib.error.HTTPError as e:
        print("  FAILED", e.code, e.read()[:300]); return 1

def final_title(g):
    us, them = g["bs"], g["os"]
    w, l = (("Beecher", us), (g["opp"], them)) if us > them else ((g["opp"], them), ("Beecher", us))
    return f"{'Final/OT' if g.get('ot') else 'Final'}: {w[0]} {w[1]}, {l[0]} {l[1]}"

def main():
    if not APP:
        print("Alerts not set up yet (need onesignal_app_id.txt)."); return 0
    mode, fail = os.environ.get("MODE", "push"), 0
    if mode == "push":
        before = os.environ.get("BEFORE", "")
        for t in TEAMS:
            old = {g.get("id"): g for g in state(at_rev(before, f"{t}/index.html")).get("games", [])} if before else {}
            for g in state(open(f"{t}/index.html", encoding="utf-8").read()).get("games", []):
                o = old.get(g.get("id"))
                if g.get("bs") is not None and g.get("os") is not None and o is not None and o.get("bs") is None:
                    body = first_sentence(g.get("recap")) or "Tap for the box score."
                    fail |= send(t, final_title(g), body, f"#box-{g['id']}" if g.get("box") else "")
        msgs = json.loads(os.environ.get("COMMITS") or "[]")
        lines = [l for c in msgs for l in c.get("message", "").splitlines()] + [os.environ.get("LINE", "")]
        for l in lines:
            m = re.match(r"\s*notify (girls|boys|both):\s*(.+)", l, re.I)
            if m:
                parts = [x.strip() for x in m.group(2).split(" | ")]
                title, body, link = (parts + ["", ""])[:3]
                fail |= send(m.group(1).lower(), title, body, link)
    else:
        now = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)
        today = now.date().isoformat()
        if now.hour >= 12:
            print("Past noon Central, skipping game-day alerts."); return 0
        # skip a team whose game-day alert already went out today (manual line or earlier run's marker commit)
        log = subprocess.run(["git", "log", "--since", today + "T06:00:00Z", "--format=%B"], capture_output=True, text=True).stdout
        sent = {t for t in TEAMS if re.search(r"notify (%s|both): Game day|Game day alerts sent:.*\b%s\b" % (t, t), log, re.I)}
        done = []
        for t in TEAMS:
            if t in sent:
                print(t, "game-day alert already sent today"); continue
            for g in state(open(f"{t}/index.html", encoding="utf-8").read()).get("games", []):
                if g.get("date") == today and g.get("bs") is None:
                    where = "vs." if g.get("ha") == "H" else "at"
                    title = f"Game day: Beecher {where} {g['opp']}, {g.get('time','')}".rstrip(", ")
                    pv = g.get("preview")
                    has = isinstance(pv, dict) and (pv.get("intro") or pv.get("blocks"))
                    body = "Check out full preview here." if has else "Game info and watch link in the app."
                    r = send(t, title, body, f"?p={g['id']}" if has else ""); fail |= r
                    if not r: done.append(t)
        if done and not os.environ.get("DRY"):
            open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("sent=" + " ".join(sorted(set(done))) + "\n")
    return fail

sys.exit(main())
