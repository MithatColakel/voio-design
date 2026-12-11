"""The iPad app shell: sidebar, Home, All tools, Projects, Settings, Help and the sheets that open over them.

Copy comes from src/localization/en.json (HOME, HOME_TOOLS, PROJECTS_DRAWER, SETTINGS_SHEET, HELP_CHAT,
HOME_FLOW_SHEET); anything new for iPad (a drop zone, the sidebar's own rows) is marked in the frame's notes.
"""
from dc import esc, icon
from parts import C, MEDIA, S, box, img, round_btn, sq_btn, switch, seg, chips, dot, credit_badge

SIDEBAR_W = 280

# icons the app's set has no drawing for (sidebar, home, grid, person, help); stroke style matches the set
_G = {
    "sidebar": '<rect x="3" y="4" width="18" height="16" rx="3.5"/><path d="M9 4v16"/>',
    "home": '<path d="M4 10.5 12 4l8 6.5V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1z"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="2"/>',
    "person": '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 19.5c1.2-3.3 3.9-5 7-5s5.8 1.7 7 5"/>',
    "help": '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.4 2.3c-.6.3-1 .8-1 1.5v.6"/><circle cx="12" cy="16.9" r=".6" fill="currentColor"/>',
    "folder": '<path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2.2h7a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>',
    "photos": '<rect x="3.5" y="5" width="17" height="14" rx="3"/><circle cx="9" cy="10" r="1.8"/><path d="m4 17 5-4.5 3.5 3 2.5-2 4.5 3.5"/>',
}


def glyph(name, size=20, color=None):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color or C["text"]}" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block;flex:none;color:{color or C["text"]}">{_G[name]}</svg>')


def any_icon(name, size=20, color=None):
    return glyph(name, size, color) if name in _G else icon(name, size, color or C["text"])


# ---- data ------------------------------------------------------------------------------------------------------
PROJECTS = [
    ("Today", [("Morning habit", "Quick Edit · 0:42", "Just now", "main-2.jpg"),
               ("Podcast ep. 12", "Shorts · 0:31", "2h ago", "talk-17.jpg")]),
    ("This week", [("Gym vlog", "Captions · 1:12", "Tuesday", "card-gym.jpg"),
                   ("Street food tour", "Dubbing · 0:58", "Monday", "card-street.jpg"),
                   ("onboarding welcome", "0:36", "Sunday", "talk-6.jpg")]),
    ("Earlier", [("Pasta night", "Add Music · 0:24", "Dec 2", "card-cook.jpg")]),
]
# (icon, deck label, title, subtitle, group, credits)
TOOLS = [
    ("quick", "Quick Edit", "Quick Edit", "Trim, zoom and captions", "All in one", False),
    ("social", "Shorts", "Long Video to Shorts", "Find the best moments", "Visual", False),
    ("captions", "Captions", "Add Captions", "Word by word, styled", "Visual", False),
    ("zoom", "Auto Zoom", "Auto Zoom", "Keeps the speaker close", "Visual", False),
    ("teleprompter", "Teleprompter", "Teleprompter", "Read while you record", "Visual", False),
    ("mic", "Voiceover", "Voiceover", "Narrate over your video", "Audio", False),
    ("music", "Music", "Add Music", "Music that fits", "Audio", False),
    ("waveform", "Dubbing", "Dubbing", "Speak another language", "Audio", True),
    ("ai-trim", "Trim", "Trim", "Cut what you don't need", "Fix and improve", False),
    ("denoise", "Remove Noise", "Remove Noise", "Clean background sound", "Fix and improve", False),
    ("censor", "Censor", "Censor", "Mask swear words in captions", "Fix and improve", False),
]
IDEAS = ["idea-pro-edit.jpg", "idea-short-30s.jpg", "idea-snappy-vlog.jpg", "idea-product-ad.jpg", "idea-sell-car.jpg",
         "idea-funny-moment.jpg", "idea-vertical.jpg"]


def tool_icon(key, size=22, color=None):
    if key == "quick":
        return f'<img src="{MEDIA}/quick-edit-tunnel.png" alt="" style="width: {size}px; height: {size}px; display: block; flex: none">'
    return icon(key, size, color or C["accent"])


