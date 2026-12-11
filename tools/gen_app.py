#!/usr/bin/env python3
"""Write the app canvas (design/app/project/): pages iPhone · as built, iPad · today, iPad · proposal.

  python3 design/tools/gen_app.py [--captures <folder with iphone/ and ipad-today/ captures + manifest.jsonl>]

Without --captures the capture pages are rebuilt from the committed app/assets/shots/<page>/ JPEGs and manifests.

iPad proposal frames are drawn from the shared parts in parts.py / editor.py / inspectors.py / shell.py, so a change
there reaches every frame. Capture frames show one image from app/assets/shots/.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dc import frame, capture_frame, Canvas, esc, icon  # noqa: E402
from parts import C, CSS, status_bar, window_controls, home_indicator, box, note_pin  # noqa: E402
import editor as ed  # noqa: E402
import inspectors as ins  # noqa: E402
import shell as sh  # noqa: E402
from parts import seg, dot, sq_btn, round_btn  # noqa: E402

ROOT = os.path.dirname(HERE)
PROJ = os.path.join(ROOT, "app/project")
SHOTS = os.path.join(ROOT, "app/assets/shots")

LW, LH = 1210, 834      # iPad Pro 11-inch (M5), landscape, points
PW, PH = 834, 1210      # portrait
FRAMES = {}             # file -> (html, w, h, title)


def add(name, title, w, h, body, bg=C["stage"]):
    FRAMES[f"{name}.dc.html"] = (frame(title, w, h, body, css=CSS, bg=bg), w, h, title)


def chrome(w, h, dark=True):
    return status_bar(w, dark) + window_controls() + home_indicator(w, h)


# ================================================================================================================
# Editor · landscape (1210 x 834): top bar 56 · rail 84 · preview + transport + timeline · inspector 320
# ================================================================================================================
RAIL_W, INS_W = 84, 320
TOP_Y, BODY_Y = 24, 80
PV_H, TR_H = 436, 44


def editor_landscape(name, title, active=None, inspector=None, select=None, overlay="", timeline_kw=None,
                     playing=False, extra="", ins_title=None, ins_icon=None, tabs=None, tab_on=None, footer=None, sub=None):
    cw = LW - RAIL_W - (INS_W if inspector else 0)
    body = chrome(LW, LH)
    body += ed.topbar(LW, inspector_on=bool(inspector))
    body += ed.rail(0, BODY_Y, RAIL_W, LH - BODY_Y, active)
    pv, (vx, vy, vw, vh) = ed.preview(RAIL_W, BODY_Y, cw, PV_H, overlay=overlay(vw_h(PV_H)) if callable(overlay) else overlay)
    body += pv
    body += ed.transport(RAIL_W, BODY_Y + PV_H, cw, TR_H, playing=playing)
    tl_y = BODY_Y + PV_H + TR_H
    body += ed.timeline(RAIL_W, tl_y, cw, LH - tl_y, select=select, **(timeline_kw or {}))
    if inspector:
        body += ed.inspector(LW - INS_W, BODY_Y, INS_W, LH - BODY_Y, ins_title, inspector, tabs=tabs, tab_on=tab_on,
                             icon_name=ins_icon, footer=footer, subtitle=sub)
    body += extra
    add(name, title, LW, LH, body)


def vw_h(pv_h, pad=16):
    vh = pv_h - 2 * pad
    return round(vh * 9 / 16), vh


def editors():
    editor_landscape("iPad-Editor-Landscape", "Editor · landscape · nothing selected", inspector=ins.project(),
                     ins_title="Project", ins_icon="edit-studio")
    sel = lambda wh: ed.clip_selection(*wh)
    editor_landscape("iPad-Editor-Clip", "Editor · a clip selected · Clip tab", inspector=ins.clip(), select="clip",
                     overlay=sel, ins_title="Clip 1", ins_icon="video", tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Clip",
                     sub="0:00 – 0:09.6 · from your library")
    editor_landscape("iPad-Editor-Adjust", "Editor · a clip selected · Adjust tab", inspector=ins.adjust(), select="clip",
                     overlay=sel, ins_title="Clip 1", ins_icon="video", tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Adjust",
                     footer='<span class="btn-s" style="flex: 1">Reset</span><span class="btn-g" style="flex: 1">Done</span>')
    editor_landscape("iPad-Editor-Filters", "Editor · a clip selected · Filters tab", inspector=ins.filters(), select="clip",
                     overlay=sel, ins_title="Clip 1", ins_icon="video", tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Filters")
    txt = lambda wh: ed.text_overlay(*wh)
    editor_landscape("iPad-Editor-Text", "Editor · Text", active="Text", inspector=ins.text(), select="text", overlay=txt,
                     ins_title="Text", ins_icon="text", footer='<span class="btn-s" style="flex: 1">Delete</span><span class="btn-g" style="flex: 1">Done</span>')
    editor_landscape("iPad-Editor-Captions", "Editor · Captions · look", active="Captions", inspector=ins.caption_looks(), select="caption", overlay=lambda wh: ed.caption_box(*wh),
                     ins_title="Captions", ins_icon="captions", tabs=["Look", "Words", "Timing"], tab_on="Look",
                     footer='<span class="btn-s" style="flex: 1">Hide all</span><span class="btn-g" style="flex: 1">Apply to all</span>')
    editor_landscape("iPad-Editor-CaptionWords", "Editor · Captions · words", active="Captions", inspector=ins.caption_words(), select="caption", overlay=lambda wh: ed.caption_box(*wh),
                     ins_title="Captions", ins_icon="captions", tabs=["Look", "Words", "Timing"], tab_on="Words")
    editor_landscape("iPad-Editor-Sound", "Editor · Sound", active="Sound", inspector=ins.sound(), select="audio",
                     ins_title="Sound", ins_icon="music", timeline_kw=dict(voiceover=True))
    editor_landscape("iPad-Editor-Dubbing", "Editor · Dubbing", active="Dubbing", inspector=ins.dubbing(),
                     ins_title="Dubbing", ins_icon="waveform", timeline_kw=dict(dub=True),
                     footer=f'<span class="btn-g" style="flex: 1">Create dub {ed.credit_badge("42")}</span>')
    cuts = [(1.9, 2.4, "remove"), (5.5, 6.3, "remove"), (8.8, 9.5, "remove"), (11.0, 11.6, "keep"), (13.9, 15.2, "remove"), (17.2, 17.8, "remove")]
    editor_landscape("iPad-Editor-TrimCut", "Editor · Trim/Cut (AI)", active="Trim/Cut", inspector=ins.trim_cut(),
                     ins_title="Trim/Cut", ins_icon="ai-trim", timeline_kw=dict(cut_regions=cuts, playhead=5.9),
                     footer=f'<span class="btn-s" style="flex: 1">Keep all</span><span class="btn-g" style="flex: 1.6; background: {C["red"]}; color: #FFFFFF">Remove 5 · −4.0 s</span>')



# ================================================================================================================
# Editor · portrait (834 x 1210), export, menu bar, compact window
# ================================================================================================================
P_PV_H = 640


def editor_portrait(name, title, inspector=None, select=None, overlay="", **ikw):
    cw = PW - RAIL_W
    body = chrome(PW, PH)
    body += ed.topbar(PW, inspector_on=bool(inspector))
    body += ed.rail(0, BODY_Y, RAIL_W, PH - BODY_Y, ikw.pop("active", None))
    pv, _ = ed.preview(RAIL_W, BODY_Y, cw, P_PV_H, overlay=overlay(vw_h(P_PV_H)) if callable(overlay) else overlay)
    body += pv
    body += ed.transport(RAIL_W, BODY_Y + P_PV_H, cw, TR_H)
    tl_y = BODY_Y + P_PV_H + TR_H
    body += ed.timeline(RAIL_W, tl_y, cw, PH - tl_y, select=select, t0=0, t1=16, voiceover=True, add_row=True)
    if inspector:
        # portrait: the inspector floats over the preview's right side; the timeline stays whole underneath
        ih = P_PV_H - 24
        body += (f'<div style="position: absolute; left: {PW-INS_W-12}px; top: {BODY_Y+12}px; width: {INS_W}px; height: {ih}px; border-radius: 20px; overflow: hidden; '
                 f'box-shadow: 0 20px 60px #000C, 0 0 0 1px #FFFFFF14; z-index: 25">'
                 + ed.inspector(0, 0, INS_W, ih, ikw.get("ins_title"), inspector, tabs=ikw.get("tabs"), tab_on=ikw.get("tab_on"),
                                icon_name=ikw.get("ins_icon"), subtitle=ikw.get("sub")) + '</div>')
    add(name, title, PW, PH, body)


def export_sheet(w, h):
    lw = 330
    vh = h - 120; vw = round(vh * 9 / 16)
    left = (f'<div style="position: absolute; left: 0; top: 0; width: {lw}px; height: {h}px; background: {C["stage"]}">'
            f'<div style="position: absolute; left: {(lw-vw)/2}px; top: 40px; width: {vw}px; height: {vh}px">'
            f'<img src="{ed.MEDIA}/main-2.jpg" alt="Export preview" style="width: 100%; height: 100%; object-fit: cover; border-radius: 6px">'
            f'<span style="position: absolute; inset: -3px; border: 2px solid {C["accent"]}; border-radius: 8px"></span></div>'
            f'<div style="position: absolute; left: 0; top: {h-62}px; width: {lw}px; text-align: center; font-size: 12px; color: {C["text3"]}">Export Preview · 1080 x 1920</div></div>')
    presets = [("tiktok", "TikTok", "9:16"), ("instagram", "IG Reels", "9:16"), ("instagram", "IG Story", "9:16"), ("youtube", "YT Shorts", "9:16"),
               ("instagram", "IG Post", "1:1"), ("youtube", "YT Landscape", "16:9")]
    cells = ""
    for i, (ic, label, r) in enumerate(presets):
        on = i == 0
        cells += (f'<div style="height: 64px; border-radius: 13px; background: {C["a10"] if on else C["tile"]}; border: 1px solid {C["accent"] if on else C["line"]}; box-sizing: border-box; '
                  f'display: flex; align-items: center; gap: 10px; padding: 0 12px">{icon(ic, 22, C["accent"] if on else C["text"])}'
                  f'<div><div style="font-size: 13px; font-weight: 500; color: {C["accent"] if on else C["text2"]}">{label}</div><div style="font-size: 11px; color: {C["text3"]}">{r}</div></div></div>')
    rw = w - lw - 56
    ai = "".join(f'<span class="chip on" style="height: 28px">{icon("check-circle", 14, C["accent"])}{t}</span>' for t in ("AI Zoom", "AI Trim/Cut"))
    right = (f'<div style="position: absolute; left: {lw+28}px; top: 0; width: {rw}px; height: {h}px">'
             f'<div style="font-size: 20px; font-weight: 600; margin-top: 24px">Export</div>'
             f'<div class="lbl" style="margin-top: 20px">Export Ratio</div><div style="font-size: 12px; color: {C["text3"]}; margin: 4px 0 10px">Choose the platform format for your final video.</div>'
             f'<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px">{cells}</div>'
             f'<div style="display: flex; gap: 16px; margin-top: 20px"><div style="flex: 1"><div class="lbl" style="margin-bottom: 8px">Frame Fill</div>{seg(["Fit", "Fill"], "Fill")}</div>'
             f'<div style="flex: 1"><div class="lbl" style="margin-bottom: 8px">Resolution</div>{seg(["720p", "1080p"], "1080p")}</div></div>'
             f'<div class="lbl" style="margin-top: 20px; margin-bottom: 8px">Applied AI Features</div><div style="display: flex; gap: 8px">{ai}</div>'
             f'<div style="display: flex; justify-content: space-between; margin-top: 18px; font-size: 13px; color: {C["text3"]}"><span>Format</span><span style="color: {C["text2"]}">MP4 · H.264</span></div>'
             f'<span class="btn-g" style="position: absolute; left: 0; bottom: 24px; width: {rw}px; height: 50px; font-size: 16px">{icon("share", 18, C["on"])}Export Video</span>'
             f'<div style="position: absolute; left: 0; bottom: 84px; width: {rw}px; text-align: center; font-size: 12px; color: {C["text3"]}">or press <span class="kbd">⌘E</span> again</div></div>'
             f'<button type="button" aria-label="Close" style="position: absolute; right: 16px; top: 18px; width: 32px; height: 32px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button>')
    return left + right


def menu_bar(W, menus, open_menu, open_items, x_open):
    bar = "".join(f'<span style="padding: 0 9px; height: 24px; display: flex; align-items: center; border-radius: 6px; {"background: #FFFFFF26;" if m == open_menu else ""} font-weight: {600 if m == "Voio" else 500}">{m}</span>' for m in menus)
    out = (f'<div style="position: absolute; left: 0; top: 0; width: {W}px; height: 30px; background: #1C1C1EF0; backdrop-filter: blur(20px); display: flex; align-items: center; padding-left: 96px; gap: 2px; font-size: 13px; color: {C["text"]}; z-index: 80; border-bottom: 1px solid #FFFFFF14">{bar}</div>')
    rows = ""
    for it in open_items:
        if it == "-":
            rows += f'<div style="height: 1px; margin: 5px 10px; background: #FFFFFF1F"></div>'
            continue
        label, key, *st = it
        hi = st and st[0] == "hi"
        dis = st and st[0] == "dis"
        rows += (f'<div style="height: 26px; margin: 0 5px; padding: 0 10px; border-radius: 6px; display: flex; align-items: center; justify-content: space-between; font-size: 13px; '
                 f'{"background: #0A84FF; color: #FFF;" if hi else ""} color: {"#FFFFFF" if hi else (C["ph"] if dis else C["text"])}"><span>{label}</span><span style="opacity: .75; letter-spacing: .04em">{key}</span></div>')
    out += f'<div role="menu" style="position: absolute; left: {x_open}px; top: 32px; width: 250px; padding: 5px 0; border-radius: 10px; background: #2C2C2EF7; box-shadow: 0 16px 50px #000C, 0 0 0 1px #FFFFFF1A; z-index: 81">{rows}</div>'
    return out


def compact_editor(w, h):
    """A narrow window (Split View, Stage Manager, Slide Over): below 700 pt the iPhone layout comes back, unchanged."""
    out = status_bar(w) + window_controls()
    out += (f'<div style="position: absolute; left: 0; top: 24px; width: {w}px; height: 52px; display: flex; align-items: center; justify-content: flex-end; gap: 8px; padding: 0 14px; box-sizing: border-box">'
            f'<span style="margin-right: auto; margin-left: 82px">{round_btn("chevron-left", 36, label="Back to your projects", isz=18)}</span>{sq_btn("undo", label="Undo")}{sq_btn("redo", label="Redo", color=C["text3"])}<span class="btn-g" style="height: 36px; padding: 0 14px; font-size: 14px; margin-left: 6px">{icon("share", 16, C["on"])}Export</span></div>')
    pv, _ = ed.preview(0, 76, w, 330)
    out += pv
    out += ed.transport(0, 406, w, 44)
    out += ed.timeline(0, 450, w, h - 450 - 96, toolbar=False, t0=0, t1=10, header_w=40, rows=("media", "caption", "audio"))
    tools = [("plus", "Add"), ("captions", "Captions"), ("zoom", "Auto Zoom"), ("ai-trim", "Trim/Cut"), ("censor", "Censor"), ("denoise", "Denoise"), ("waveform", "Dubbing")]
    cells = ""
    for i, (n, l) in enumerate(tools):
        if i == 0:
            cells += f'<span style="width: 46px; height: 46px; border-radius: 50%; background: {C["accent"]}; display: flex; align-items: center; justify-content: center; flex: none; margin: 0 8px">{icon("plus", 22, C["on"])}</span>'
            continue
        cells += f'<div style="width: 74px; flex: none; display: flex; flex-direction: column; align-items: center; gap: 4px">{icon(n, 22)}<span style="font-size: 10.5px; color: {C["text2"]}">{l}</span></div>'
    out += box(0, h - 96, w, 96, f'<div style="display: flex; align-items: center; height: 70px; padding-left: 10px; overflow: hidden">{cells}</div>', background=C["bg"], border_top=f"1px solid {C['line2']}", box_sizing="border-box")
    out += home_indicator(w, h)
    return out


def editors_more():
    editor_portrait("iPad-Editor-Portrait", "Editor · portrait · nothing selected")
    sel = lambda wh: ed.clip_selection(*wh)
    editor_portrait("iPad-Editor-Portrait-Clip", "Editor · portrait · a clip selected, inspector floats", inspector=ins.clip(), select="clip",
                    overlay=sel, ins_title="Clip 1", ins_icon="video", tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Clip",
                    sub="0:00 – 0:09.6 · from your library")
    # export sheet over the editor
    base = FRAMES["iPad-Editor-Landscape.dc.html"]
    body = chrome(LW, LH) + ed.topbar(LW) + ed.rail(0, BODY_Y, RAIL_W, LH - BODY_Y)
    pv, _ = ed.preview(RAIL_W, BODY_Y, LW - RAIL_W - INS_W, PV_H); body += pv
    body += ed.transport(RAIL_W, BODY_Y + PV_H, LW - RAIL_W - INS_W, TR_H)
    body += ed.timeline(RAIL_W, BODY_Y + PV_H + TR_H, LW - RAIL_W - INS_W, LH - BODY_Y - PV_H - TR_H)
    body += ed.inspector(LW - INS_W, BODY_Y, INS_W, LH - BODY_Y, "Project", ins.project(), icon_name="edit-studio")
    body += sh.dim(LW, LH) + sh.form_sheet(LW, LH, 880, 640, export_sheet(880, 640))
    add("iPad-Editor-Export", "Editor · Export (⌘E), a form sheet", LW, LH, body)
    # menu bar
    body = status_bar(LW) + home_indicator(LW, LH) + ed.topbar(LW, y=30) + ed.rail(0, BODY_Y + 6, RAIL_W, LH - BODY_Y - 6)
    cw = LW - RAIL_W - INS_W
    pv, _ = ed.preview(RAIL_W, BODY_Y + 6, cw, PV_H - 6); body += pv
    body += ed.transport(RAIL_W, BODY_Y + PV_H, cw, TR_H)
    body += ed.timeline(RAIL_W, BODY_Y + PV_H + TR_H, cw, LH - BODY_Y - PV_H - TR_H, select="clip")
    body += ed.inspector(LW - INS_W, BODY_Y + 6, INS_W, LH - BODY_Y - 6, "Clip 1", ins.clip(), tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Clip", icon_name="video")
    items = [("Split at Playhead", "⌘B", "hi"), ("Duplicate", "⌘D"), ("Delete", "⌫"), "-", ("Trim Start to Playhead", "⌥["), ("Trim End to Playhead", "⌥]"), "-",
             ("Speed…", "⌘R"), ("Reverse", ""), ("Detach Audio", "⌃⌘S"), "-", ("Add Transition", "⌘T"), ("Replace Media…", "", "dis")]
    body += menu_bar(LW, ["Voio", "File", "Edit", "Clip", "Captions", "View", "Window", "Help"], "Clip", items, 222)
    add("iPad-Editor-MenuBar", "Editor · menu bar, Clip menu (pointer at the top edge)", LW, LH, body)
    add("iPad-Editor-Compact", "Editor · compact window, 600 pt (Split View / Stage Manager)", 600, LH, compact_editor(600, LH))


# ================================================================================================================
# Shell: Home, sidebar pages, sheets
# ================================================================================================================
def shell_frames():
    add("iPad-Home-Landscape", "Home · landscape · sidebar shown", LW, LH, chrome(LW, LH) + sh.home(LW, LH), bg=C["bg"])
    add("iPad-Home-Portrait", "Home · portrait · sidebar hidden", PW, PH, chrome(PW, PH) + sh.home(PW, PH, sidebar_on=False, ideas_cols=3), bg=C["bg"])
    ghost = (f'<div aria-hidden="true" style="position: absolute; left: 1062px; top: 112px; width: 92px; height: 150px; transform: rotate(-6deg); z-index: 70">'
             f'<img src="{ed.MEDIA}/talk-23.jpg" alt="" style="width: 92px; height: 150px; object-fit: cover; border-radius: 10px; box-shadow: 0 14px 40px #000C">'
             f'<span style="position: absolute; right: -10px; top: -10px; width: 26px; height: 26px; border-radius: 50%; background: #34C759; display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 600; color: #FFF">+</span></div>')
    add("iPad-Home-Drop", "Home · a video dragged in from Photos", LW, LH, chrome(LW, LH) + sh.home(LW, LH, dropping=True) + ghost, bg=C["bg"])
    # All tools page
    x0 = sh.SIDEBAR_W; cw = LW - x0
    body = chrome(LW, LH) + sh.sidebar(LH, active="All tools")
    body += box(x0 + 24, 84, 600, 40, f'<span class="h1">All tools</span><span style="margin-left: 10px; padding: 2px 9px; border-radius: 100px; background: {C["tile"]}; font-size: 13px; color: {C["text3"]}; vertical-align: 6px">11</span>')
    body += sh.all_tools(x0 + 24, 140, cw - 48, cols=3)
    add("iPad-AllTools", "All tools · a sidebar page", LW, LH, body, bg=C["bg"])
    # Projects page + context menu
    body = chrome(LW, LH) + sh.sidebar(LH, active=None, projects_on="See all")
    body += box(x0 + 24, 84, cw - 48, 40, f'<div style="display: flex; align-items: center; gap: 12px"><span class="h1">Your Projects</span>'
                f'<div style="margin-left: auto; width: 260px; height: 38px; border-radius: 11px; background: {C["stage"]}; display: flex; align-items: center; gap: 8px; padding: 0 12px; box-sizing: border-box">{icon("search", 16, C["text3"])}<span style="font-size: 13.5px; color: {C["ph"]}">Search projects</span></div>'
                f'{seg(["Grid", "List"], "Grid", 130)}</div>')
    body += sh.project_grid(x0 + 24, 148, cw - 48, cols=5, menu_on="Gym vlog")
    menu = [("Open in Editor", "edit-studio"), ("Rename", "edit"), ("Duplicate", "duplicate"), "-", ("Save to Photos", "save-to-folder"), ("Share video", "share"),
            ("Copy Transcript", "copy"), ("Social Post", "social-share"), "-", ("Delete Project", "delete", "red")]
    body += f'<div aria-hidden="true" style="position: absolute; inset: 0; background: #00000066; z-index: 55"></div>'
    body += f'<div style="position: absolute; inset: 0; z-index: 56">{sh.project_grid(x0 + 24, 148, cw - 48, cols=5, menu_on="Gym vlog", only="Gym vlog")}</div>'
    body += sh.context_menu(x0 + 24 + 180, 452, menu)
    add("iPad-Projects", "Your Projects · a sidebar page, a project's menu", LW, LH, body, bg=C["bg"])
    # Settings popover
    body = chrome(LW, LH) + sh.home(LW, LH)
    body += sh.popover(sh.SIDEBAR_W + 10, 150, 380, 664, sh.settings_panel(380), arrow="left", ax=LH - 41 - 150 - 9)
    add("iPad-Settings", "Settings · a popover from the account row", LW, LH, body, bg=C["bg"])
    # Help side panel
    body = chrome(LW, LH) + sh.home(LW, LH, pill=False)
    body += (f'<div role="complementary" style="position: absolute; left: {LW-400}px; top: 24px; width: 400px; height: {LH-24}px; background: {C["bg"]}; border-left: 1px solid {C["line2"]}; '
             f'box-shadow: -20px 0 50px #0008; z-index: 30">{sh.help_panel(400, LH-24)}</div>')
    add("iPad-Help", "Help · a side panel; Home stays usable", LW, LH, body, bg=C["bg"])
    # Idea sheet
    body = chrome(LW, LH) + sh.home(LW, LH) + sh.dim(LW, LH) + sh.form_sheet(LW, LH, 760, 600, sh.idea_sheet(760, 600))
    add("iPad-IdeaSheet", "Video idea · a two-pane form sheet", LW, LH, body, bg=C["bg"])


def flows():
    # Quick Edit set-up as one two-pane sheet: no Video → Settings → Create steps to page through
    w, h = 1000, 720
    vh = h - 150; vw = round(vh * 9 / 16)
    left = (f'<div style="position: absolute; left: 0; top: 0; width: 470px; height: {h}px; background: {C["stage"]}">'
            f'<img src="{ed.MEDIA}/main-0.2.jpg" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: blur(22px) brightness(.4)">'
            f'<img src="{ed.MEDIA}/main-2.jpg" alt="Your video" style="position: absolute; left: {(470-vw)/2}px; top: 70px; width: {vw}px; height: {vh}px; object-fit: cover; border-radius: 10px; box-shadow: 0 0 0 2px #FFFFFFCC">'
            f'<span style="position: absolute; left: 20px; top: 20px; padding: 3px 10px; border-radius: 8px; background: #000000A6; font-size: 12px">0:07</span>'
            f'<span class="btn-s" style="position: absolute; right: 20px; top: 16px; height: 34px; font-size: 13px">Change clip</span></div>')
    tiles = [("ai-trim", "Trim", "Balanced", True), ("scale", "Format", "9:16 Fill", False), ("zoom", "Zoom", "Balanced", True),
             ("captions", "Captions", "Lime Pill", True), ("waveform", "Dubbing", "Off", False), ("share", "Export", "TikTok 1080p", False)]
    cells = ""
    for n, t, v, on in tiles:
        cells += (f'<div style="height: 96px; border-radius: 14px; background: {C["card"]}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; position: relative">'
                  f'{icon(n, 22, C["text"])}<span style="font-size: 13.5px; font-weight: 500; margin-top: 4px">{t}</span>'
                  f'<span style="font-size: 11.5px; color: {C["text3"]}; display: flex; align-items: center; gap: 5px">{dot(C["accent"], 5) if on else ""}{v}</span>'
                  f'<span style="position: absolute; right: 10px; top: 8px; color: {C["text3"]}">›</span></div>')
    rx = 470 + 32; rw = w - rx - 32
    steps = "".join(f'<span style="display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: {C["accent"] if i < 2 else C["text3"]}">'
                    f'<span style="width: 18px; height: 18px; border-radius: 50%; border: 1.5px solid currentColor; display: flex; align-items: center; justify-content: center; font-size: 10px">{"✓" if i == 0 else i+1}</span>{s}</span>'
                    for i, s in enumerate(("Video", "Settings", "Create")))
    right = (f'<div style="position: absolute; left: {rx}px; top: 0; width: {rw}px; height: {h}px">'
             f'<div style="display: flex; gap: 22px; margin-top: 26px">{steps}</div>'
             f'<div style="display: flex; align-items: center; gap: 6px; margin-top: 24px; font-size: 12.5px; color: {C["text3"]}">{sh.tool_icon("quick", 16)}Quick Edit</div>'
             f'<div style="font-size: 26px; line-height: 34px; font-weight: 600; margin-top: 6px">Set up your AI edit</div>'
             f'<div style="display: flex; justify-content: space-between; margin: 26px 0 12px; font-size: 13px; color: {C["text3"]}"><span>AI tools</span><span>3 of 4 AI tools on</span></div>'
             f'<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px">{cells}</div>'
             f'<div style="position: absolute; left: 0; bottom: 92px; width: {rw}px; text-align: center; font-size: 12px; color: {C["text3"]}">The editor opens as soon as it\'s built.</div>'
             f'<span class="btn-g" style="position: absolute; left: 0; bottom: 28px; width: {rw}px; height: 52px; font-size: 16px">Build My Video</span></div>'
             f'<button type="button" aria-label="Close" style="position: absolute; right: 18px; top: 18px; width: 32px; height: 32px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button>')
    body = chrome(LW, LH) + sh.home(LW, LH) + sh.dim(LW, LH) + sh.form_sheet(LW, LH, w, h, left + right, y=72)
    add("iPad-QuickEdit-Setup", "Quick Edit · set-up in one two-pane sheet", LW, LH, body, bg=C["bg"])
    # spoken language: a form sheet whose Create button is always on screen
    langs = ["English (US)", "English (UK)", "Türkçe", "Español", "Español (México)", "Français", "Deutsch", "Italiano"]
    rows = "".join(f'<div style="height: 46px; display: flex; align-items: center; justify-content: space-between; padding: 0 12px; font-size: 14px; color: {C["text2"]}">{l}'
                   f'<span style="width: 20px; height: 20px; border-radius: 50%; border: 1.5px solid {C["muted"]}"></span></div>' for l in langs)
    sw, shh = 540, 640
    inner = (f'<div style="text-align: center; font-size: 16px; font-weight: 600; margin-top: 22px">Select spoken language</div>'
             f'<div style="margin: 18px 22px 0; height: 42px; border-radius: 12px; background: {C["card"]}; display: flex; align-items: center; gap: 8px; padding: 0 14px">{icon("search", 16, C["text3"])}<span style="font-size: 14px; color: {C["ph"]}">Search languages</span></div>'
             f'<div style="margin: 14px 22px 0; height: 48px; border-radius: 12px; background: {C["a10"]}; display: flex; align-items: center; justify-content: space-between; padding: 0 14px; font-size: 14px; font-weight: 500; color: {C["accent"]}">Detect language{icon("check-circle", 20, C["accent"])}</div>'
             f'<div class="lbl" style="margin: 18px 22px 6px">All languages</div><div style="margin: 0 10px; height: {shh-300}px; overflow: hidden">{rows}</div>'
             f'<div style="position: absolute; left: 0; bottom: 0; width: {sw}px; height: 86px; border-top: 1px solid {C["line2"]}; background: {C["bg"]}; display: flex; align-items: center; justify-content: flex-end; gap: 10px; padding: 0 22px; box-sizing: border-box">'
             f'<span class="btn-s" style="height: 46px; padding: 0 22px">Cancel</span><span class="btn-g" style="height: 46px; padding: 0 30px">Create</span></div>')
    body = chrome(LW, LH) + sh.home(LW, LH) + sh.dim(LW, LH) + sh.form_sheet(LW, LH, sw, shh, inner)
    add("iPad-SpokenLanguage", "New project · spoken language, a form sheet (landscape)", LW, LH, body, bg=C["bg"])
    # welcome: the portrait video centred on its own colour, the button always on screen
    vh = 700; vw = round(vh * 9 / 16)
    body = status_bar(LW) + home_indicator(LW, LH)
    body += f'<img src="{ed.MEDIA}/welcome-4.jpg" alt="Welcome video: smart cuts with AI" style="position: absolute; left: {(LW-vw)/2}px; top: 30px; width: {vw}px; height: {vh}px; object-fit: cover">'
    body += (f'<span class="btn-g" style="position: absolute; left: {LW/2-150}px; top: {LH-86}px; width: 300px; height: 54px; font-size: 16px; justify-content: space-between; padding: 0 8px 0 24px; box-sizing: border-box">'
             f'<span style="flex: 1; text-align: center">Get started</span><span style="width: 38px; height: 38px; border-radius: 50%; background: #1C1C1C; display: flex; align-items: center; justify-content: center">{icon("chevron-right", 18, C["accent"])}</span></span>')
    add("iPad-Welcome", "First launch · Welcome video, landscape", LW, LH, body, bg="#1F1F1F")
    # Adapty flow: shown at phone width in a sheet, not stretched
    body = chrome(LW, LH) + sh.home(LW, LH) + sh.dim(LW, LH, "B3")
    body += sh.form_sheet(LW, LH, 400, 780, f'<img src="{ed.MEDIA}/paywall-adapty.jpg" alt="Paywall (Adapty)" style="width: 400px; height: 870px; object-fit: cover; object-position: top; margin-top: -40px">', y=32, radius=28)
    add("iPad-Paywall", "Paywall · Adapty flow in a phone-width sheet", LW, LH, body, bg=C["bg"])


# ================================================================================================================
# Layout rules: one picture of the three widths
# ================================================================================================================
def rules():
    def schematic(x, y, w, h, regions, label, sub):
        out = f'<div style="position: absolute; left: {x}px; top: {y-56}px; width: {max(w, 300)}px"><div style="font-size: 18px; font-weight: 600">{label}</div><div style="font-size: 12.5px; color: {C["text3"]}; margin-top: 2px">{sub}</div></div>'
        out += f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; border-radius: 18px; border: 1.5px solid {C["line"]}; background: {C["stage"]}; overflow: hidden">'
        for rx, ry, rw, rh, txt, col in regions:
            out += (f'<div style="position: absolute; left: {rx*w:.0f}px; top: {ry*h:.0f}px; width: {rw*w-4:.0f}px; height: {rh*h-4:.0f}px; margin: 2px; border-radius: 10px; background: {col}; '
                    f'display: flex; align-items: center; justify-content: center; text-align: center; font-size: 11.5px; font-weight: 500; color: {C["text2"]}; padding: 4px; box-sizing: border-box">{txt}</div>')
        return out + "</div>"
    A, T, P, I = "#2A2A2A", "#242424", "#151515", "#2C3324"
    body = f'<div style="position: absolute; left: 60px; top: 50px; font-size: 30px; font-weight: 600">How the editor lays out by window width</div>'
    body += f'<div style="position: absolute; left: 60px; top: 94px; width: 1000px; font-size: 14px; line-height: 21px; color: {C["text3"]}">One editor, three widths. The window\'s width decides — not the device or the orientation — so Split View, Stage Manager and an external display all land in one of these.</div>'
    body += schematic(60, 220, 380, 270, [(0, 0, .1, 1, "Tool rail", A), (.1, 0, .63, .55, "Preview", P), (.1, .55, .63, .45, "Timeline · every row", T), (.73, 0, .27, 1, "Inspector<br>docked", I)],
                      "≥ 1024 pt · regular", "iPad landscape, a wide window")
    body += schematic(500, 220, 270, 340, [(0, 0, .14, 1, "Rail", A), (.14, 0, .86, .55, "", P), (.14, 0, .38, .55, "Preview", "transparent"), (.52, .03, .46, .48, "Inspector<br>floats", I), (.14, .55, .86, .45, "Timeline", T)],
                      "700 – 1023 pt · medium", "iPad portrait, ⅔ Split View")
    body += schematic(880, 220, 200, 340, [(0, 0, 1, .48, "Preview", P), (0, .48, 1, .36, "Timeline", T), (0, .84, 1, .16, "Tool row", A)],
                      "< 700 pt · compact", "½ and ⅓ Split View, Slide Over")
    notes = [("Every tool is one tap away", "The rail holds the iPhone's ‘+’ menu and tool row together. Nothing hides behind a sheet."),
             ("The canvas never shrinks to a stamp", "Preview takes what the rail and inspector leave; the timeline shows every row at once."),
             ("Panels, not sheets", "What opens a bottom sheet on the iPhone opens the inspector on iPad; the timeline stays live under it."),
             ("Keyboard and pointer", "Space plays, ⌘B splits, ⌘Z undoes; the menu bar lists every command; hover shows a tool's name.")]
    for i, (t, s) in enumerate(notes):
        body += (f'<div style="position: absolute; left: {60 + i*275}px; top: 640px; width: 250px">'
                 f'<div style="width: 26px; height: 26px; border-radius: 50%; background: {C["accent"]}; color: #1C1C1C; font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: center">{i+1}</div>'
                 f'<div style="font-size: 15px; font-weight: 600; margin-top: 10px">{t}</div><div style="font-size: 12.5px; line-height: 19px; color: {C["text3"]}; margin-top: 4px">{s}</div></div>')
    add("iPad-Rules", "iPad layout rules · three widths", LW, LH, body, bg=C["bg"])


# ================================================================================================================
# Canvas: three pages
# ================================================================================================================
PROPOSAL = [
    ("Yerleşim kuralları", ["iPad-Rules"],
     "iPad'de editör ekranın genişliğine göre üç düzenden birine geçer; cihaz ya da yön değil pencere genişliği karar verir. "
     "Bugünkü uygulama iPad'de iPhone penceresinde açılıyor (bkz. “iPad · bugün”); bu sayfadaki her ekran o sorunun karşılığı."),
    ("Editör · yatay", ["iPad-Editor-Landscape", "iPad-Editor-Clip", "iPad-Editor-Adjust", "iPad-Editor-Filters", "iPad-Editor-Text",
                        "iPad-Editor-Captions", "iPad-Editor-CaptionWords", "iPad-Editor-Sound", "iPad-Editor-Dubbing", "iPad-Editor-TrimCut",
                        "iPad-Editor-Export", "iPad-Editor-MenuBar"],
     "1) Soldaki araç çubuğu iPhone'daki “+” menüsü ile alt araç satırının hepsini tek sütunda tutar: her araç tek dokunuş. Yeşil nokta = uygulanmış. "
     "2) Sağdaki inspector iPhone'daki alt sayfaların (Adjust, Ratio, Volume, Speed, Filters, Zoom…) yerini alır; açıkken önizleme ve zaman çizelgesi yarıya inmez. "
     "3) Zaman çizelgesi her satırı aynı anda gösterir (video, altyazı, metin, ses, seslendirme/dublaj); seçili klibin araçları üstteki çubukta (Böl ⌘B, Çoğalt ⌘D, Sil ⌫). "
     "4) AI araçları (Trim/Cut, Dublaj) sonucu zaman çizelgesinde gösterir: kesilecek yerler kırmızı, dublaj kendi satırında. "
     "5) Dışa aktarma bir form sayfası; menü çubuğu her komutu kısayoluyla listeler."),
    ("Editör · dikey ve dar pencereler", ["iPad-Editor-Portrait", "iPad-Editor-Portrait-Clip", "iPad-Editor-Compact"],
     "Dikeyde (700–1023 pt) inspector önizlemenin üstünde yüzer, zaman çizelgesi bütün kalır. 700 pt altındaki pencerelerde (Split View ½ ve ⅓, Slide Over) "
     "iPhone düzeni aynen geri gelir; yeni bir üçüncü tasarım yok."),
    ("Ana ekran ve gezinme", ["iPad-Home-Landscape", "iPad-Home-Portrait", "iPad-Home-Drop", "iPad-AllTools", "iPad-Projects", "iPad-Settings",
                              "iPad-Help", "iPad-IdeaSheet"],
     "Projeler çekmecesi ve başlıktaki menü/profil düğmeleri kenar çubuğunda birleşir (≥ 1024 pt'de hep açık, dikeyde düğmeyle açılır). "
     "Fikir ızgarası 3–4 sütun; araç destesi altı araç + Tüm araçlar. Photos ya da Files'tan sürüklenen video ana ekrana bırakılınca editörde açılır. "
     "Ayarlar hesap satırından açılan popover, Yardım sağda yan panel, video fikri iki bölmeli form sayfası. Yeni metinler (sürükle-bırak, kenar çubuğu satırları) i18n'e eklenecek."),
    ("Akışlar", ["iPad-Welcome", "iPad-QuickEdit-Setup", "iPad-SpokenLanguage", "iPad-Paywall"],
     "Karşılama videosu kendi renginde ortalanır, düğme her zaman ekranda. Araç kurulumları (Quick Edit, Shorts) Video → Ayarlar → Oluştur adımlarını tek iki bölmeli sayfada gösterir. "
     "Dil seçimi bir form sayfası: Create yatayda da hep görünür (bugün ekranın dışında kalıyor). Adapty akışları telefon genişliğinde bir sayfada açılır; iPad düzeni Adapty builder'da ayrıca kurulabilir."),
]
IPHONE_SECTIONS = [("Home", "Ana ekran"), ("Projects", "Projeler çekmecesi"), ("Settings", "Ayarlar ve abonelik"), ("Help", "Yardım · fikir sohbeti"),
                   ("NewProject", "Yeni proje"), ("Picker", "Video seçici"), ("AllTools", "Tüm araçlar"), ("Tools", "Araçlar · giriş ve kurulum"),
                   ("Editor", "Editör (Edit Studio)"), ("Export", "Dışa aktarma")]
IPHONE_NOTES = {
    "Home": "Uygulamanın bugünkü iPhone hâli (iOS simülatörü, prod'a giriş yapmamış kullanıcı). Sarı notlar ekranı yakalayan oturumun gözlemleri.",
    "Editor": "Editörün bütün yüzeyleri: ana görünüm, klip araç çubuğu, alt sayfalar (Adjust, Ratio, Volume, Speed, Zoom, Filters), metin, ses ve panel yüksekliği. "
              "Notlardaki sorunların iPad karşılığı “iPad · öneri” sayfasında. Altyazı görünümü, Auto Zoom ve Trim/Cut sonuçları simülatörde üretilemiyor "
              "(konuşma tanıma ve Vision çalışmıyor; çevrimiçi yol kredi harcar), o ekranlar hata/boş hâlleriyle yakalandı.",
    "Export": "Export Video simülatörde overlay'li projede uygulamayı kapatıyor: bilinen simülatör sorunu (CA IOSurface), cihazda yok. Sonuç ekranları bu yüzden yok.",
}


def shots_from(cap_dir, sub, scale):
    """Captures → app/assets/shots/<sub>/<stem>.jpg at 2x points; returns manifest rows with point sizes.
    With a capture folder (PNGs + manifest.jsonl) the JPEGs and the manifest copy are refreshed from it; without one
    (cap_dir None) the committed JPEGs and app/assets/shots/<sub>/manifest.jsonl are used as they are."""
    out_dir = os.path.join(SHOTS, sub)
    os.makedirs(out_dir, exist_ok=True)
    man = os.path.join(cap_dir, "manifest.jsonl") if cap_dir else os.path.join(out_dir, "manifest.jsonl")
    if not os.path.exists(man):
        return []
    text = open(man, encoding="utf-8").read()
    if cap_dir:
        open(os.path.join(out_dir, "manifest.jsonl"), "w", encoding="utf-8").write(text)
    dims = lambda f: [int(v) for v in re.findall(r"pixel(?:Width|Height): (\d+)", subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", f], capture_output=True, text=True).stdout)]
    out = []
    for r in (json.loads(l) for l in text.splitlines() if l.strip()):
        stem = os.path.splitext(r["file"])[0]
        src = os.path.join(cap_dir, r["file"]) if cap_dir else None
        dst = os.path.join(out_dir, stem + ".jpg")
        if src and os.path.exists(src):
            wpx, hpx = dims(src)
            w, h = round(wpx / scale), round(hpx / scale)
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", "--resampleWidth", str(w * 2), src, "--out", dst],
                               check=True, capture_output=True)
        elif os.path.exists(dst):
            wpx, hpx = dims(dst)
            w, h = round(wpx / 2), round(hpx / 2)
        else:
            continue
        out.append(dict(r, stem=stem, w=w, h=h, shot=f"{sub}/{stem}.jpg"))
    return out


def lay_rows(cv, page, files, x0, y0, max_w, gap_x=80, gap_y=200, note_h=0):
    """Place boards left to right, wrapping at max_w; returns the y under the last row."""
    x, y, row_h = x0, y0, 0
    for f, w, h, title in files:
        if x > x0 and x + w > x0 + max_w:
            x, y, row_h = x0, y + row_h + gap_y + note_h, 0
        cv.board(f, x, y, w, h, page, title)
        yield f, x, y, w, h
        x += w + gap_x
        row_h = max(row_h, h)
    lay_rows.bottom = y + row_h + note_h


def build_canvas(captures):
    cv = Canvas("voio · app", [{"id": "ipad", "name": "iPad · öneri"}, {"id": "ipad-today", "name": "iPad · bugün"},
                               {"id": "iphone", "name": "iPhone · mevcut"}], "ipad", "2026-12-11T00:00:00.000Z")
    # iPad proposal
    y = 0
    for i, (title, names, note) in enumerate(PROPOSAL):
        cv.title(f"ipad-s{i}", 0, y, title, "ipad", 5080)
        cv.sticky(f"ipad-s{i}-note", 0, y + 140, note, "ipad", w=1210 if i else 900)
        files = [(n + ".dc.html", FRAMES[n + ".dc.html"][1], FRAMES[n + ".dc.html"][2], FRAMES[n + ".dc.html"][3]) for n in names]
        list(lay_rows(cv, "ipad", files, 0, y + 420 + (120 if len(note) > 400 else 0), 5080))
        y = lay_rows.bottom + 320
    sub = lambda name: os.path.join(captures, name) if captures else None
    # iPad today
    today = shots_from(sub("ipad-today"), "ipad-today", 2)
    cv.title("today-s0", 0, 0, "iPad · bugün — iPhone uygulaması uyumluluk penceresinde", "ipad-today", 6000)
    cv.sticky("today-s0-note", 0, 140, "Build 24, iPad Pro 11 (M5), iPadOS 27.2 simülatörü. Uygulama yalnız iPhone için derleniyor (UIDeviceFamily = 1), "
              "iPad onu telefon boyutlu bir pencerede açıyor. Sarı notlar her ekranda neyin kırıldığını söylüyor.", "ipad-today", w=1210)
    files = []
    for r in today:
        f = "iPadToday-" + r["stem"] + ".dc.html"
        FRAMES[f] = (capture_frame(r["title"], r["w"], r["h"], r["shot"]), r["w"], r["h"], r["title"])
        files.append((f, r["w"], r["h"], r["title"], r))
    for (f, x, by, w, h), (*_, r) in zip(lay_rows(cv, "ipad-today", [t[:4] for t in files], 0, 420, 6000, gap_y=420), files):
        if r.get("note"):
            cv.sticky(f"today-{r['stem']}", x, by + h + 40, r["note"], "ipad-today", w=min(w, 640), fill="yellow")
    # iPhone as built
    ip = shots_from(sub("iphone"), "iphone", 3)
    y = 0
    for key, tr in IPHONE_SECTIONS:
        rows = [r for r in ip if r["section"] == key]
        if not rows:
            continue
        cv.title(f"iphone-{key}", 0, y, tr, "iphone", 4560)
        if key in IPHONE_NOTES:
            cv.sticky(f"iphone-{key}-note", 0, y + 140, IPHONE_NOTES[key], "iphone", w=1000)
        top = y + (420 if key in IPHONE_NOTES else 200)
        files = []
        for r in rows:
            f = "iPhone-" + r["stem"] + ".dc.html"
            FRAMES[f] = (capture_frame(r["title"], r["w"], r["h"], r["shot"]), r["w"], r["h"], r["title"])
            files.append((f, r["w"], r["h"], r["title"]))
        for (f, x, by, w, h), r in zip(lay_rows(cv, "iphone", files, 0, top, 4560, gap_x=60, gap_y=120, note_h=300), rows):
            if r.get("note"):
                cv.sticky(f"iphone-{r['stem']}", x, by + h + 30, r["note"], "iphone", w=w, fill="yellow")
        y = lay_rows.bottom + 300
    return cv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--captures", default=None, help="folder with iphone/ and ipad-today/ (PNGs + manifest.jsonl); default: the committed shots")
    args = ap.parse_args()
    os.makedirs(PROJ, exist_ok=True)
    rules()
    editors()
    editors_more()
    shell_frames()
    flows()
    cv = build_canvas(args.captures)
    keep = set(FRAMES) | {"support.js", "canvas.json"}
    for f in os.listdir(PROJ):
        if f.endswith(".dc.html") and f not in keep:
            os.remove(os.path.join(PROJ, f))
    for f, (html, *_rest) in FRAMES.items():
        open(os.path.join(PROJ, f), "w", encoding="utf-8").write(html)
    cv.write(os.path.join(PROJ, "canvas.json"))
    print(len(FRAMES), "frames,", len(cv.data["notes"]), "notes")


if __name__ == "__main__":
    main()
