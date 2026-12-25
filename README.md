# Cyber News Daily

A simple website that collects cybersecurity news in one place: new vulnerabilities, breaches, malware, AI-related attacks and reports. No login needed. Maintained by **Amadeus313**.

**Live site:** https://amadeus313.github.io/Cyber-News-Daily/

## Features

- Stories from several sources, newest first, grouped by day
- Filter tags: All, Trending, Vulnerabilities, Actively exploited, AI related, Malware and ransomware, Breaches, Reports
- Scheduled hourly updates
- 30 days of history
- Light and dark mode

## Sources

The Hacker News, BleepingComputer, Krebs on Security, SecurityWeek, Dark Reading, The Register, SANS Internet Storm Center, CISA Advisories and the CISA Known Exploited Vulnerabilities (KEV) catalog.

## How it works

1. GitHub Actions runs `fetch.py`.
2. The script reads each source, merges the results with the stories already on the site, removes duplicate links and writes `news.json`.
3. The workflow publishes `index.html`, `news.json` and `avatar.jpg` to GitHub Pages.
4. The page loads `news.json` and assigns tags in your browser.

`news.json` is generated during each run, so it is not stored in the repository.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The website: layout, styles and filter tags |
| `fetch.py` | Collects the news (Python standard library only) |
| `avatar.jpg` | Profile picture |
| `.github/workflows/update.yml` | Schedules and publishes updates |

## Set up your own copy

1. Fork or copy this repository.
2. Go to **Settings → Pages** and set **Source** to **GitHub Actions**.
3. Go to **Actions**, enable workflows if asked, then run **Update news**.
4. Replace the name in `index.html` and the picture in `avatar.jpg`.

## Run locally

```bash
python3 fetch.py
python3 -m http.server 8000
```

Then open http://localhost:8000. A local run does not include history from the live site.

## Customize

- **Sources:** edit `FEEDS` in `fetch.py`.
- **History length:** change `KEEP_DAYS` in `fetch.py`.
- **Tags:** edit `RULES` in `index.html`. To add a tag button, also add its name to the list of buttons near the end of the script.

## Limitations

- Tags are matched from headline keywords, so some stories may be missed or mislabelled.
- "Trending" means different sources ran similar headlines within 3 days. It does not measure readership.
- Scheduled runs can be delayed, and GitHub may disable them after 60 days without repository activity.
- A source that fails is skipped. Check the workflow log for `FAIL`.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Workflow fails immediately | `update.yml` is complete and correctly indented |
| Failure at Pages setup or deploy | **Settings → Pages → Source** is **GitHub Actions** |
| Picture is missing | `avatar.jpg` exists and the copy step in the workflow includes it |
| Changes don't appear | The latest run is green, then press Ctrl+F5 |
