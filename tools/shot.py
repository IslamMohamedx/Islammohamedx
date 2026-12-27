"""Screenshots of the built site for QA. Serves dist/ on a local port.
python3 tools/shot.py /basics/media-buying/ [--mobile] [--full] [--out /tmp/x.png] [--y 1200]"""
import http.server, os, socketserver, sys, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k):
            super().__init__(*a, directory=DIST, **k)

        def log_message(s, *a):
            pass
    srv = socketserver.TCPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    args = sys.argv[1:]
    skip = {args[i + 1] for i, a in enumerate(args[:-1]) if a in ("--out", "--y", "--sel")}
    paths = [a for a in args if a.startswith("/") and a not in skip]
    mobile = "--mobile" in args
    full = "--full" in args
    out = args[args.index("--out") + 1] if "--out" in args else "/tmp/shot.png"
    y = int(args[args.index("--y") + 1]) if "--y" in args else 0
    sel = args[args.index("--sel") + 1] if "--sel" in args else None
    srv = serve()
    port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
        pg = br.new_page(viewport=vp, device_scale_factor=2 if mobile else 1, locale="ar-EG")
        for i, path in enumerate(paths):
            pg.goto(f"http://127.0.0.1:{port}{path}", wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            if sel:
                pg.evaluate("(s)=>{const e=document.querySelector(s); if(e) window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 90)}", sel)
                pg.wait_for_timeout(300)
            if y:
                pg.evaluate(f"window.scrollTo(0,{y})")
                pg.wait_for_timeout(300)
            o = out if len(paths) == 1 else out.replace(".png", f"-{i}.png")
            pg.screenshot(path=o, full_page=full)
            print("saved", o)
        br.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
