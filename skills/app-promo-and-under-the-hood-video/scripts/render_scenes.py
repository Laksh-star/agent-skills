#!/usr/bin/env python3
"""Film a composition page frame by frame: one MP4 per scene, then concat.

The page must expose:
  events()  -> {"scenes": [[id, seconds], ...], "starts": {id: t0}}
  render(t) -> draws the exact state at time t (no transitions, no wall clock)

Usage:
  python3 render_scenes.py composition.html --out build                # all scenes, 1080p
  python3 render_scenes.py composition.html --out build s3 s4          # re-render two scenes
  python3 render_scenes.py composition.html --out build --scale 2      # 4K
  python3 render_scenes.py composition.html --out build --still 12.5   # one full-size still
  python3 render_scenes.py composition.html --out build --vertical     # 1080x1920 page

Writes build/<id>.mp4 per scene and build/video.mp4 (silent). Set CHROME_PATH
to use a specific Chromium/Chrome binary.
"""
import argparse
import os
import subprocess
import sys


def launch(pw, w, h, scale):
    args = ["--allow-file-access-from-files", "--font-render-hinting=none"]
    exe = os.environ.get("CHROME_PATH")
    b = pw.chromium.launch(executable_path=exe, args=args) if exe else pw.chromium.launch(args=args)
    page = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
    return b, page


def encode_cmd(fps, crf, out):
    return ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
            "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-preset", "veryfast",
            "-pix_fmt", "yuv420p", "-r", str(fps), out]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", help="composition HTML file")
    ap.add_argument("scenes", nargs="*", help="scene ids to render (default: all)")
    ap.add_argument("--out", default="build")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--scale", type=float, default=1.0, help="2 for 4K from a 1920x1080 page")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--vertical", action="store_true", help="1080x1920 viewport")
    ap.add_argument("--still", type=float, action="append", help="write a JPEG still at this time and exit")
    a = ap.parse_args()

    w, h = (1080, 1920) if a.vertical else (1920, 1080)
    os.makedirs(a.out, exist_ok=True)
    url = "file://" + os.path.abspath(a.page)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, page = launch(pw, w, h, a.scale)
        page.goto(url)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(400)
        if a.still:
            for t in a.still:
                page.evaluate(f"render({t})")
                p = os.path.join(a.out, f"still_{t:07.2f}.jpg")
                page.screenshot(path=p, type="jpeg", quality=92)
                print("still", p)
            b.close()
            return
        info = page.evaluate("events()")
        order = [sid for sid, _ in info["scenes"]]
        for sid, dur in info["scenes"]:
            if a.scenes and sid not in a.scenes:
                continue
            t0, n = info["starts"][sid], round(dur * a.fps)
            tmp, final = os.path.join(a.out, f"{sid}.tmp.mp4"), os.path.join(a.out, f"{sid}.mp4")
            ff = subprocess.Popen(encode_cmd(a.fps, a.crf, tmp), stdin=subprocess.PIPE)
            for i in range(n):
                page.evaluate(f"render({t0 + i / a.fps + 1e-4})")
                ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() == 0:
                os.replace(tmp, final)
                print(sid, "done", n, "frames", flush=True)
            else:
                print(sid, "FAILED", flush=True)
                sys.exit(1)
        b.close()

    missing = [s for s in order if not os.path.isfile(os.path.join(a.out, f"{s}.mp4"))]
    if missing:
        print("not concatenated; missing scenes:", missing)
        return
    lst = os.path.join(a.out, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(os.path.join(a.out, s + '.mp4'))}'\n" for s in order)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", os.path.join(a.out, "video.mp4")], check=True)
    print("wrote", os.path.join(a.out, "video.mp4"))


if __name__ == "__main__":
    main()
