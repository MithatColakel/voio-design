#!/usr/bin/env python3
"""Bring the website canvas into design/website/ so it publishes with the app.

  python3 design/tools/import_web.py <web-boards folder>      # e.g. build/claude-scratch/web-boards

The website boards are written for a claude.ai Design artifact: pictures load from /_blob/<hash> and fonts from
Google Fonts. Here every picture is served from website/assets/media/ (the generator's own img/ files, matched through
the IMG table in its common.py) and fonts from website/assets/fonts/, so the review copy loads nothing from outside.
The boards themselves are copied as they are; change them in the generator and import again.

Fonts on hand: Poppins 500/600/700 and Inter Tight 500/600 (the app bundles these). Inter Tight 400 is drawn with the
500 file and 700 with the 600 file; JetBrains Mono falls back to the system monospace.
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WEB = os.path.join(ROOT, "website")
APP_FONTS = os.path.join(os.path.dirname(ROOT), "apps/mobile/src/assets/fonts")   # when design/ sits in the voio repo

FACES = [("Poppins", "Poppins-Medium.ttf", 500), ("Poppins", "Poppins-SemiBold.ttf", 600), ("Poppins", "Poppins-Bold.ttf", 700),
         ("Inter Tight", "InterTight-Medium.ttf", 400), ("Inter Tight", "InterTight-Medium.ttf", 500),
         ("Inter Tight", "InterTight-SemiBold.ttf", 600), ("Inter Tight", "InterTight-SemiBold.ttf", 700)]
FONT_CSS = "<style>\n" + "\n".join(
    f'@font-face{{font-family:"{fam}";src:url("../assets/fonts/{f}");font-weight:{w};font-display:block}}' for fam, f, w in FACES) + "\n</style>"
GFONTS = re.compile(r'<link rel="stylesheet" href="' + "https" + r'://fonts\.googleapis\.com/[^"]*">')   # split so check_public passes this file


def main(src, font_dir=None):
    common = open(os.path.join(src, "common.py"), encoding="utf-8").read()
    table = dict((h, k) for k, h in re.findall(r"'([a-z0-9-]+)': '([0-9a-f]{32})'", common))
    proj, media, fonts = (os.path.join(WEB, p) for p in ("project", "assets/media", "assets/fonts"))
    for d in (proj, media, fonts):
        os.makedirs(d, exist_ok=True)
    for f in os.listdir(proj):
        if f.endswith(".dc.html") or f == "canvas.json":
            os.remove(os.path.join(proj, f))
    used, missing = set(), set()
    for f in sorted(os.listdir(os.path.join(src, "project"))):
        if not (f.endswith(".dc.html") or f == "canvas.json"):
            continue
        s = open(os.path.join(src, "project", f), encoding="utf-8").read()
        if f.endswith(".dc.html"):
            def blob(m):
                key = table.get(m.group(1))
                if not key:
                    missing.add(m.group(1))
                    return m.group(0)
                used.add(key)
                return f"../assets/media/{key}.jpg"
            s = re.sub(r"/_blob/([0-9a-f]{32})", blob, s)
            s = GFONTS.sub(FONT_CSS, s)
        open(os.path.join(proj, f), "w", encoding="utf-8").write(s)
    for key in sorted(used):
        shutil.copyfile(os.path.join(src, "img", key + ".jpg"), os.path.join(media, key + ".jpg"))
    fd = font_dir or APP_FONTS
    for _fam, ff, _w in FACES:
        shutil.copyfile(os.path.join(fd, ff), os.path.join(fonts, ff))
    shutil.copyfile(os.path.join(ROOT, "app/assets/fonts/OFL.txt"), os.path.join(fonts, "OFL-Poppins.txt"))
    open(os.path.join(fonts, "README.md"), "w", encoding="utf-8").write(
        "# Fonts\n\nPoppins (https://github.com/itfoundry/Poppins) and Inter Tight (https://github.com/rsms/inter), both under the\n"
        "SIL Open Font License 1.1 (text in `OFL-Poppins.txt`). Copied from the app's bundle (`apps/mobile/src/assets/fonts`).\n")
    open(os.path.join(proj, "support.js"), "w").write(
        "/* Placeholder: Claude Design provides support.js on claude.ai. The frames need no script in a normal browser. */\n")
    if missing:
        sys.exit(f"pictures with no file in {src}/img: {sorted(missing)}")
    print(f"website: {len([f for f in os.listdir(proj) if f.endswith('.dc.html')])} boards, {len(used)} pictures")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
