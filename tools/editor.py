"""The iPad editor's parts: top bar, tool rail, preview, transport, timeline and inspector panels."""
import math
from dc import esc, icon
from parts import C, KIND, MEDIA, S, box, img, round_btn, sq_btn, slider, switch, seg, chips, section, dot, credit_badge

PROJECT = "Morning habit"

# ---- top bar ---------------------------------------------------------------------------------------------------
def topbar(w, x0=96, y=24, h=56, title=PROJECT, sub="Saved · 0:42 · 9:16", inspector_on=True, export=True):
    """Back · title · undo/redo · inspector toggle · Export. x0 leaves room for the window controls."""
    panel_svg = (f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{C["accent"] if inspector_on else C["text"]}" stroke-width="1.75" '
                 f'stroke-linecap="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3.5"/><path d="M15 4v16"/></svg>')
    right = (f'<button type="button" aria-label="Show or hide the inspector" style="width: 38px; height: 34px; border-radius: 11px; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{panel_svg}</button>'
             + (f'<button type="button" class="btn-g" style="height: 38px; padding: 0 16px; font-size: 15px">{icon("share", 18, C["on"])}Export</button>' if export else ""))
    return (f'<header style="position: absolute; left: 0; top: {y}px; width: {w}px; height: {h}px; display: flex; align-items: center; '
            f'padding: 0 20px 0 {x0}px; box-sizing: border-box; gap: 12px; z-index: 30">'
            f'{round_btn("chevron-left", 38, label="Back to your projects", isz=18)}'
            f'<div style="display: flex; flex-direction: column; min-width: 0"><span style="font-size: 15px; line-height: 21px; font-weight: 600; color: {C["text2"]}">{esc(title)}</span>'
            f'<span style="font-size: 11px; line-height: 15px; color: {C["text3"]}">{esc(sub)}</span></div>'
            f'<div style="position: absolute; left: {w/2-41}px; top: {(h-34)/2}px; display: flex; gap: 6px">'
            f'{sq_btn("undo", label="Undo (⌘Z)")}{sq_btn("redo", label="Redo (⇧⌘Z)", color=C["text3"])}</div>'
            f'<div style="margin-left: auto; display: flex; align-items: center; gap: 10px">{right}</div></header>')


# ---- tool rail -------------------------------------------------------------------------------------------------
RAIL = [
    ("Add", [("add-image", "Media"), ("text", "Text"), ("sticker", "Sticker"), ("music", "Sound")]),
    ("AI", [("captions", "Captions"), ("zoom", "Auto Zoom"), ("ai-trim", "Trim/Cut"), ("censor", "Censor"), ("denoise", "Denoise"), ("waveform", "Dubbing")]),
    ("Project", [("scale", "Canvas")]),
]
APPLIED = {"Captions", "Auto Zoom"}


def rail(x, y, w, h, active=None, item_h=54, compact=False):
    """Every editor tool, always visible: the iPhone's '+' menu and tool row in one column. Green dot = applied."""
    out = []
    cy = 10
    for gi, (group, items) in enumerate(RAIL):
        if gi:
            out.append(f'<div style="position: absolute; left: 18px; top: {cy+5}px; width: {w-36}px; height: 1px; background: {C["line2"]}"></div>')
            cy += 11
        out.append(f'<div class="lbl" style="position: absolute; left: 0; top: {cy}px; width: {w}px; text-align: center; font-size: 9.5px">{esc(group)}</div>')
        cy += 18
        for name, label in items:
            on = label == active
            col = C["accent"] if on else C["text"]
            bg = f"background: {C['a10']};" if on else ""
            mark = (f'<span style="position: absolute; right: 13px; top: 8px">{dot(C["accent"], 5)}</span>' if label in APPLIED else "")
            if label == "Dubbing":
                mark = f'<span style="position: absolute; right: 8px; top: 5px">{icon("spark", 11, C["accent"])}</span>'
            out.append(f'<button type="button" aria-label="{esc(label)}" style="position: absolute; left: 8px; top: {cy}px; width: {w-16}px; height: {item_h-4}px; '
                       f'border-radius: 13px; {bg} display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px">'
                       f'{icon(name, 22, col)}<span style="font-size: 10px; line-height: 13px; font-weight: 500; color: {C["accent"] if on else C["text2"]}; white-space: nowrap">{esc(label)}</span>{mark}</button>')
            cy += item_h
    return box(x, y, w, h, "".join(out), background=C["bg"], border_right=f"1px solid {C['line2']}", box_sizing="border-box")


