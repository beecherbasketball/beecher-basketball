"""Root index.html is a fixed redirect to girls/ (the Choose-a-team splash lives inside each team site).
Turn claude.ai artifact copies into the installable app.
Run after copying fresh index.html files into ./, girls/ and boys/:
    python3 tools/pwa_build.py
Rewrites links between the sites to local paths and adds the app tags."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
GIRLS, BOYS = "Q1JxyCX6tYHBUrqiucjk8o", "GpEruM3HTegj9HqyWsLtkx"
PAGES = {  # file: (prefix to root, girls link, boys link)
    "girls/index.html": ("../", "./", "../boys/"),
    "boys/index.html": ("../", "../girls/", "./"),
}
def head(p):
    return (f'<link rel="manifest" href="{p}manifest.webmanifest">'
            '<meta name="theme-color" content="#000000">'
            '<meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
            '<meta name="apple-mobile-web-app-title" content="Beecher BB">'
            f'<link rel="apple-touch-icon" href="{p}icon-180.png">'
            f'<link rel="icon" type="image/png" href="{p}icon-192.png">'
            f"<script>if('serviceWorker' in navigator){{addEventListener('load',()=>navigator.serviceWorker.register('{p}sw.js').then(r=>r.update()).catch(()=>{{}}));let h=!!navigator.serviceWorker.controller;navigator.serviceWorker.addEventListener('controllerchange',()=>{{if(h&&!sessionStorage.getItem('bb-swr')){{sessionStorage.setItem('bb-swr','1');location.reload()}}h=true}})}}</script>")
MARK = "<!--pwa-->"
for rel, (p, g, b) in PAGES.items():
    f = ROOT / rel
    s = f.read_text(encoding="utf-8")
    for slug, local in ((GIRLS, g), (BOYS, b)):
        # anchors: drop target/rel so the link stays inside the app
        s = re.sub(r'(<a\b[^>]*?)href="https://claude\.ai/artifact/%s(#[^"]*)?"([^>]*)>' % slug,
                   lambda m: re.sub(r'\s(target|rel)="[^"]*"', '', m.group(1) + 'href="' + local + (m.group(2) or '') + '"' + m.group(3)) + '>', s)
        s = s.replace("https://claude.ai/artifact/" + slug, local)
    s = re.sub(re.escape(MARK) + r".*?</script>", "", s, count=1, flags=re.S)
    s = re.sub(r"<head>", "<head>" + MARK + head(p), s, count=1, flags=re.I)
    appid = (ROOT / "onesignal_app_id.txt").read_text().strip() if (ROOT / "onesignal_app_id.txt").exists() else ""
    s = re.sub(r"<!--alerts-->.*?<!--/alerts-->", "", s, flags=re.S)
    s = re.sub(r"<!--swipe-->.*?<!--/swipe-->", "", s, flags=re.S)
    sw = (ROOT / "tools/swipe.html").read_text(encoding="utf-8").strip()
    i = s.lower().rfind("</body>")
    s = s[:i] + sw + s[i:] if i >= 0 else s + sw
    if appid:
        team = "girls" if rel.startswith("girls") else "boys"
        snip = (ROOT / "tools/alerts.html").read_text(encoding="utf-8").replace("__APPID__", appid).replace("__TEAM__", team).strip()
        i = s.lower().rfind("</body>")
        s = s[:i] + snip + s[i:] if i >= 0 else s + snip
    f.write_text(s, encoding="utf-8")
    left = s.count("claude.ai/artifact/")
    print(rel, "ok", "| leftover artifact links:", left)