# ---- sidebar ---------------------------------------------------------------------------------------------------
def sidebar(h, active="Home", y0=24, projects_on=None):
    """Replaces the iPhone's Projects drawer and the header's menu and profile buttons: always there at ≥ 1024 pt."""
    w = SIDEBAR_W
    out = [f'<button type="button" aria-label="Hide the sidebar" style="position: absolute; left: {w-54}px; top: {y0+8}px; width: 38px; height: 34px; border-radius: 11px; display: flex; align-items: center; justify-content: center">{glyph("sidebar", 21, C["text2"])}</button>']
    y = y0 + 54
    out.append(f'<div style="position: absolute; left: 20px; top: {y}px; font-size: 24px; line-height: 32px; font-weight: 600; color: {C["text"]}; letter-spacing: -.01em">Voio</div>')
    y += 46
    out.append(f'<button type="button" class="btn-g" style="position: absolute; left: 16px; top: {y}px; width: {w-32}px; height: 44px">{icon("plus", 18, C["on"])}New project</button>')
    y += 56
    out.append(f'<div style="position: absolute; left: 16px; top: {y}px; width: {w-32}px; height: 38px; border-radius: 11px; background: {C["stage"]}; display: flex; align-items: center; gap: 8px; padding: 0 12px; box-sizing: border-box">'
               f'{icon("search", 16, C["text3"])}<span style="font-size: 13.5px; color: {C["ph"]}">Search tools and ideas</span>'
               f'<span style="margin-left: auto" class="kbd">⌘K</span></div>')
    y += 52
    nav = [("home", "Home", ""), ("grid", "All tools", "11"), ("upload-cloud", "Uploads", ""), ("help", "Help", "")]
    for name, label, badge in nav:
        on = label == active
        b = f'<span style="margin-left: auto; font-size: 12px; color: {C["text3"]}">{badge}</span>' if badge else ""
        if label == "Uploads":
            b = f'<span style="margin-left: auto; display: flex; align-items: center; gap: 6px; font-size: 12px; color: {C["accent"]}">{dot(C["accent"], 6)}1 running</span>'
        out.append(f'<div style="position: absolute; left: 10px; top: {y}px; width: {w-20}px; height: 40px; border-radius: 11px; {"background: " + C["tile"] + ";" if on else ""} '
                   f'display: flex; align-items: center; gap: 12px; padding: 0 12px; box-sizing: border-box; font-size: 14px; font-weight: 500; color: {C["text"] if on else C["text2"]}">'
                   f'{any_icon(name, 20, C["accent"] if on else C["text2"])}{esc(label)}{b}</div>')
        y += 42
    y += 14
    out.append(f'<div style="position: absolute; left: 22px; top: {y}px; width: {w-44}px; display: flex; justify-content: space-between; align-items: center">'
               f'<span style="font-size: 14px; font-weight: 600; color: {C["text"]}">Your Projects</span>'
               f'<span style="font-size: 12.5px; color: {"#B1F75D" if projects_on else C["text3"]}">See all</span></div>')
    y += 30
    bottom = h - 84
    for group, items in PROJECTS:
        if y > bottom - 40:
            break
        out.append(f'<div class="lbl" style="position: absolute; left: 22px; top: {y}px; font-size: 10px">{esc(group)}</div>')
        y += 22
        for title, meta, when, thumb in items:
            if y > bottom - 52:
                break
            sel = title == projects_on
            out.append(f'<div style="position: absolute; left: 10px; top: {y}px; width: {w-20}px; height: 52px; border-radius: 11px; {"background: " + C["tile"] + ";" if sel else ""} display: flex; align-items: center; gap: 11px; padding: 0 10px; box-sizing: border-box">'
                       f'<img src="{MEDIA}/{thumb}" alt="" style="width: 30px; height: 40px; border-radius: 6px; object-fit: cover; flex: none">'
                       f'<div style="min-width: 0; flex: 1"><div style="font-size: 13px; line-height: 18px; font-weight: 500; color: {C["text2"]}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{esc(title)}</div>'
                       f'<div style="font-size: 11px; line-height: 15px; color: {C["text3"]}">{esc(meta)}</div></div>'
                       f'<span style="font-size: 10.5px; color: {C["ph"] if not sel else C["text3"]}; white-space: nowrap">{esc(when)}</span></div>')
            y += 54
        y += 6
    # account row
    out.append(f'<div style="position: absolute; left: 0; top: {h-76}px; width: {w}px; height: 76px; border-top: 1px solid {C["line2"]}; display: flex; align-items: center; gap: 12px; padding: 0 16px 6px 20px; box-sizing: border-box">'
               f'<span style="width: 38px; height: 38px; border-radius: 50%; background: {C["muted"]}; display: flex; align-items: center; justify-content: center; flex: none">{glyph("person", 20, C["text2"])}</span>'
               f'<div style="flex: 1; min-width: 0"><div style="font-size: 13px; line-height: 18px; font-weight: 500; color: {C["text2"]}">Free plan</div>'
               f'<div style="font-size: 11.5px; line-height: 16px; color: {C["text3"]}">120 credits</div></div>'
               f'<button type="button" aria-label="Settings" style="width: 36px; height: 36px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("settings", 18, C["text2"])}</button></div>')
    return box(0, 0, w, h, "".join(out), background=C["card"], border_right=f"1px solid {C['line2']}", box_sizing="border-box", z_index=20)


