"""Shared helpers for writing Claude Design frames (.dc.html) and the canvas index.

A frame is one self-contained page in the Claude Design skeleton: it opens in claude.ai Design (support.js there)
and in any browser as plain static HTML (support.js here is a placeholder), so no {{holes}} and no scripts.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json"), encoding="utf-8"))

FONT_FACES = "\n".join(
    f'@font-face{{font-family:"Poppins";src:url("../assets/fonts/Poppins-{n}.ttf");font-weight:{w};font-display:block}}'
    for n, w in (("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700))
)


def esc(s):
    return html.escape(str(s), quote=True)


def icon(name, size=24, color="currentColor", label=None, style=""):
    """An icon from the app's own set (Figma 656:11030), the drawing that covers `size`."""
    if name not in ICONS:
        raise KeyError(f"icon {name!r} is not in the app's set")
    sizes = sorted(int(s) for s in ICONS[name])
    pick = next((s for s in sizes if s >= size), sizes[-1])
    g = ICONS[name][str(pick)]
    a11y = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    return (f'<svg width="{size}" height="{size}" viewBox="{g["vb"]}" fill="none" {a11y} '
            f'style="display:block;flex:none;color:{color};{style}">{g["d"]}</svg>')


def frame(title, w, h, body, css="", bg="#1C1C1C"):
    """One artboard: the Claude Design skeleton around `body` (a root fixed at w x h)."""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
{FONT_FACES}
body{{margin:0;background:{bg}}}
a{{color:inherit;text-decoration:none}}
button{{font-family:inherit;font-size:inherit;color:inherit;border:0;background:none;padding:0;margin:0;cursor:pointer;text-align:inherit}}
input{{font-family:inherit}}
{css}
</style>
</helmet>
<div style="position: relative; width: {w}px; height: {h}px; overflow: hidden; background: {bg}; font-family: 'Poppins', -apple-system, system-ui, sans-serif; color: #FFFFFF; -webkit-font-smoothing: antialiased">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview": {{"width": {w}, "height": {h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
"""


def capture_frame(title, w, h, shot, note_bg="#000000"):
    """A frame that shows one simulator capture (design/app/assets/shots/<shot>) at the device's point size."""
    body = f'<img src="../assets/shots/{esc(shot)}" alt="{esc(title)}" style="display:block;width:{w}px;height:{h}px">'
    return frame(title, w, h, body, bg=note_bg)


class Canvas:
    """Builds project/canvas.json in the Claude Design index format (v3)."""

    def __init__(self, title, pages, launch_page, created_at):
        self.data = {"v": 3, "createdOnFiles": {"v": 1, "at": created_at}, "title": title,
                     "launch": {"view": "canvas", "page": launch_page}, "pages": pages,
                     "boards": {}, "order": [], "notes": {}, "designSystems": []}

    def board(self, file, x, y, w, h, page, title):
        assert re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.dc\.html", file), file
        assert file not in self.data["boards"], file
        self.data["boards"][file] = {"x": x, "y": y, "w": w, "h": h, "page": page, "title": title}
        self.data["order"].append(file)

    def title(self, nid, x, y, text, page, max_w):
        self.data["notes"][nid] = {"x": x, "y": y, "text": text, "kind": "title1", "maxW": max_w, "page": page}

    def sticky(self, nid, x, y, text, page, w=640, fill="blue", size="l"):
        self.data["notes"][nid] = {"x": x, "y": y, "text": text, "w": w, "page": page, "fill": fill, "size": size}

    def write(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=1)
