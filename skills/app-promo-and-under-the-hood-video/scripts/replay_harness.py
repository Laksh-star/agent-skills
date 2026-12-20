#!/usr/bin/env python3
"""Pixel-exact local replay of a captured web app.

Serves the app's own origin from a local folder and answers /api/* from a
recorded fetch log (see fetch_recorder.js), so the app can be filmed at any
resolution, one frame at a time, without calling the live service again.

Usage:
  python3 replay_harness.py --site site --log api_log.json \
      --base https://app.example.com --shot test.jpg
  python3 replay_harness.py ... --width 1920 --height 1080 --scale 2   # 4K

As a module (inside your own frame-stepping script):
  import replay_harness as rh
  rh.configure(site='site', log='api_log.json', base='https://app.example.com')
  browser, page = rh.open_page(playwright, 1280, 720, 1.5)

Set CHROME_PATH to use a specific Chromium/Chrome binary.
"""
import argparse
import json
import mimetypes
import os
import time
import urllib.parse

CFG = {"site": "site", "base": "", "recs": [], "delay": {}, "api_prefix": "/api/"}

NO_MOTION_CSS = (
    "*,*::before,*::after{transition:none!important;animation:none!important;"
    "caret-color:transparent!important}html{scroll-behavior:auto!important}"
)


def configure(site, log, base, delay=None, api_prefix="/api/"):
    CFG["site"] = site
    CFG["base"] = base.rstrip("/")
    CFG["recs"] = json.load(open(log, encoding="utf-8")) if log else []
    CFG["delay"] = delay or {}
    CFG["api_prefix"] = api_prefix


def _path(u):
    return u.replace(CFG["base"], "", 1)


def find_record(method, url, body):
    """Return the recorded response text that best matches this request."""
    recs, path = CFG["recs"], _path(url)
    same = [r for r in recs if r["m"] == method and _path(r["u"]) == path]
    for r in same:
        if (r.get("b") or None) == (body or None):
            return r
    if same and body:
        try:  # same URL, a body sharing the first string field's opening
            first = next((v for v in json.loads(body).values() if isinstance(v, str)), "")
            for r in same:
                if first and first[:30] in (r.get("b") or ""):
                    return r
        except (ValueError, AttributeError):
            pass
    if same:
        return same[-1]
    bare = urllib.parse.unquote(path.split("?")[0])
    for r in reversed(recs):
        if r["m"] == method == "GET" and urllib.parse.unquote(_path(r["u"]).split("?")[0]) == bare:
            return r
    return None


def handler(route, request):
    url, base = request.url, CFG["base"]
    if url.startswith(base + CFG["api_prefix"]):
        rec = find_record(request.method, url, request.post_data)
        for key, secs in CFG["delay"].items():
            if key in url:
                time.sleep(secs)
        if rec is None:
            print("MISSING", request.method, url, flush=True)
            return route.fulfill(status=404, body="{}", content_type="application/json")
        return route.fulfill(status=rec.get("s", 200), body=rec["t"], content_type="application/json")
    if url.startswith(base):
        p = urllib.parse.urlparse(url).path
        if p in ("", "/"):
            p = "/index.html"
        fp = os.path.join(CFG["site"], urllib.parse.unquote(p).lstrip("/"))
        if os.path.isfile(fp):
            ct = mimetypes.guess_type(fp)[0] or "application/octet-stream"
            if fp.endswith(".woff2"):
                ct = "font/woff2"
            elif ct.startswith("text/") or ct.endswith(("javascript", "json")):
                ct += "; charset=utf-8"  # saved pages often lack <meta charset>
            with open(fp, "rb") as fh:
                return route.fulfill(status=200, body=fh.read(), content_type=ct)
        print("NOFILE", url, flush=True)
        return route.fulfill(status=404, body="")
    return route.abort()  # third-party requests (analytics etc.) are dropped


def open_page(pw, width=1280, height=720, scale=1.5, freeze_motion=True):
    args = ["--font-render-hinting=none", "--disable-lcd-text"]
    exe = os.environ.get("CHROME_PATH")
    browser = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
    page = ctx.new_page()
    page.route("**/*", handler)
    page.goto(CFG["base"] + "/", wait_until="networkidle")
    if freeze_motion:
        page.add_style_tag(content=NO_MOTION_CSS)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    return browser, page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", required=True, help="folder with the saved page and assets")
    ap.add_argument("--log", required=True, help="api_log.json from fetch_recorder.js")
    ap.add_argument("--base", required=True, help="the app's origin, e.g. https://app.example.com")
    ap.add_argument("--shot", default="replay_test.jpg", help="screenshot to write")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--scale", type=float, default=1.5, help="device scale factor (1.5 → 1080p from 720p)")
    ap.add_argument("--delay", action="append", default=[], metavar="ROUTE=SECS",
                    help="hold responses whose URL contains ROUTE, e.g. ask=1.2")
    a = ap.parse_args()
    delay = {k: float(v) for k, v in (d.split("=", 1) for d in a.delay)}
    configure(a.site, a.log, a.base, delay)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser, page = open_page(pw, a.width, a.height, a.scale)
        page.screenshot(path=a.shot, type="jpeg", quality=92)
        browser.close()
    print("wrote", a.shot)


if __name__ == "__main__":
    main()
