"""Upload files to public_html of ctrlsolutions-eg.com on Hostinger with TUS (8 MB parts).
Usage: python3 build/deploy.py <creds.json> <local_root> <remote_prefix> <rel_path> [<rel_path> ...]
  local_root/rel_path goes to public_html/<remote_prefix>/<rel_path> (remote_prefix "" = public_html root).
creds.json = {"url","auth_key","rest_auth_key"} from the Hostinger connector hosting_files_generate-upload-url
(username u271342724, domain ctrlsolutions-eg.com). Keep it outside any repo (e.g. /tmp, chmod 600). Never print it."""
import json, os, subprocess, sys, time, urllib.parse

CHUNK = 8 * 1024 * 1024
creds, root, prefix, rels = sys.argv[1], sys.argv[2], sys.argv[3].strip("/"), sys.argv[4:]
c = json.load(open(creds))
url = c["url"].rstrip("/")
H = ["-H", f"X-Auth: {c['auth_key']}", "-H", f"X-Auth-Rest: {c['rest_auth_key']}", "-H", "Tus-Resumable: 1.0.0"]


def curl(args, timeout):
    r = subprocess.run(["curl", "-s", "-m", str(timeout), *args], capture_output=True, text=True)
    return r.stdout


def upload(fp, remote):
    size = os.path.getsize(fp)
    dst = f"{url}/{urllib.parse.quote(remote)}?override=true"
    code = curl(["-o", "/dev/null", "-w", "%{http_code}", "-X", "POST", dst, *H,
                 "-H", f"Upload-Length: {size}", "-H", "Upload-Offset: 0"], 60)
    if code != "201":
        return False, f"create {code}"
    off = 0
    with open(fp, "rb") as f:
        while off < size:
            part = f.read(CHUNK)
            tmp = "/tmp/_tus_part.bin"
            with open(tmp, "wb") as t:
                t.write(part)
            out = curl(["-o", "/dev/null", "-D", "-", "-w", "%{http_code}", "-X", "PATCH", dst, *H,
                        "-H", "Content-Type: application/offset+octet-stream", "-H", f"Upload-Offset: {off}",
                        "--data-binary", "@" + tmp], 240)
            got = [l.split(":", 1)[1].strip() for l in out.splitlines() if l.lower().startswith("upload-offset")]
            if not out.strip().endswith("204") or not got or int(got[-1]) != off + len(part):
                return False, f"patch at {off}: {out[-80:]!r}"
            off += len(part)
    return True, size


bad = []
for i, rel in enumerate(rels, 1):
    fp = os.path.join(root, rel)
    remote = f"{prefix}/{rel}" if prefix else rel
    for attempt in range(3):
        ok, info = upload(fp, remote)
        if ok:
            break
        print("retry", rel, info)
        time.sleep(2)
    print(f"[{i}/{len(rels)}]", "OK " if ok else "BAD", remote, info)
    if not ok:
        bad.append(rel)
print("failed:", bad)
sys.exit(1 if bad else 0)
