"""Shared parts of the iPad proposal frames, drawn in the app's own tokens (src/constants/color.ts, fontFamily.ts,
LayerLabel.tsx) and icons (icons.json). Every function returns HTML; positions are absolute, in points.
"""
from dc import esc, icon

# ---- tokens (from the app) -------------------------------------------------------------------------------------
C = dict(
    bg="#202020", stage="#000000", card="#242424", disc="#292929", tile="#2A2A2A", muted="#383838",
    line="#333333", line2="#2A2A2A", text="#FFFFFF", text2="#D8DBE5", text3="#90939E", text4="#BDBFC7", ph="#464646",
    accent="#B1F75D", a05="#B1F75D0D", a10="#B1F75D1A", a20="#B1F75D33", on="#1C1C1C",
    red="#FF453A", red10="#FF453A1A", orange="#FF9F0A", orange10="#FF9F0A1A",
)
KIND = dict(media="#8B5CF6", caption="#F59E0B", audio="#10B981", text="#06B6D4", sticker="#A855F7")
MEDIA = "../assets/media"

CSS = f"""
.lbl{{font-size:11px;line-height:14px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:{C['text3']}}}
.h1{{font-size:28px;line-height:36px;font-weight:600;color:{C['text']}}}
.h2{{font-size:20px;line-height:28px;font-weight:600;color:{C['text']}}}
.h3{{font-size:16px;line-height:24px;font-weight:600;color:{C['text2']}}}
.b{{font-size:13px;line-height:19px;font-weight:400;color:{C['text3']}}}
.btn-g{{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:40px;padding:0 18px;border-radius:100px;background:{C['accent']};color:{C['on']};font-weight:600;font-size:15px;white-space:nowrap;box-sizing:border-box}}
.btn-s{{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:40px;padding:0 16px;border-radius:100px;background:{C['tile']};color:{C['text']};font-weight:500;font-size:14px;white-space:nowrap;box-sizing:border-box}}
.chip{{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:32px;padding:0 13px;border-radius:100px;background:{C['tile']};border:1px solid {C['line']};font-size:12.5px;font-weight:500;color:{C['text2']};white-space:nowrap;box-sizing:border-box}}
.chip.on{{background:{C['a10']};border-color:{C['accent']};color:{C['accent']}}}
.seg{{display:flex;padding:3px;gap:3px;border-radius:12px;background:{C['stage']};border:1px solid {C['line2']}}}
.seg>span{{flex:1;display:flex;align-items:center;justify-content:center;height:30px;border-radius:9px;font-size:12.5px;font-weight:500;color:{C['text3']};white-space:nowrap}}
.seg>span.on{{background:{C['tile']};color:{C['text']}}}
.row{{display:flex;align-items:center;gap:12px}}
.sep{{height:1px;background:{C['line2']}}}
.kbd{{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:20px;padding:0 5px;border-radius:5px;background:{C['muted']};color:{C['text2']};font-size:11px;font-weight:500;box-sizing:border-box}}
.tip{{position:absolute;padding:6px 10px;border-radius:8px;background:#F2F2F2;color:#1C1C1C;font-size:12px;font-weight:500;white-space:nowrap;box-shadow:0 6px 20px #0006}}
.scrim{{position:absolute;inset:0;background:#000000A6}}
"""


def S(**kw):
    """inline style from keyword args (snake_case → kebab-case; numbers → px)."""
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        k = k.rstrip("_").replace("_", "-")
        if isinstance(v, (int, float)) and k not in ("opacity", "z-index", "flex", "font-weight", "line-height-num"):
            v = f"{v}px"
        out.append(f"{k}: {v}")
    return "; ".join(out)


def box(x, y, w, h, inner="", **kw):
    return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; {S(**kw)}">{inner}</div>'


def img(src, x, y, w, h, fit="cover", radius=0, extra="", alt=""):
    return (f'<img src="{MEDIA}/{src}" alt="{esc(alt)}" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; '
            f'height: {h}px; object-fit: {fit}; border-radius: {radius}px; {extra}">')


# ---- device chrome ---------------------------------------------------------------------------------------------
def status_bar(w, dark=True):
    """The iPad status bar (24 pt): time and date left, Wi-Fi and battery right."""
    col = C["text"] if dark else "#000"
    return (f'<div style="position: absolute; left: 0; top: 0; width: {w}px; height: 24px; display: flex; align-items: center; '
            f'justify-content: space-between; padding: 0 22px 0 24px; box-sizing: border-box; font-size: 12px; font-weight: 600; '
            f'color: {col}; z-index: 50"><span>9:41&nbsp;&nbsp;Fri 11 Dec</span>'
            f'<span style="display: flex; gap: 6px; align-items: center">'
            f'<svg width="16" height="12" viewBox="0 0 16 12" aria-hidden="true"><path d="M8 11.5 5.6 9a3.4 3.4 0 0 1 4.8 0zM3.5 6.9a6.4 6.4 0 0 1 9 0l-1.4 1.4a4.4 4.4 0 0 0-6.2 0zM1.2 4.6a9.7 9.7 0 0 1 13.6 0l-1.4 1.4a7.7 7.7 0 0 0-10.8 0z" fill="{col}"/></svg>'
            f'<span style="font-size: 11px">100%</span>'
            f'<svg width="25" height="12" viewBox="0 0 25 12" aria-hidden="true"><rect x=".5" y=".5" width="21" height="11" rx="3" fill="none" stroke="{col}" opacity=".45"/><rect x="2" y="2" width="18" height="8" rx="1.8" fill="{col}"/><path d="M23 4v4c.8-.3 1.3-1.1 1.3-2S23.8 4.3 23 4z" fill="{col}" opacity=".45"/></svg>'
            f'</span></div>')