# ---- Home content ----------------------------------------------------------------------------------------------
def top_header(x, w, title=None, left_extra="", right="", y=24, h=56):
    """Content header: the sidebar toggle (when the sidebar is hidden) and page title; leaves the window controls free."""
    t = f'<span style="font-size: 17px; font-weight: 600; color: {C["text"]}">{esc(title)}</span>' if title else ""
    return (f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; display: flex; align-items: center; gap: 12px; padding: 0 24px; box-sizing: border-box; z-index: 10">'
            f'{left_extra}{t}<div style="margin-left: auto; display: flex; gap: 10px; align-items: center">{right}</div></div>')


def hero(x, y, w, h=176, dropping=False):
    """'Start a new project' card. On iPad the dashed tile becomes a drop zone for a video dragged from Photos or Files."""
    zw = min(360, int(w * 0.42))
    zone_bg = C["a10"] if dropping else "transparent"
    zone_bd = f"2px dashed {C['accent']}"
    zone_txt = ("Drop to open in the editor" if dropping else "or drop a video here")
    zone = (f'<div style="position: absolute; right: 18px; top: 18px; width: {zw}px; height: {h-36}px; border-radius: 14px; border: {zone_bd}; background: {zone_bg}; box-sizing: border-box; '
            f'display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px">'
            f'{icon("plus" if not dropping else "import", 26, C["accent"])}<span style="font-size: 12.5px; font-weight: 500; color: {C["accent"] if dropping else C["text3"]}">{zone_txt}</span></div>')
    inner = (f'<div style="position: absolute; left: 24px; top: 22px; width: {w-zw-80}px">'
             f'<div style="font-size: 22px; line-height: 30px; font-weight: 600; color: {C["text"]}">Start a new project</div>'
             f'<div style="font-size: 13.5px; line-height: 20px; color: {C["text3"]}; margin-top: 6px; max-width: 320px">Pick a video from your gallery. We\'ll open it in the editor.</div>'
             f'<span class="btn-g" style="margin-top: 18px; height: 44px; padding: 0 20px">{icon("plus", 18, C["on"])}New project</span></div>{zone}')
    return box(x, y, w, h, inner, background=f"linear-gradient(110deg, #2C3324 0%, {C['card']} 55%)", border_radius=20, border=f"1px solid {C['line2']}", box_sizing="border-box")


def tool_deck(x, y, w, n=7, h=88):
    """The Home deck: on the iPhone 4 tools + All tools; on iPad six tools + All tools in one row."""
    order = ("Shorts", "Captions", "Quick Edit", "Trim", "Auto Zoom", "Dubbing", "Voiceover")
    deck = sorted((t for t in TOOLS if t[1] in order), key=lambda t: order.index(t[1]))[: n - 1]
    gap = 10
    tw = (w - gap * (n - 1)) / n
    cells = ""
    for i, t in enumerate(deck + [None]):
        cx = i * (tw + gap)
        if t is None:
            ic, label = glyph("grid", 22, C["accent"]), "All tools"
        else:
            ic, label = tool_icon(t[0], 22), t[1]
        cells += (f'<div style="position: absolute; left: {cx:.1f}px; top: 0; width: {tw:.1f}px; height: {h}px; border-radius: 16px; background: {C["card"]}; '
                  f'display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px">{ic}'
                  f'<span style="font-size: 12px; font-weight: 500; color: {C["text2"]}">{esc(label)}</span></div>')
    return box(x, y, w, h, cells)


def idea_tabs(x, y, on="Shorts & posts"):
    return box(x, y, 600, 36, chips(["Shorts & posts", "Stories", "Video edits"], on, gap=8, wrap=False))