# ---- preview ---------------------------------------------------------------------------------------------------
def preview(x, y, w, h, vid_h=None, frame="main-2.jpg", overlay="", inner_pad=16):
    """Black stage with the 9:16 canvas centred; `overlay` is drawn in canvas coordinates (canvas box left/top = 0)."""
    vh = vid_h or (h - 2 * inner_pad)
    vw = round(vh * 9 / 16)
    vx = round((w - vw) / 2); vy = round((h - vh) / 2)
    can = (f'<div style="position: absolute; left: {vx}px; top: {vy}px; width: {vw}px; height: {vh}px; overflow: visible">'
           f'<img src="{MEDIA}/{frame}" alt="Preview: a woman talking to camera" style="position: absolute; inset: 0; width: {vw}px; height: {vh}px; object-fit: cover; border-radius: 4px">'
           f'<div style="position: absolute; inset: 0; border-radius: 4px; box-shadow: inset 0 0 0 1px #FFFFFF14"></div>{overlay}</div>')
    return box(x, y, w, h, can, background=C["stage"]), (x + vx, y + vy, vw, vh)


def text_overlay(vw, vh, text="Morning habit #1", top=0.12, selected=True):
    """A text layer on the canvas, with the selection box and its handles."""
    tw = int(vw * 0.78); tx = (vw - tw) // 2; ty = int(vh * top)
    handles = ""
    if selected:
        for hx, hy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            handles += f'<span style="position: absolute; left: {hx*tw-6}px; top: {hy*44-6}px; width: 12px; height: 12px; border-radius: 50%; background: #FFFFFF; box-shadow: 0 0 0 1.5px {C["accent"]}"></span>'
        handles += (f'<span style="position: absolute; left: {tw/2-11}px; top: -34px; width: 22px; height: 22px; border-radius: 50%; background: #FFFFFF; display: flex; align-items: center; justify-content: center">'
                    f'{icon("rotate", 14, "#1C1C1C")}</span>')
    border = f"outline: 1.5px solid {C['accent']};" if selected else ""
    return (f'<div style="position: absolute; left: {tx}px; top: {ty}px; width: {tw}px; height: 44px; {border} display: flex; align-items: center; justify-content: center">'
            f'<span style="font-family: \'Poppins\'; font-weight: 700; font-size: {max(13, int(vw/14))}px; color: #1C1C1C; background: {C["accent"]}; padding: 3px 9px; border-radius: 6px; white-space: nowrap">{esc(text)}</span>{handles}</div>')


def clip_selection(vw, vh):
    """The whole-canvas clip selected: a green outline and corner marks (canvas clips have no handles)."""
    return f'<div style="position: absolute; inset: -2px; border: 2px solid {C["accent"]}; border-radius: 5px"></div>'


def caption_box(vw, vh, top=0.635, h=0.09):
    """The caption page on the canvas, selected: outline + the drag handle that moves every caption at once."""
    y = vh * top
    return (f'<div style="position: absolute; left: {vw*0.02:.0f}px; top: {y:.0f}px; width: {vw*0.96:.0f}px; height: {vh*h:.0f}px; outline: 1.5px solid {C["accent"]}; border-radius: 4px"></div>'
            f'<span style="position: absolute; left: {vw/2-22:.0f}px; top: {y + vh*h + 6:.0f}px; width: 44px; height: 6px; border-radius: 3px; background: {C["accent"]}"></span>')


