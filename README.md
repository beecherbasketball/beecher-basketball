# Beecher Basketball app

Installable copy of the Beecher girls and boys basketball sites.
Open https://beecherbasketball.github.io/beecher-basketball/ on a phone and choose **Add to Home Screen** (iPhone: Share button; Android: browser menu > Install app).

- `index.html`: Choose a team page
- `girls/`, `boys/`: the team sites with their data and images
- `manifest.webmanifest`, `sw.js`, `icon-*.png`: app install and offline support

To update: copy the latest site files from claude.ai into this repo, then run `python3 tools/pwa_build.py`.
