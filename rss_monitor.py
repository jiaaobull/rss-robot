import json, os, urllib.request, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

FEEDS = {
    "Cointelegraph": "https://cointelegraph.com/rss",
    "Decrypt": "https://decrypt.co/feed",
    "Yahoo": "https://finance.yahoo.com/news/rss",
    "PANews": "https://panewslab.com/rss.xml",
    "MarketWatch": "https://feeds.marketwatch.com/marketwatch/topstories/",
}

def _text(el, names):
    for child in el:
        if child.tag.rsplit('}', 1)[-1] in names:
            if child.text and child.text.strip():
                return child.text.strip()
            href = child.attrib.get('href')
            if href:
                return href
    return ""

def fetch_one(name, url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 rss-robot/1.0", "Accept": "application/rss+xml, application/xml, text/xml, */*"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read(2000000)
        root = ET.fromstring(data)
        items = []
        for el in root.iter():
            if el.tag.rsplit('}', 1)[-1] in ("item", "entry"):
                items.append({"title": _text(el, ("title",)), "link": _text(el, ("link", "guid")), "published": _text(el, ("pubDate", "published", "updated", "date"))})
            if len(items) >= 10:
                break
        return {"source": name, "url": url, "ok": True, "count": len(items), "items": items}
    except Exception as exc:
        return {"source": name, "url": url, "ok": False, "count": 0, "items": [], "error": str(exc)[:300]}

def snapshot():
    with ThreadPoolExecutor(max_workers=5) as pool:
        sources = list(pool.map(lambda kv: fetch_one(kv[0], kv[1]), FEEDS.items()))
    result = {"ok": any(s["ok"] for s in sources), "service": "rss-robot", "fetched_at": datetime.now(timezone.utc).isoformat(), "sources": sources}
    try:
        with open(os.environ.get("RSS_STATE", "/tmp/state.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False)
        with open(os.environ.get("RSS_LOG", "/tmp/monitor.log"), "a", encoding="utf-8") as fh:
            fh.write(result["fetched_at"] + " " + str([s["count"] for s in sources]) + "\n")
    except Exception:
        pass
    return result

if __name__ == "__main__":
    print(json.dumps(snapshot(), ensure_ascii=False, indent=2))