def idea_grid(x, y, w, cols, rows_h, gap=12, start=0):
    cw = (w - gap * (cols - 1)) / cols
    ch = cw * 965 / 543
    out = ""
    i = start
    r = 0
    while r * (ch + gap) < rows_h:
        for c in range(cols):
            src = IDEAS[i % len(IDEAS)]
            out += img(src, round(c * (cw + gap), 1), round(r * (ch + gap), 1), round(cw, 1), round(ch, 1), radius=16, alt="Video idea")
            i += 1
        r += 1
    return box(x, y, w, rows_h, out, overflow="hidden")


def idea_pill(cx, y, label="What's your idea?"):
    return (f'<div style="position: absolute; left: {cx-100}px; top: {y}px; width: 200px; height: 48px; border-radius: 100px; background: #2B2B2BF2; border: 1px solid {C["line"]}; '
            f'box-shadow: 0 10px 30px #000A; display: flex; align-items: center; justify-content: center; gap: 9px; font-size: 14.5px; font-weight: 500; color: {C["text"]}; z-index: 15">'
            f'{icon("spark", 18, C["accent"])}{esc(label)}</div>')


def home(W, H, sidebar_on=True, dropping=False, ideas_cols=None, pill=True):
    """Home at W x H. Returns body HTML (without device chrome)."""
    x0 = SIDEBAR_W if sidebar_on else 0
    cw = W - x0
    pad = 24
    body = ""
    if sidebar_on:
        body += sidebar(H)
        hdr_left = ""
    else:
        hdr_left = (f'<span style="width: 72px"></span><button type="button" aria-label="Show the sidebar" style="width: 38px; height: 34px; border-radius: 11px; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{glyph("sidebar", 20)}</button>')
    right = (f'<button type="button" aria-label="Profile and settings" style="width: 38px; height: 38px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{glyph("person", 20)}</button>'
             if not sidebar_on else "")
    body += top_header(x0, cw, None, hdr_left, right)
    if not sidebar_on:
        body += f'<div style="position: absolute; left: {W/2-40}px; top: 34px; width: 80px; text-align: center; font-size: 22px; font-weight: 600; z-index: 11">Voio</div>'
    y = 84
    body += hero(x0 + pad, y, cw - 2 * pad, dropping=dropping)
    y += 176 + 20
    body += box(x0 + pad, y, 300, 20, f'<span class="lbl">Tools</span>')
    y += 24
    body += tool_deck(x0 + pad, y, cw - 2 * pad, n=7)
    y += 88 + 26
    body += idea_tabs(x0 + pad, y)
    y += 50
    cols = ideas_cols or (4 if cw >= 880 else 3)
    body += idea_grid(x0 + pad, y, cw - 2 * pad, cols, H - y)
    if pill:
        body += idea_pill(x0 + cw / 2, H - 84)
    return body


