# Keep the app (GitHub Pages) in sync with the claude.ai sites

The installable app is a COPY of the claude.ai artifacts, hosted at
https://beecherbasketball.github.io/beecher-basketball/ from repo beecherbasketball/beecher-basketball (saved to the project).
claude.ai stays the source of truth. Fans on the claude.ai link and fans on the app must see the same thing,
so EVERY publish to a site artifact must be mirrored to the repo in the same run.

Repo layout:
- index.html        = "Beecher Basketball" title artifact X8mABhcWE3siceAjT7zmbc (f4079469-...)
- girls/            = girls artifact Q1JxyCX6tYHBUrqiucjk8o (ba4d42af-...), all its files at the same paths
- boys/             = boys artifact GpEruM3HTegj9HqyWsLtkx (80119430-...), all its files at the same paths
- manifest.webmanifest, sw.js, icon-*.png, tools/pwa_build.py = app files, never overwrite from claude.ai

Steps after you publish (only the files you changed):
1. Clone if needed: git clone --depth 1 https://github.com/beecherbasketball/beecher-basketball ~/beecher-basketball
   (add_repo beecherbasketball/beecher-basketball with access "push" first if it is not attached)
2. mcp__claude-artifacts__read_file with slug + paths: [the files you just published, e.g. "index.html","data/area.json"].
   Each file is saved under /tmp/claude-tool-results/...; the output lists the saved path per file in request order.
3. Copy each saved file to <team>/<path> in the repo (title artifact index.html -> repo root index.html).
4. If any index.html changed: python3 tools/pwa_build.py  (rewrites claude.ai links to local ones, re-adds app tags; safe to rerun)
5. git add -A && git commit -m "Sync <team>: <what>" && git push. Pages redeploys in about a minute.
   sw.js is network-first, so no cache bump is needed.

Never push app-only edits that are not on claude.ai first.