def window_controls(x=18, y=34):
    """iPadOS 26+ window controls (close / minimise / tile). Their 76x32 area stays free of the app's own controls."""
    dots = "".join(f'<span style="width: 11px; height: 11px; border-radius: 50%; background: {c}"></span>'
                   for c in ("#FF5F57", "#FEBC2E", "#28C840"))
    return (f'<div aria-hidden="true" style="position: absolute; left: {x}px; top: {y}px; height: 26px; padding: 0 9px; '
            f'display: flex; align-items: center; gap: 7px; border-radius: 13px; background: #FFFFFF14; z-index: 40">{dots}</div>')


def home_indicator(w, h):
    return f'<div aria-hidden="true" style="position: absolute; left: {w/2-160}px; top: {h-12}px; width: 320px; height: 5px; border-radius: 3px; background: #FFFFFF66; z-index: 50"></div>'


# ---- small controls --------------------------------------------------------------------------------------------
def round_btn(name, size=38, bg=None, color=None, label="", isz=20, extra=""):
    return (f'<button type="button" aria-label="{esc(label)}" style="width: {size}px; height: {size}px; border-radius: 50%; '
            f'background: {bg or C["tile"]}; display: flex; align-items: center; justify-content: center; flex: none; {extra}">'
            f'{icon(name, isz, color or C["text"])}</button>')


def sq_btn(name, w=38, h=34, label="", color=None, bg=None, isz=18, radius=11, extra=""):
    return (f'<button type="button" aria-label="{esc(label)}" style="width: {w}px; height: {h}px; border-radius: {radius}px; '
            f'background: {bg or C["tile"]}; display: flex; align-items: center; justify-content: center; flex: none; {extra}">'
            f'{icon(name, isz, color or C["text"])}</button>')


def slider(label, value, pct, w=272, center=False, show_val=True):
    """A labelled slider row: label left, value right, track under it. pct 0..1."""
    tw = w
    if center:
        mid = tw / 2; x = tw * pct
        fill = f'<span style="position: absolute; left: {min(mid, x)}px; width: {abs(x-mid)}px; top: 0; height: 4px; border-radius: 2px; background: {C["accent"]}"></span>'
        tick = f'<span style="position: absolute; left: {mid-1}px; top: -3px; width: 2px; height: 10px; background: {C["ph"]}"></span>'
    else:
        fill = f'<span style="position: absolute; left: 0; width: {tw*pct}px; top: 0; height: 4px; border-radius: 2px; background: {C["accent"]}"></span>'
        tick = ""
    val = f'<span style="font-size: 12px; color: {C["text2"]}; font-weight: 500">{esc(value)}</span>' if show_val else ""
    return (f'<div style="width: {w}px"><div style="display: flex; justify-content: space-between; align-items: center; height: 18px; margin-bottom: 9px">'
            f'<span style="font-size: 12.5px; color: {C["text3"]}">{esc(label)}</span>{val}</div>'
            f'<div style="position: relative; height: 4px; border-radius: 2px; background: {C["muted"]}">{tick}{fill}'
            f'<span style="position: absolute; left: {tw*pct-10}px; top: -8px; width: 20px; height: 20px; border-radius: 50%; background: #FFFFFF; box-shadow: 0 1px 4px #0008"></span></div></div>')


def switch(on=True):
    knob = "right: 3px" if on else "left: 3px"
    return (f'<span role="switch" aria-checked="{"true" if on else "false"}" style="position: relative; display: inline-block; width: 46px; height: 28px; '
            f'border-radius: 14px; background: {C["accent"] if on else C["muted"]}; flex: none"><span style="position: absolute; top: 3px; {knob}; '
            f'width: 22px; height: 22px; border-radius: 50%; background: {"#1C1C1C" if on else "#FFFFFF"}"></span></span>')


def seg(options, on, w=None):
    spans = "".join(f'<span class="{"on" if o == on else ""}">{esc(o)}</span>' for o in options)
    return f'<div class="seg" style="{f"width: {w}px; box-sizing: border-box" if w else ""}">{spans}</div>'


def chips(options, on=(), gap=8, wrap=True):
    on = (on,) if isinstance(on, str) else on
    cs = "".join(f'<span class="chip {"on" if o in on else ""}">{esc(o)}</span>' for o in options)
    return f'<div style="display: flex; gap: {gap}px; {"flex-wrap: wrap" if wrap else ""}">{cs}</div>'


def section(title, inner, gap=12, top=20):
    return f'<div style="margin-top: {top}px"><div class="lbl" style="margin-bottom: {gap}px">{esc(title)}</div>{inner}</div>'


def dot(color=None, size=6):
    return f'<span style="width: {size}px; height: {size}px; border-radius: 50%; background: {color or C["accent"]}; flex: none; display: inline-block"></span>'


def credit_badge(n):
    return (f'<span style="display: inline-flex; align-items: center; gap: 4px; height: 22px; padding: 0 8px; border-radius: 100px; '
            f'background: {C["a10"]}; color: {C["accent"]}; font-size: 11px; font-weight: 600">{icon("spark", 12, C["accent"])}{esc(n)}</span>')


def note_pin(n, x, y):
    """A numbered callout dot on a frame, matching a numbered line in the frame's side notes."""
    return (f'<span aria-hidden="true" style="position: absolute; left: {x-12}px; top: {y-12}px; width: 24px; height: 24px; border-radius: 50%; '
            f'background: #FFD60A; color: #1C1C1C; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center; '
            f'box-shadow: 0 0 0 3px #00000066; z-index: 60">{n}</span>')
