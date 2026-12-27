"""Ping IndexNow (Bing, Yandex, api.indexnow.org) for course URLs.
python3 tools/indexnow.py                 # every URL in dist/sitemap.xml
python3 tools/indexnow.py /meta/ /google/ # only these paths
The key file <key>.txt sits in the site root (static/indexnow.key holds the key)."""
import json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "mediabuying.ctrlsolutions-eg.com"
KEY = open(os.path.join(ROOT, "static", "indexnow.key"), encoding="utf-8").read().strip()

paths = [a for a in sys.argv[1:] if a.startswith("/")]
if paths:
    urls = [f"https://{HOST}{p}" for p in paths]
else:
    xml = open(os.path.join(ROOT, "dist", "sitemap.xml"), encoding="utf-8").read()
    urls = re.findall(r"<loc>(.*?)</loc>", xml)

body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
for ep in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow", "https://yandex.com/indexnow"):
    req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        r = urllib.request.urlopen(req, timeout=30)
        print(ep, r.status, len(urls), "urls")
    except Exception as e:  # 4xx/5xx or network
        print(ep, "ERR", getattr(e, "code", ""), str(e)[:120])