# ---- transport -------------------------------------------------------------------------------------------------
def transport(x, y, w, h=44, playing=False, time="00:02.40", total="00:42.18", ratio="9:16", bg=None):
    play = icon("pause" if playing else "play", 16, C["on"])
    expand = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>')
    skip_l = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="#FFFFFF" aria-hidden="true"><path d="M6 5h2v14H6zM20 6v12l-10-6z"/></svg>')
    skip_r = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="#FFFFFF" aria-hidden="true"><path d="M16 5h2v14h-2zM4 6v12l10-6z"/></svg>')
    inner = (f'<button type="button" aria-label="Canvas: {esc(ratio)}. Change" style="position: absolute; left: 16px; top: {(h-30)/2}px; height: 30px; padding: 0 10px 0 12px; border-radius: 100px; background: {C["tile"]}; display: flex; align-items: center; gap: 4px; font-size: 12.5px; font-weight: 500; color: {C["text2"]}">{esc(ratio)}{icon("chevron-down", 16, C["text3"])}</button>'
             f'<div style="position: absolute; left: {w/2-130}px; top: 0; height: {h}px; display: flex; align-items: center; gap: 12px">'
             f'<button type="button" aria-label="Go to start" style="width: 30px; height: 30px; display: flex; align-items: center; justify-content: center">{skip_l}</button>'
             f'<button type="button" aria-label="Play (Space)" style="width: 34px; height: 34px; border-radius: 50%; background: {C["accent"]}; display: flex; align-items: center; justify-content: center">{play}</button>'
             f'<button type="button" aria-label="Go to end" style="width: 30px; height: 30px; display: flex; align-items: center; justify-content: center">{skip_r}</button>'
             f'<span style="font-size: 15px; font-weight: 600; color: {C["text"]}; font-variant-numeric: tabular-nums; margin-left: 6px">{time}</span>'
             f'<span style="font-size: 13px; color: {C["text3"]}">/ {total}</span></div>'
             f'<div style="position: absolute; right: 14px; top: {(h-30)/2}px; display: flex; gap: 8px">'
             f'<span style="height: 30px; padding: 0 10px; border-radius: 10px; background: {C["tile"]}; display: flex; align-items: center; gap: 2px; font-size: 12px; color: {C["text2"]}">Fit{icon("chevron-down", 14, C["text3"])}</span>'
             f'<button type="button" aria-label="Full screen preview" style="width: 30px; height: 30px; border-radius: 10px; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{expand}</button></div>')
    return box(x, y, w, h, inner, background=bg or C["stage"])


# ---- timeline --------------------------------------------------------------------------------------------------
CAPTIONS = [(0.2, 1.4, "HERE'S THE ONE"), (1.5, 2.4, "HABIT THAT"), (2.5, 3.9, "DOUBLED MY VIEWS"), (4.0, 5.2, "THE SAME TIME."),
            (5.3, 7.0, "EVERY SINGLE DAY."), (9.9, 11.1, "I'M GOING TO"), (11.2, 12.4, "SHOW YOU"), (12.5, 14.0, "MY FAVORITE"),
            (14.1, 15.6, "SPOT"), (16.3, 17.5, "JUST FINISHED"), (17.6, 19.3, "MY WORKOUT!"), (19.4, 21.0, "LET'S GO")]
CLIPS = [(0.0, 9.6, "zstrip", "Clip 1 · 0:09"), (9.6, 16.0, "card-street.jpg", "Clip 2 · 0:06"), (16.0, 42.18, "card-gym.jpg", "Clip 3 · 0:26")]
ZOOMS = [(1.2, 3.0, "1.5×"), (5.6, 7.2, "1.25×"), (12.0, 13.6, "1.5×")]


