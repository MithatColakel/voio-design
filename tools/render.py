#!/usr/bin/env python3
"""Render the images the viewer shows (macOS). Run after tools/build_data.py.

  python3 tools/render.py

- Capture frames (a .dc.html that shows one image from <canvas>/assets/shots) are scaled from that image with
  `sips`: shots/micro (0.15x), shots/thumb (1x) and shots/full (2x).
- Other boards and the Design System cards are drawn by headless Google Chrome with a throwaway profile and no
  network use (file:// pages that load only local files), then scaled the same way.
"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
data = json.load(open(os.path.join(ROOT, "viewer/data.json")))
LEVELS = [("micro", 0.15, 60), ("thumb", 1, 78), ("full", 2, 84)]
profile = tempfile.mkdtemp(prefix="voio-dr-chrome-")


def sips_scale(src, dst, width, quality):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), "--resampleWidth", str(max(1, int(width))), src, "--out", dst],
                   check=True, capture_output=True)


def chrome_shot(file, w, h, out_png, scale=2):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}", "--no-first-run",
                    "--no-default-browser-check", "--disable-background-networking", "--disable-component-update", "--disable-sync",
                    "--disable-domain-reliability", "--disable-client-side-phishing-detection", "--no-pings", "--allow-file-access-from-files",
                    f"--force-device-scale-factor={scale}", f"--window-size={w},{h}", "--virtual-time-budget=4000",
                    f"--screenshot={out_png}", "file://" + os.path.join(ROOT, file)], check=True, capture_output=True, timeout=120)


def capture_of(board):
    html = open(os.path.join(ROOT, board["file"]), encoding="utf-8").read()
    imgs = re.findall(r'<img src="\.\./assets/shots/([^"]+)"', html)
    return os.path.normpath(os.path.join(ROOT, os.path.dirname(board["file"]), "../assets/shots", imgs[0])) if len(imgs) == 1 else None


tmp = tempfile.mkdtemp(prefix="voio-dr-png-")
try:
    shutil.rmtree(os.path.join(ROOT, "shots"), ignore_errors=True)
    n = 0
    for page in data["pages"]:
        for b in page["boards"]:
            src = capture_of(b)
            if src is None:
                src = os.path.join(tmp, "board.png")
                chrome_shot(b["file"], b["w"], b["h"], src)
            for lvl, f, q in LEVELS:
                sips_scale(src, os.path.join(ROOT, "shots", lvl, b["id"] + ".jpg"), b["w"] * f, q)
            n += 1
    print(f"boards: {n}")
    cards = [c for g in data["ds"]["groups"] for c in g["cards"]]
    for c in cards:
        png = os.path.join(tmp, c["id"] + ".png")
        chrome_shot(c["file"], c["w"], c["h"], png, scale=1)
        sips_scale(png, os.path.join(ROOT, "shots/ds", c["id"] + ".jpg"), c["w"], 84)
    print(f"ds: {len(cards)} cards")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.rmtree(profile, ignore_errors=True)
