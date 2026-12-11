#!/usr/bin/env python3
"""Build viewer/data.json from the Claude Design files under design/.

Canvases (Claude Design format: project/canvas.json + one .dc.html per frame):
  app/project/canvas.json      -> App      (frame ids "app/<file name>"): iPhone as built, iPad today, iPad proposal
  website/project/canvas.json  -> Website  (frame ids "web/<file name>"), skipped while it has no frames
Design System cards: the @dsCard marker on the first line of system/project/components/*/preview.html.

  python3 design/tools/build_data.py [<commit>] [<branch>]
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args):
    try:
        return subprocess.run(["git", "-C", ROOT, *args], check=True, capture_output=True, text=True).stdout.strip()
    except Exception:
        return "unknown"


commit = sys.argv[1] if len(sys.argv) > 1 else git("rev-parse", "--short", "HEAD")
branch = sys.argv[2] if len(sys.argv) > 2 else git("rev-parse", "--abbrev-ref", "HEAD")
CANVASES = [("app", "App", "app/project"), ("web", "Website", "website/project")]

pages, nboards, nsections, nnotes = [], 0, 0, 0
for cid, cname, folder in CANVASES:
    path = os.path.join(ROOT, folder, "canvas.json")
    if not os.path.exists(path):
        continue
    canvas = json.load(open(path, encoding="utf-8"))
    if not canvas.get("boards"):
        continue
    cpages = canvas.get("pages") or [{"id": "main", "name": "Canvas"}]
    first = cpages[0]["id"]
    notes = list(canvas.get("notes", {}).values())
    for pg in cpages:
        pid = pg["id"]
        on = lambda item: (item.get("page") or first) == pid
        sections = sorted(
            ({"title": n["text"], "x": n["x"], "y": n["y"], "maxW": n.get("maxW")} for n in notes if on(n) and n.get("kind") == "title1"),
            key=lambda s: s["y"],
        )
        stickies = [
            {"x": n["x"], "y": n["y"], "w": n.get("w", 640), "text": n["text"], "fill": n.get("fill", "blue")}
            for n in notes if on(n) and n.get("kind") is None and "text" in n
        ]

        def section_of(y):
            cur = None
            for s in sections:
                if s["y"] <= y:
                    cur = s["title"]
            return cur or "Index"

        boards = []
        for name in canvas["order"]:
            b = canvas["boards"][name]
            if not on(b):
                continue
            stem = re.sub(r"\.dc\.html$", "", name)
            boards.append({"id": f"{cid}/{stem}", "name": stem, "file": f"{folder}/{name}", "title": b.get("title", stem),
                           "x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"], "section": section_of(b["y"])})
        if not boards:
            continue
        pages.append({"id": f"{cid}-{pid}", "canvas": cid, "canvasName": cname, "name": pg["name"], "boards": boards,
                      "sections": sections, "notes": stickies})
        nboards += len(boards); nsections += len(sections); nnotes += len(stickies)

comp_dir = os.path.join(ROOT, "system/project/components")
cards = []
for d in sorted(os.listdir(comp_dir)) if os.path.isdir(comp_dir) else []:
    prev = os.path.join(comp_dir, d, "preview.html")
    if not os.path.exists(prev):
        continue
    first_line = open(prev, encoding="utf-8").readline()
    group = re.search(r'group="([^"]*)"', first_line)
    sub = re.search(r'subtitle="([^"]*)"', first_line)
    h = re.search(r"height=(\d+)", first_line)
    readme = os.path.join(comp_dir, d, "README.md")
    cards.append({"id": d, "title": d, "group": group.group(1) if group else "Cover", "subtitle": sub.group(1) if sub else "",
                  "w": 960, "h": int(h.group(1)) if h else 600, "file": f"system/project/components/{d}/preview.html",
                  "readme": f"system/project/components/{d}/README.md" if os.path.exists(readme) else None})
group_order = ["Cover", "Foundations", "Navigation", "Controls", "Editor", "Home", "Lists", "Overlays", "iPad", "States"]
groups = []
for g in group_order + sorted({c["group"] for c in cards} - set(group_order)):
    items = [c for c in cards if c["group"] == g]
    if items:
        groups.append({"name": g, "cards": items})

data = {"title": "voio", "source": {"repo": "voio", "branch": branch, "commit": commit},
        "pages": pages, "ds": {"readme": "system/project/README.md", "groups": groups}}
os.makedirs(os.path.join(ROOT, "viewer"), exist_ok=True)
with open(os.path.join(ROOT, "viewer/data.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
print(f"{len(pages)} pages, {nboards} boards, {nsections} sections, {nnotes} notes, {len(cards)} cards")
