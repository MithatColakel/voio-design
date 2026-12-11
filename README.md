# voio · design

The design of the voio app and website, in Claude Design format, with a Figma-like viewer that GitHub Pages
can publish as it is (no build step, no dependencies). Same structure as the Securezone, Nutrivio and Control
Center design reviews.

## What is here

| Folder | What it holds |
| --- | --- |
| `app/project/` | The **app canvas**: `canvas.json` (pages, frame positions, section titles, notes) and one `.dc.html` per frame. Pages: **iPad · öneri** (the iPad design, opens first), **iPad · bugün** (what an iPad shows now) and **iPhone · mevcut** (simulator captures of today's app). |
| `app/assets/` | `shots/` simulator captures (JPEG at 2× points), `media/` stills and covers used by the iPad frames, `fonts/` Poppins (SIL OFL, `OFL.txt`). |
| `website/project/` | The **website canvas**, same format. Its frames show up as the *Website* page once it has any. |
| `system/project/` | The **Design System** page: `README.md` (the guide) and one card per part in `components/<Name>/preview.html` (+ `README.md` notes). |
| `index.html`, `viewer/` | The viewer. `viewer/data.json` is built from the canvases. |
| `tools/` | `build_data.py` (canvases → `viewer/data.json`), `render.py` (frame images for the viewer), `gen_app.py` (writes the app canvas), `gen_system.py` (writes the Design System page), `dc.py` / `parts.py` / `editor.py` / `inspectors.py` / `shell.py` (the parts both are drawn with), `peek.sh` (one frame → PNG), `extract_icons.py` (the app's icon set → `icons.json`), `check_public.py` (stops a publish that holds a secret). |

A frame is a plain HTML page in the Claude Design skeleton: it opens alone in any browser, and the same files
open as a canvas in Claude (a Design artifact), so the designs can be edited there and copied back.

## See it locally

```sh
cd design
python3 tools/build_data.py        # pages and frames → viewer/data.json
python3 tools/render.py            # frame images → shots/ (macOS: Google Chrome + sips)
python3 -m http.server 8765        # open http://localhost:8765
```

`shots/` and `viewer/data.json` are generated and not committed here (`design/.gitignore`); the published copy carries them.

## Change the app canvas

The iPad frames and the capture frames are written by `tools/gen_app.py` from shared parts (sidebar, top bar,
inspector, timeline...), so one change reaches every frame:

```sh
python3 design/tools/gen_app.py --captures <folder with iphone/ and ipad-today/>   # rewrites app/project/
python3 design/tools/gen_system.py                                                # rewrites system/project/
```

The capture folders hold the simulator PNGs and a `manifest.jsonl` (file, section, title, how, note); the notes become
the yellow stickies. Without `--captures` only the iPad proposal page is written.

Edit `gen_app.py`, not the generated `.dc.html` files, unless a frame was edited by hand in Claude.

## Publish (GitHub Pages)

The review copy lives in its own repository, published by GitHub Pages from `main` (`/`). `tools/publish.sh`
copies this folder at a commit into that checkout, runs `check_public.py`, builds the data and renders the images.
Then commit and push there. Pages updates in one to two minutes.

## Review

- Scroll or drag to move, Ctrl/⌘ + scroll or pinch to zoom, double-click a frame to open it at full size.
- **Comments:** press `C` and click a spot on a frame. Comments stay in your browser; *Comments › Copy all* gives
  a text with frame names and spots to paste into a task or a Trello card.
- **Links:** `#f=<frame>` selects a frame, `#open=<frame>` opens it, `#p=<page>` opens a page, `#ds=<card>` opens a
  Design System card. A frame id is `app/<file name without .dc.html>` (for example `#open=app/iPad-Editor-Landscape`),
  page ids are `app-ipad`, `app-ipad-today`, `app-iphone`, `web-<page>`.