# ---- All tools (a sidebar page) --------------------------------------------------------------------------------
def all_tools(x, y, w, cols=3):
    out = ""
    cy = 0
    for group in ("All in one", "Visual", "Audio", "Fix and improve"):
        out += f'<div style="position: absolute; left: 0; top: {cy}px; font-size: 13px; font-weight: 500; color: {C["text3"]}">{esc(group)}</div>'
        cy += 28
        items = [t for t in TOOLS if t[4] == group]
        gap = 12
        tw = (w - gap * (cols - 1)) / cols
        for i, (key, _deck, title, sub, _g, credits) in enumerate(items):
            r, c = divmod(i, cols)
            badge = (f'<span style="position: absolute; right: 12px; top: 12px; height: 20px; padding: 0 8px; border-radius: 100px; background: {C["a10"]}; color: {C["accent"]}; font-size: 10.5px; font-weight: 600; display: flex; align-items: center">Credits</span>' if credits else "")
            out += (f'<div style="position: absolute; left: {c*(tw+gap):.1f}px; top: {cy + r*104}px; width: {tw:.1f}px; height: 94px; border-radius: 16px; background: {C["card"]}; padding: 16px 16px 0; box-sizing: border-box">'
                    f'{tool_icon(key, 24)}<div style="margin-top: 10px; font-size: 14.5px; line-height: 20px; font-weight: 600; color: {C["text"]}">{esc(title)}</div>'
                    f'<div style="font-size: 11.5px; line-height: 16px; color: {C["text3"]}">{esc(sub)}</div>{badge}</div>')
        cy += ((len(items) - 1) // cols + 1) * 104 + 10
    return box(x, y, w, cy, out)


# ---- Projects (a sidebar page) ---------------------------------------------------------------------------------
def project_grid(x, y, w, cols=5, menu_on=None, only=None):
    out = ""
    gap = 16
    tw = (w - gap * (cols - 1)) / cols
    th = tw * 16 / 9 * 0.72
    cy = 0
    for group, items in PROJECTS:
        if not only:
            out += f'<div style="position: absolute; left: 0; top: {cy}px; font-size: 13px; font-weight: 500; color: {C["text3"]}">{esc(group)}</div>'
        cy += 28
        for i, (title, meta, when, thumb) in enumerate(items):
            cx = (i % cols) * (tw + gap)
            if only and title != only:
                continue
            lift = title == menu_on
            shadow = "box-shadow: 0 18px 40px #000C, 0 0 0 2px #FFFFFF33; transform: scale(1.04);" if lift else ""
            out += (f'<div style="position: absolute; left: {cx:.1f}px; top: {cy}px; width: {tw:.1f}px">'
                    f'<div style="position: relative; width: {tw:.1f}px; height: {th:.1f}px; border-radius: 14px; overflow: hidden; background: {C["card"]}; {shadow}">'
                    f'<img src="{MEDIA}/{thumb}" alt="" style="width: 100%; height: 100%; object-fit: cover">'
                    f'<span style="position: absolute; right: 8px; bottom: 8px; padding: 1px 7px; border-radius: 6px; background: #000000A6; font-size: 10.5px; font-weight: 500">{esc(meta.split(" · ")[-1])}</span></div>'
                    f'<div style="margin-top: 9px; font-size: 13.5px; line-height: 19px; font-weight: 500; color: {C["text2"]}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{esc(title)}</div>'
                    f'<div style="font-size: 11.5px; line-height: 16px; color: {C["text3"]}">{esc(meta.split(" · ")[0] if " · " in meta else "Project")} · {esc(when)}</div></div>')
        cy += th + 64
    return box(x, y, w, cy, out)


def context_menu(x, y, items, w=240):
    """iPadOS context menu (long press or secondary click)."""
    rows = ""
    for it in items:
        if it == "-":
            rows += f'<div style="height: 7px; background: #00000040"></div>'
            continue
        label, name, *rest = it
        red = bool(rest and rest[0] == "red")
        col = C["red"] if red else C["text"]
        rows += (f'<div style="height: 42px; display: flex; align-items: center; justify-content: space-between; padding: 0 16px; border-bottom: 1px solid #FFFFFF12; font-size: 14.5px; color: {col}">'
                 f'{esc(label)}{any_icon(name, 18, col)}</div>')
    return (f'<div role="menu" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; border-radius: 14px; overflow: hidden; background: #2C2C2EF5; '
            f'box-shadow: 0 20px 60px #000C; z-index: 70">{rows}</div>')


# ---- sheets and popovers ---------------------------------------------------------------------------------------
def dim(W, H, alpha="99"):
    return f'<div aria-hidden="true" style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: #000000{alpha}; z-index: 60"></div>'


def form_sheet(W, H, w, h, inner, y=None, radius=24, bg=None):
    x = (W - w) / 2
    y = (H - h) / 2 if y is None else y
    return (f'<div role="dialog" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; border-radius: {radius}px; background: {bg or C["bg"]}; '
            f'box-shadow: 0 30px 80px #000D; overflow: hidden; z-index: 65">{inner}</div>')


def sheet_head(title, kicker=None, close=True, pad=24, w=None):
    k = (f'<div style="display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: {C["text3"]}; margin-bottom: 4px">{icon("social", 15, C["accent"])}{esc(kicker)}</div>' if kicker else "")
    c = (f'<button type="button" aria-label="Close" style="position: absolute; right: {pad-6}px; top: 18px; width: 32px; height: 32px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button>' if close else "")
    return f'<div style="position: relative; padding: 22px {pad}px 0">{k}<div style="font-size: 20px; line-height: 28px; font-weight: 600">{esc(title)}</div>{c}</div>'


def settings_panel(w=360):
    """SETTINGS_SHEET content, laid out for a popover from the sidebar's account row."""
    bucket = lambda n, l: f'<div style="flex: 1"><div style="font-size: 15px; font-weight: 600">{n}</div><div style="font-size: 11px; color: {C["text3"]}">{l}</div></div>'
    plan = (f'<div style="margin: 16px 20px 0; padding: 16px; border-radius: 16px; background: {C["card"]}">'
            f'<div class="row"><span style="width: 48px; height: 48px; border-radius: 50%; background: {C["muted"]}; display: flex; align-items: center; justify-content: center">{glyph("person", 24, C["text2"])}</span>'
            f'<div><span style="display: inline-block; padding: 1px 8px; border-radius: 6px; background: {C["tile"]}; font-size: 11px; color: {C["text2"]}">Free plan</span>'
            f'<div style="font-size: 17px; font-weight: 600; margin-top: 2px">120 <span style="font-size: 13px; font-weight: 400; color: {C["text3"]}">credits</span></div></div></div>'
            f'<div class="sep" style="margin: 14px 0 12px"></div><div class="row" style="gap: 0">{bucket(120, "Weekly gift")}{bucket(0, "Subscription")}{bucket(0, "Purchased")}</div>'
            f'<span class="btn-g" style="width: 100%; margin-top: 14px; height: 44px; box-sizing: border-box">Get Premium</span></div>')
    rows = [("Subscription", "Free", "›"), ("Restore Purchases", "", ""), ("Language", "English", "›"), ("Permissions", "", "↗"),
            ("AI data sharing", "Off", "›"), ("Privacy policy", "", "↗"), ("Help", "", "›")]
    ics = {"Subscription": "spark", "Restore Purchases": "redo", "Language": "translate", "Permissions": "eye", "AI data sharing": "magic-wand", "Privacy policy": "info", "Help": None}
    lst = ""
    for t, v, chev in rows:
        ic = any_icon(ics[t] or "help", 18, C["text3"])
        lst += (f'<div style="height: 44px; display: flex; align-items: center; gap: 12px; border-bottom: 1px solid {C["line2"]}; font-size: 14px; color: {C["text2"]}">{ic}{esc(t)}'
                f'<span style="margin-left: auto; font-size: 13px; color: {C["text3"]}">{esc(v)}</span><span style="color: {C["text3"]}; font-size: 15px; width: 10px">{chev}</span></div>')
    lst = f'<div style="margin: 14px 20px 0; padding: 0 14px; border-radius: 16px; background: {C["card"]}">{lst}</div>'
    foot = f'<div style="text-align: center; font-size: 11.5px; color: {C["text3"]}; margin-top: 14px">Voio 1.0.0 (24)</div>'
    return sheet_head("Settings", pad=20) + plan + lst + foot


def popover(x, y, w, h, inner, arrow="bottom-left", ax=None):
    """iPadOS popover with its arrow pointing at the control that opened it."""
    ar = ""
    if arrow == "left":
        ar = f'<span style="position: absolute; left: -9px; top: {ax}px; width: 18px; height: 18px; background: {C["bg"]}; transform: rotate(45deg); border-radius: 3px"></span>'
    return (f'<div role="dialog" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; border-radius: 20px; background: {C["bg"]}; '
            f'box-shadow: 0 24px 70px #000D, 0 0 0 1px #FFFFFF10; z-index: 65">{ar}<div style="position: relative; height: 100%; border-radius: 20px; overflow: hidden">{inner}</div></div>')


def help_panel(w, h, typed=None):
    """HELP_CHAT as a side panel: Home stays visible and usable beside it."""
    sugg = "".join(f'<div style="display: inline-flex; height: 38px; padding: 0 14px; align-items: center; border-radius: 100px; background: {C["tile"]}; font-size: 13.5px; color: {C["text2"]}; margin: 0 8px 8px 0">{esc(s)}</div>'
                   for s in ("Turn my podcast into a short", "Remove the pauses", "Add captions to my video", "Read my script on camera"))
    mascot = (f'<div style="width: 64px; height: 64px; border-radius: 22px; background: radial-gradient(circle at 35% 30%, #E4FF9A, {C["accent"]} 55%, #7DBA2F); display: flex; align-items: center; justify-content: center">'
              f'<span style="display: flex; gap: 9px"><span style="width: 9px; height: 11px; border-radius: 50%; background: #1C1C1C"></span><span style="width: 9px; height: 11px; border-radius: 50%; background: #1C1C1C"></span></span></div>')
    field = (f'<div style="position: absolute; left: 20px; bottom: 26px; width: {w-40}px; height: 50px; border-radius: 100px; background: {C["card"]}; border: 1px solid {C["line"]}; display: flex; align-items: center; padding: 0 6px 0 18px; box-sizing: border-box">'
             f'<span style="font-size: 14px; color: {C["text"] if typed else C["ph"]}">{esc(typed or "Describe what you want to do")}</span>'
             f'<span style="margin-left: auto; width: 38px; height: 38px; border-radius: 50%; background: {C["accent"] if typed else C["muted"]}; display: flex; align-items: center; justify-content: center">{icon("chevron-up", 18, C["on"] if typed else C["text3"])}</span></div>')
    head = (f'<div style="display: flex; align-items: center; height: 56px; padding: 0 16px 0 20px; border-bottom: 1px solid {C["line2"]}"><span style="font-size: 15px; font-weight: 600">Help</span>'
            f'<button type="button" aria-label="Close help" style="margin-left: auto; width: 32px; height: 32px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button></div>')
    inner = (head + f'<div style="padding: 28px 20px 0">{mascot}<div style="font-size: 24px; line-height: 32px; font-weight: 600; margin-top: 18px">What\'s your idea?</div>'
             f'<div style="font-size: 14px; line-height: 21px; color: {C["text3"]}; margin-top: 6px">Say it in your own words. I\'ll open the right tool.</div>'
             f'<div style="font-size: 12.5px; color: {C["text3"]}; margin: 36px 0 12px">Try one of these</div><div>{sugg}</div></div>{field}')
    return inner


def idea_sheet(w, h):
    """HOME_FLOW_SHEET as a two-pane form sheet: the example plays on the left, what it does on the right."""
    lw = 300
    ex = (f'<div style="position: absolute; left: 0; top: 0; width: {lw}px; height: {h}px; background: {C["stage"]}">'
          f'<img src="{MEDIA}/main-0.2.jpg" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: blur(18px) brightness(.45)">'
          f'<img src="{MEDIA}/main-2.jpg" alt="Example: a woman talking to camera, captioned" style="position: absolute; left: 34px; top: 40px; width: {lw-68}px; height: {(lw-68)*16/9:.0f}px; object-fit: cover; border-radius: 14px">'
          f'<span style="position: absolute; left: 46px; top: 52px; padding: 2px 8px; border-radius: 6px; background: #000000A6; font-size: 11px">Example</span>'
          f'<span style="position: absolute; left: 46px; top: {40+(lw-68)*16/9+10:.0f}px; width: {lw-92}px; height: 3px; border-radius: 2px; background: #FFFFFF44"><span style="display: block; width: 30%; height: 3px; background: #FFF; border-radius: 2px"></span></span></div>')
    steps = "".join(f'<div class="row" style="height: 46px">{icon(n, 18, C["accent"])}<span style="font-size: 14px; color: {C["text2"]}">{t}</span></div>'
                    for n, t in (("captions", "Add captions"), ("ai-trim", "Cut the pauses"), ("zoom", "Zoom on the speaker")))
    right = (f'<div style="position: absolute; left: {lw}px; top: 0; width: {w-lw}px; height: {h}px; padding: 0 28px; box-sizing: border-box">'
             f'<div style="display: flex; align-items: center; gap: 6px; margin-top: 26px; font-size: 12.5px; color: {C["text3"]}">{icon("social", 15, C["accent"])}Video idea</div>'
             f'<div style="font-size: 26px; line-height: 34px; font-weight: 600; margin-top: 14px">Pro edit in one tap</div>'
             f'<div style="font-size: 14px; line-height: 22px; color: {C["text3"]}; margin-top: 10px">We cut the pauses, add captions that light up word by word as you speak and zoom in on key moments. Then the editor opens for final touches.</div>'
             f'<div style="margin-top: 22px; padding: 6px 16px; border-radius: 16px; background: {C["card"]}">{steps}</div>'
             f'<span class="btn-g" style="position: absolute; left: 28px; bottom: 28px; width: {w-lw-56}px; height: 52px; font-size: 16px">Choose a Video</span>'
             f'<button type="button" aria-label="Close" style="position: absolute; right: 18px; top: 18px; width: 32px; height: 32px; border-radius: 50%; background: {C["tile"]}; display: flex; align-items: center; justify-content: center">{icon("close", 14, C["text3"])}</button></div>')
    return ex + right
