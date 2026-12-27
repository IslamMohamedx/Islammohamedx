"""Upload changed files of dist/ to public_html/mediabuying/ on Hostinger with TUS.
Usage: python3 tools/deploy.py <creds.json> [--all] [--dry]
creds.json = {"url","auth_key","rest_auth_key"} from the Hostinger connector hosting_files_generate-upload-url
(username u271342724, domain ctrlsolutions-eg.com). Keep it outside the repo (e.g. /tmp, chmod 600).
state/deployed.json remembers the sha1 of every uploaded file, so only changed files go up."""
import hashlib, json, os, subprocess, sys, time, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
STATE = os.path.join(ROOT, "state", "deployed.json")
FOLDER = "mediabuying"

creds = sys.argv[1]
dry, everything = "--dry" in sys.argv, "--all" in sys.argv
state = {} if everything or not os.path.exists(STATE) else json.load(open(STATE))


def sha(p):
    return hashlib.sha1(open(p, "rb").read()).hexdigest()


files = {}
for r, _, fs in os.walk(DIST):
    for f in fs:
        p = os.path.relpath(os.path.join(r, f), DIST)
        files[p] = sha(os.path.join(DIST, p))
ch = [p for p, h in files.items() if state.get(p) != h]
# assets first, then pages, sitemap and .htaccess last
ch.sort(key=lambda p: (p in ("sitemap.xml", ".htaccess"), p.endswith(".html"), p))
print(len(ch), "changed of", len(files))
for p in ch[:40]:
    print("  ", p)
if len(ch) > 40:
    print("   …")
if dry or not ch:
    sys.exit()

c = json.load(open(creds))
url = c["url"].rstrip("/")
H = ["-H", f"X-Auth: {c['auth_key']}", "-H", f"X-Auth-Rest: {c['rest_auth_key']}", "-H", "Tus-Resumable: 1.0.0"]
bad = []
for i, p in enumerate(ch, 1):
    fp = os.path.join(DIST, p)
    size = os.path.getsize(fp)
    dst = f"{url}/{FOLDER}/{urllib.parse.quote(p)}?override=true"
    ok = False
    for attempt in range(3):
        a = subprocess.run(["curl", "-s", "-m", "60", "-o", "/dev/null", "-w", "%{http_code}", "-X", "POST", dst, *H,
                            "-H", f"Upload-Length: {size}", "-H", "Upload-Offset: 0"], capture_output=True, text=True).stdout
        b = subprocess.run(["curl", "-s", "-m", "180", "-o", "/dev/null", "-D", "-", "-w", "%{http_code}", "-X", "PATCH", dst, *H,
                            "-H", "Content-Type: application/offset+octet-stream", "-H", "Upload-Offset: 0",
                            "--data-binary", "@" + fp], capture_output=True, text=True).stdout
        off = [l.split(":", 1)[1].strip() for l in b.splitlines() if l.lower().startswith("upload-offset")]
        if a == "201" and b.strip().endswith("204") and off and off[-1] == str(size):
            ok = True
            break
        print("retry", p, a, b[-120:].replace("\n", " "))
        time.sleep(2)
    if ok:
        state[p] = files[p]
        if i % 25 == 0:
            json.dump(state, open(STATE, "w"), indent=0, sort_keys=True)
    else:
        bad.append(p)
    print(f"[{i}/{len(ch)}]", "OK " if ok else "BAD", p, size)
json.dump(state, open(STATE, "w"), indent=0, sort_keys=True)
print("failed:", bad)
sys.exit(1 if bad else 0)