def waveform(w, h, seed=1.0, color=C["accent"], density=3.2):
    bars = []
    n = int(w / density)
    for i in range(n):
        v = 0.25 + 0.75 * abs(math.sin(i * 0.37 * seed) * math.cos(i * 0.11 + seed)) ** 0.8
        bh = max(2, v * (h - 6))
        bars.append(f'<rect x="{i*density:.1f}" y="{(h-bh)/2:.1f}" width="{density*0.55:.1f}" height="{bh:.1f}" rx="1"/>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="{color}" aria-hidden="true" style="position: absolute; left: 0; top: 0">{"".join(bars)}</svg>'


def timeline(x, y, w, h, t0=0.0, t1=20.0, playhead=2.4, select=None, rows=("media", "caption", "text", "audio"),
             toolbar=True, cut_regions=None, voiceover=False, dub=False, header_w=56, caption_focus=False, add_row=False):
    """The multi-row timeline: toolbar (clip actions + zoom), ruler, every row at once, playhead.
    select: None | 'clip' | 'text' | 'caption' | 'audio'."""
    out = []
    tb_h = 40 if toolbar else 0
    ruler_h = 24
    track_x = header_w + 8
    track_w = w - track_x - 12
    pps = track_w / (t1 - t0)
    tx = lambda t: track_x + (t - t0) * pps
    if toolbar:
        dis = select is None
        acol = C["text3"] if dis else C["text"]
        def tb(name, label, key, color=None):
            return (f'<button type="button" aria-label="{esc(label)} ({esc(key)})" title="{esc(label)} {esc(key)}" style="height: 30px; padding: 0 10px; border-radius: 9px; background: {C["tile"]}; '
                    f'display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 500; color: {color or acol}">{icon(name, 16, color or acol)}{esc(label)}</button>')
        left = tb("ai-trim", "Split", "⌘B") + tb("duplicate", "Duplicate", "⌘D") + tb("delete", "Delete", "⌫", C["red"] if not dis else None)
        zoom = (f'<div style="display: flex; align-items: center; gap: 8px">{icon("zoom", 16, C["text3"])}'
                f'<div style="position: relative; width: 110px; height: 4px; border-radius: 2px; background: {C["muted"]}"><span style="position: absolute; left: 0; top: 0; width: 38px; height: 4px; border-radius: 2px; background: {C["text3"]}"></span>'
                f'<span style="position: absolute; left: 32px; top: -6px; width: 16px; height: 16px; border-radius: 50%; background: #FFFFFF"></span></div>'
                f'<span style="font-size: 11.5px; color: {C["text3"]}; width: 52px">{pps:.0f} px/s</span></div>')
        out.append(f'<div style="position: absolute; left: 0; top: 0; width: {w}px; height: {tb_h}px; display: flex; align-items: center; justify-content: space-between; padding: 0 12px 0 {track_x}px; box-sizing: border-box">'
                   f'<div style="display: flex; gap: 6px">{left}</div>{zoom}</div>')
    # ruler
    ry = tb_h
    ticks = []
    step = 1 if (t1 - t0) <= 24 else 2
    t = math.ceil(t0)
    while t <= t1:
        X = tx(t)
        major = t % (2 * step) == 0
        ticks.append(f'<span style="position: absolute; left: {X:.1f}px; top: {ruler_h-(8 if major else 5)}px; width: 1px; height: {8 if major else 5}px; background: {C["ph"]}"></span>')
        if major:
            ticks.append(f'<span style="position: absolute; left: {X+3:.1f}px; top: 3px; font-size: 10px; color: {C["text3"]}; font-variant-numeric: tabular-nums">{int(t//60)}:{int(t%60):02d}</span>')
        t += step
    out.append(f'<div style="position: absolute; left: 0; top: {ry}px; width: {w}px; height: {ruler_h}px">{"".join(ticks)}</div>')
    # rows
    row_h = {"media": 62, "caption": 30, "text": 30, "audio": 40, "audio2": 40, "sticker": 30}
    cy = tb_h + ruler_h + 6
    row_ys = {}
    for r in list(rows) + (["audio2"] if (voiceover or dub) else []):
        rh = row_h[r]
        kind = "audio" if r.startswith("audio") else r
        col = KIND[kind]
        ic = {"media": "video", "caption": "captions", "text": "text", "audio": "music", "audio2": "voice-over" if voiceover else "waveform", "sticker": "sticker"}[r]
        mute = icon("eye" if kind in ("media", "text", "caption", "sticker") else "music-note", 14, C["text3"])
        out.append(f'<div style="position: absolute; left: 8px; top: {cy}px; width: {header_w-8}px; height: {rh-4}px; border-radius: 9px; background: {C["card"]}; display: flex; align-items: center; justify-content: center; gap: 6px; overflow: hidden">'
                   f'<span style="position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: {col}"></span>{icon(ic, 16, C["text2"])}{mute if rh >= 36 else ""}</div>')
        row_ys[r] = (cy, rh)
        cy += rh + 6
    if add_row:
        out.append(f'<div style="position: absolute; left: 8px; top: {cy}px; width: {w-20}px; height: 40px; border-radius: 10px; border: 1.5px dashed {C["muted"]}; box-sizing: border-box; '
                   f'display: flex; align-items: center; justify-content: center; gap: 8px; font-size: 12px; color: {C["text3"]}">{icon("plus", 16, C["text3"])}Drop media here, or pick a tool to add a layer</div>')
    rows_bottom = cy
    clip_layer = []

    def clip_box(t_a, t_b, ry, rh, inner, color, selected=False, radius=8, label=None):
        xa, xb = max(tx(t_a), track_x), min(tx(t_b), track_x + track_w + 40)
        if xb <= track_x:
            return ""
        bw = xb - xa - 2
        sel = ""
        if selected:
            sel = (f'<span style="position: absolute; inset: -2px; border: 2px solid {C["accent"]}; border-radius: {radius+2}px"></span>'
                   f'<span style="position: absolute; left: -2px; top: -2px; bottom: -2px; width: 12px; border-radius: {radius}px 0 0 {radius}px; background: {C["accent"]}; display: flex; align-items: center; justify-content: center">{icon("chevron-left", 12, C["on"])}</span>'
                   f'<span style="position: absolute; right: -2px; top: -2px; bottom: -2px; width: 12px; border-radius: 0 {radius}px {radius}px 0; background: {C["accent"]}; display: flex; align-items: center; justify-content: center">{icon("chevron-right", 12, C["on"])}</span>')
        lab = (f'<span style="position: absolute; left: 6px; top: 4px; padding: 1px 6px; border-radius: 5px; background: #000000A6; font-size: 9.5px; font-weight: 500; color: #FFFFFF; white-space: nowrap">{esc(label)}</span>' if label else "")
        return (f'<div style="position: absolute; left: {xa:.1f}px; top: {ry}px; width: {bw:.1f}px; height: {rh}px; border-radius: {radius}px; background: {color}; overflow: visible">'
                f'<div style="position: absolute; inset: 0; border-radius: {radius}px; overflow: hidden">{inner}</div>{lab}{sel}</div>')

    if "media" in row_ys:
        ry, rh = row_ys["media"]
        ch = rh - 14
        for i, (a, b, src, lab) in enumerate(CLIPS):
            tiles = ""
            tw_ = ch * 0.7
            n = int((min(b, t1 + 2) - a) * pps / tw_) + 2
            for k in range(n):
                s = f"zstrip/z{k % 14:02d}.jpg" if src == "zstrip" else src
                tiles += f'<img src="{MEDIA}/{s}" alt="" style="position: absolute; left: {k*tw_:.1f}px; top: 0; width: {tw_:.1f}px; height: {ch}px; object-fit: cover">'
            clip_layer.append(clip_box(a, b, ry, ch, tiles, KIND["media"], selected=(select == "clip" and i == 0), label=lab))
            if i < len(CLIPS) - 1 and t0 < b < t1:
                clip_layer.append(f'<span title="Transition" style="position: absolute; left: {tx(b)-11:.1f}px; top: {ry+ch/2-11}px; width: 22px; height: 22px; border-radius: 7px; background: #FFFFFF; display: flex; align-items: center; justify-content: center; z-index: 3">'
                                  f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#1C1C1C" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg></span>')
        for a, b, z in ZOOMS:
            if a < t1:
                clip_layer.append(f'<span style="position: absolute; left: {tx(a):.1f}px; top: {ry+ch+3}px; width: {(b-a)*pps:.1f}px; height: 9px; border-radius: 5px; background: {C["a20"]}; border: 1px solid {C["accent"]}; box-sizing: border-box; font-size: 7.5px; line-height: 7px; color: {C["accent"]}; padding-left: 4px; font-weight: 600">{z}</span>')
    if cut_regions:
        ry, rh = row_ys["media"]
        for a, b, state in cut_regions:
            colr = C["red"] if state == "remove" else C["text3"]
            fill = "#FF453A40" if state == "remove" else "#FFFFFF1A"
            clip_layer.append(f'<span style="position: absolute; left: {tx(a):.1f}px; top: {ry-2}px; width: {(b-a)*pps:.1f}px; height: {rh-10}px; border: 1.5px solid {colr}; border-radius: 6px; background: {fill}; box-sizing: border-box; z-index: 4"></span>')
    if "caption" in row_ys:
        ry, rh = row_ys["caption"]
        for i, (a, b, words) in enumerate(CAPTIONS):
            if a > t1:
                continue
            sel = (select == "caption" and i == 2)
            inner = f'<span style="position: absolute; left: 6px; top: 0; line-height: {rh-4}px; font-size: 9.5px; font-weight: 600; color: #1C1C1C; white-space: nowrap">{esc(words)}</span>'
            clip_layer.append(clip_box(a, b, ry + 2, rh - 4, inner, KIND["caption"], selected=sel, radius=6))
    if "text" in row_ys:
        ry, rh = row_ys["text"]
        inner = f'<span style="position: absolute; left: 8px; top: 0; line-height: {rh-4}px; font-size: 10px; font-weight: 600; color: #04252B; white-space: nowrap">Morning habit #1</span>'
        clip_layer.append(clip_box(0.3, 3.6, ry + 2, rh - 4, inner, KIND["text"], selected=(select == "text"), radius=6))
        if select == "text-add":
            pass
    if "audio" in row_ys:
        ry, rh = row_ys["audio"]
        aw = (min(t1, 42) - t0) * pps
        inner = waveform(int(aw), rh - 4, 1.3, "#0B3D2E") + f'<span style="position: absolute; left: 6px; top: 4px; padding: 1px 6px; border-radius: 5px; background: #000000A6; font-size: 9.5px; font-weight: 500; color: #FFFFFF; white-space: nowrap">Lo-fi morning · music</span>'
        clip_layer.append(clip_box(0.0, 42.18, ry + 2, rh - 4, inner, KIND["audio"], selected=(select == "audio"), radius=7))
    if "audio2" in row_ys:
        ry, rh = row_ys["audio2"]
        lab = "Voiceover · Ava" if voiceover else "Dub · Español"
        a, b = (9.8, 15.8) if voiceover else (0.2, 7.0)
        inner = waveform(int((b - a) * pps), rh - 4, 2.1, "#0B3D2E") + f'<span style="position: absolute; left: 6px; top: 4px; padding: 1px 6px; border-radius: 5px; background: #000000A6; font-size: 9.5px; font-weight: 500; color: #FFFFFF; white-space: nowrap">{esc(lab)}</span>'
        clip_layer.append(clip_box(a, b, ry + 2, rh - 4, inner, KIND["audio"], radius=7))
    out.append("".join(clip_layer))
    # add buttons at row ends are off-screen at this zoom; the playhead
    px = tx(playhead)
    out.append(f'<div style="position: absolute; left: {px-1:.1f}px; top: {tb_h+2}px; width: 2px; height: {rows_bottom-tb_h-2}px; background: #FFFFFF; z-index: 5; box-shadow: 0 0 0 1px #00000055">'
               f'<span style="position: absolute; left: -6px; top: -2px; width: 14px; height: 14px; border-radius: 50% 50% 50% 50%; background: #FFFFFF"></span></div>')
    return box(x, y, w, h, "".join(out), background=C["bg"], border_top=f"1px solid {C['line2']}", box_sizing="border-box", overflow="hidden")


# ---- inspector -------------------------------------------------------------------------------------------------
def inspector(x, y, w, h, title, body, tabs=None, tab_on=None, icon_name=None, footer=None, subtitle=None):
    head_icon = icon(icon_name, 20, C["accent"]) if icon_name else ""
    close = (f'<button type="button" aria-label="Close the panel" style="margin-left: auto; width: 30px; height: 30px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button>')
    sub = f'<div class="b" style="margin-top: 2px">{esc(subtitle)}</div>' if subtitle else ""
    t = ""
    if tabs:
        t = f'<div style="margin-top: 14px">{seg(tabs, tab_on, w-40)}</div>'
    foot = ""
    body_h = h - 20
    if footer:
        foot = f'<div style="position: absolute; left: 0; bottom: 0; width: {w}px; padding: 14px 20px 18px; box-sizing: border-box; background: {C["bg"]}; border-top: 1px solid {C["line2"]}; display: flex; gap: 10px">{footer}</div>'
    inner = (f'<div style="padding: 18px 20px 0; box-sizing: border-box; height: {h}px; overflow: hidden">'
             f'<div style="display: flex; align-items: center; gap: 10px">{head_icon}<span class="h3" style="color: {C["text"]}">{esc(title)}</span>{close}</div>{sub}{t}'
             f'<div style="margin-top: 4px">{body}</div></div>{foot}')
    return box(x, y, w, h, inner, background=C["bg"], border_left=f"1px solid {C['line2']}", box_sizing="border-box")


def ratio_cards(on="9:16", w=280):
    items = [("Original", 0.75, 1), ("9:16", 9, 16), ("16:9", 16, 9), ("1:1", 1, 1), ("4:5", 4, 5)]
    cards = ""
    for name, a, b in items:
        o = name == on
        sw, sh = (22 * a / max(a, b), 22 * b / max(a, b)) if name != "Original" else (15, 22)
        cards += (f'<div style="flex: 1; height: 62px; border-radius: 12px; background: {C["a10"] if o else C["tile"]}; border: 1px solid {C["accent"] if o else C["line"]}; box-sizing: border-box; '
                  f'display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px">'
                  f'<span style="width: {sw:.0f}px; height: {sh:.0f}px; border-radius: 3px; border: 1.5px solid {C["accent"] if o else C["text3"]}; box-sizing: border-box"></span>'
                  f'<span style="font-size: 11px; font-weight: 500; color: {C["accent"] if o else C["text2"]}">{name}</span></div>')
    return f'<div style="display: flex; gap: 6px; width: {w}px">{cards}</div>'


def list_row(icon_name, title, sub=None, right="", color=None, h=48):
    s = f'<div style="font-size: 11.5px; line-height: 15px; color: {C["text3"]}">{esc(sub)}</div>' if sub else ""
    return (f'<div style="display: flex; align-items: center; gap: 12px; min-height: {h}px; border-bottom: 1px solid {C["line2"]}">'
            f'<span style="width: 32px; height: 32px; border-radius: 10px; background: {C["tile"]}; display: flex; align-items: center; justify-content: center; flex: none">{icon(icon_name, 18, color or C["text"])}</span>'
            f'<div style="flex: 1; min-width: 0"><div style="font-size: 13.5px; line-height: 19px; font-weight: 500; color: {C["text2"]}">{esc(title)}</div>{s}</div>{right}</div>')


def grid_buttons(items, cols=3, w=280, h=64):
    cells = ""
    for name, label, *rest in items:
        col = rest[0] if rest else C["text"]
        cells += (f'<button type="button" style="height: {h}px; border-radius: 13px; background: {C["tile"]}; border: 1px solid {C["line"]}; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px">'
                  f'{icon(name, 20, col)}<span style="font-size: 11px; font-weight: 500; color: {col if col != C["text"] else C["text2"]}">{esc(label)}</span></button>')
    return f'<div style="display: grid; grid-template-columns: repeat({cols}, 1fr); gap: 8px; width: {w}px">{cells}</div>'
