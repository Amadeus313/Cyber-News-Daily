"""Collects security news into news.json. Uses only the Python standard library."""
import json, os, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = {  # add or remove sources here
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
    "BleepingComputer": "https://www.bleepingcomputer.com/feed/",
    "Krebs on Security": "https://krebsonsecurity.com/feed/",
    "SecurityWeek": "https://www.securityweek.com/feed/",
    "Dark Reading": "https://www.darkreading.com/rss.xml",
    "The Register": "https://www.theregister.com/security/headlines.atom",
    "SANS Internet Storm Center": "https://isc.sans.edu/rssfeed_full.xml",
    "CISA Advisories": "https://www.cisa.gov/cybersecurity-advisories/all.xml",
}
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
KEEP_DAYS = 30
ATOM = "{http://www.w3.org/2005/Atom}"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (SecurityWire news reader)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def parse_date(text):
    text = text.strip()
    try:
        d = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        d = parsedate_to_datetime(text)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

def parse_feed(raw, source):
    root = ET.fromstring(raw)
    out = []
    for e in root.findall(".//item") + root.findall(f".//{ATOM}entry"):
        try:
            title = (e.findtext("title") or e.findtext(f"{ATOM}title") or "").strip()
            link = (e.findtext("link") or "").strip()
            if not link:
                links = e.findall(f"{ATOM}link")
                link = next(l.get("href") for l in links if l.get("rel", "alternate") == "alternate")
            date = parse_date(e.findtext("pubDate") or e.findtext(f"{ATOM}published") or e.findtext(f"{ATOM}updated"))
            if title:
                out.append({"title": title, "link": link, "source": source, "date": date.isoformat()})
        except Exception:
            continue  # skip a malformed entry
    return out

def parse_kev(raw):
    return [{"title": f'{v["cveID"]}: {v["vulnerabilityName"]}',
             "link": f'https://nvd.nist.gov/vuln/detail/{v["cveID"]}',
             "source": "CISA KEV", "exploited": True,
             "date": v["dateAdded"] + "T12:00:00+00:00"}
            for v in json.loads(raw)["vulnerabilities"]]

def main():
    items = []
    try:  # keep older stories from the live site
        items = json.loads(get(os.environ["SITE_URL"].rstrip("/") + "/news.json"))["items"]
    except Exception:
        print("No previous news.json (normal on the first run)")
    fresh = 0
    for source, url in list(FEEDS.items()) + [("CISA KEV", KEV)]:
        try:
            raw = get(url)
            new = parse_kev(raw) if url == KEV else parse_feed(raw, source)
            items += new
            fresh += len(new)
            print(f"OK   {source}: {len(new)}")
        except Exception as err:
            print(f"FAIL {source}: {err}")
    if not fresh:
        raise SystemExit("Every source failed; keeping the current site")
    now = datetime.now(timezone.utc)
    unique = {i["link"]: i for i in items}.values()
    kept = [i for i in unique if now - timedelta(days=KEEP_DAYS) <= parse_date(i["date"]) <= now + timedelta(days=1)]
    kept.sort(key=lambda i: parse_date(i["date"]), reverse=True)
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.isoformat(), "items": kept}, f)
    print(f"Saved {len(kept)} stories")

if __name__ == "__main__":
    main()
