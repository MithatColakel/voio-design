#!/usr/bin/env python3
"""Write the Design System page (design/system/project/): README.md and one card per component.

  python3 design/tools/gen_system.py

Cards are drawn with the same parts as the canvas frames (parts.py, editor.py, inspectors.py, shell.py), so a token or
part changed there changes here too. Each card is components/<Name>/preview.html, whose first line is the @dsCard
marker the viewer reads (group, subtitle, height), and components/<Name>/README.md, which names the app's source.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dc import esc, icon, ICONS, FONT_FACES  # noqa: E402
from parts import C, KIND, CSS, box, round_btn, sq_btn, slider, switch, seg, chips, credit_badge, dot  # noqa: E402
import editor as ed  # noqa: E402
import inspectors as ins  # noqa: E402
import shell as sh  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "system/project")
UP = "../../../../app/assets/"           # components/<Name>/ → design/app/assets/

CARD_CSS = f"""
*{{box-sizing:border-box}}
body{{margin:0;background:{C['stage']};color:{C['text']};font-family:'Poppins',-apple-system,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
button{{font-family:inherit;font-size:inherit;color:inherit;border:0;background:none;padding:0;margin:0;text-align:inherit}}
.card{{width:960px;padding:40px 44px}}
.kicker{{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:{C['accent']};font-weight:600;margin:0 0 8px}}
h1{{font-size:32px;line-height:40px;font-weight:600;margin:0 0 8px}}
.sub{{font-size:15px;line-height:23px;color:{C['text3']};margin:0 0 28px;max-width:780px}}
.panel{{background:{C['bg']};border:1px solid {C['line2']};border-radius:18px;padding:22px;position:relative}}
.mono{{font-family:ui-monospace,'SF Mono',Menlo,monospace;font-size:11.5px;color:{C['text3']}}}
.cap{{font-size:12px;color:{C['text3']};margin-top:10px}}
table{{border-collapse:collapse;width:100%}}
td,th{{text-align:left;padding:9px 10px;border-bottom:1px solid {C['line2']};font-size:13px;vertical-align:top}}
th{{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:{C['text3']};font-weight:500}}
"""


def card(name, group, subtitle, height, kicker, title, sub, body, readme):
    html = (f'<!-- @dsCard group="{group}" height={height} subtitle="{esc(subtitle)}" -->\n<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="robots" content="noindex,nofollow">\n<title>{esc(name)} — preview</title>\n<style>\n{FONT_FACES}\n{CARD_CSS}\n{CSS}\n</style>\n</head>\n<body>\n'
            f'<div class="card"><p class="kicker">{esc(kicker)}</p><h1>{esc(title)}</h1><p class="sub">{sub}</p>{body}</div>\n</body>\n</html>\n')
    html = html.replace("../assets/", UP)
    d = os.path.join(OUT, "components", name)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "preview.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(d, "README.md"), "w", encoding="utf-8").write(readme.strip() + "\n")


def rel(w, h, inner, bg=None):
    """A positioned area for parts that draw at absolute positions."""
    return f'<div style="position: relative; width: {w}px; height: {h}px; {"background: " + bg + ";" if bg else ""} border-radius: 14px; overflow: hidden">{inner}</div>'


# ---- cards -----------------------------------------------------------------------------------------------------
def cover():
    pages = [("iPad · öneri", "28 ekran: editör (yatay, dikey, dar pencere), ana ekran, kenar çubuğu, sayfalar ve akışlar."),
             ("iPad · bugün", "Bugünkü uygulamanın iPad'de nasıl açıldığı: iPhone penceresi, kırpılan video, ekran dışında kalan düğmeler."),
             ("iPhone · mevcut", "Uygulamanın bugünkü iPhone ekranları; sarı notlar yakalama sırasında görülen sorunlar.")]
    tiles = "".join(f'<div class="panel" style="flex: 1"><div style="font-size: 16px; font-weight: 600">{esc(t)}</div><div class="cap" style="font-size: 13px; line-height: 20px">{esc(s)}</div></div>' for t, s in pages)
    body = (f'<div style="display: flex; gap: 14px">{tiles}</div>'
            f'<div class="panel" style="margin-top: 14px; display: flex; gap: 18px; align-items: center">'
            f'{sh.tool_icon("quick", 34)}<div style="font-size: 13.5px; line-height: 21px; color: {C["text2"]}">Çerçeveler uygulamanın kendi token’ları, Poppins ve ikon setiyle (Figma 656:11030) çizildi; '
            f'aynı parçalar bu sayfadaki kartları da çiziyor. Kaynak: <span class="mono">design/tools/</span>.</div></div>')
    card("Cover", "Cover", "What is in this design system", 440, "voio · design system", "iPad tasarım hazırlığı",
         "iPhone uygulamasının bugünkü hâli, iPad’de bugün nasıl göründüğü ve iPad için önerilen düzen. Editör önce: her araç tek dokunuşla erişilebilir.", body,
         """# Cover

The design system of the voio app: foundations taken from the app's source, the parts the iPad proposal is drawn with,
and the iPad rules (breakpoints, keyboard, pointer and drag and drop).""")


def colors():
    groups = [("Surfaces", [("stage", "#000000", "preview stage, inputs"), ("bg", "#202020", "screens, sheets, panels"), ("card", "#242424", "cards, sidebar"),
                            ("disc", "#292929", "round buttons"), ("tile", "#2A2A2A", "tiles, secondary buttons"), ("muted", "#383838", "tracks, off switches")]),
              ("Lines and text", [("line", "#333333", "borders"), ("line2", "#2A2A2A", "separators"), ("text", "#FFFFFF", "titles"), ("text2", "#D8DBE5", "body on dark"),
                                  ("text3", "#90939E", "secondary"), ("ph", "#464646", "placeholder")]),
              ("Accent and states", [("accent", "#B1F75D", "primary actions, selection"), ("a10", "#B1F75D1A", "selected fill"), ("on", "#1C1C1C", "text on accent"),
                                     ("red", "#FF453A", "delete, cut"), ("orange", "#FF9F0A", "warnings")])]
    out = ""
    for g, items in groups:
        sw = "".join(f'<div style="width: 130px"><div style="height: 64px; border-radius: 12px; background: {hx}; border: 1px solid {C["line"]}"></div>'
                     f'<div style="font-size: 13px; font-weight: 500; margin-top: 8px">{n}</div><div class="mono">{hx}</div><div class="cap" style="margin-top: 2px">{u}</div></div>'
                     for n, hx, u in items)
        out += f'<div class="lbl" style="margin: 18px 0 10px">{g}</div><div style="display: flex; gap: 14px; flex-wrap: wrap">{sw}</div>'
    card("Colors", "Foundations", "Surfaces, text, accent", 860, "Foundations", "Colours",
         "Koyu tema, tek vurgu rengi (#B1F75D). iPad'de yeni renk yok; kenar çubuğu <b>card</b>, editör sahnesi <b>stage</b>.", out,
         """# Colours

From `apps/mobile/src/constants/color.ts`. The iPad proposal adds no colour.""")


def typography():
    rows = [("Title · h1", "28 / 36", "SemiBold 600", '<span class="h1">Start a new project</span>'),
            ("Section · h2", "20 / 28", "SemiBold 600", '<span class="h2">Set up your AI edit</span>'),
            ("Panel title · h3", "16 / 24", "SemiBold 600", '<span class="h3">Clip 1</span>'),
            ("Button", "15", "SemiBold 600", '<span class="btn-g">Export Video</span>'),
            ("Body", "13 / 19", "Regular 400", '<span class="b">Pick a video from your gallery. We\'ll open it in the editor.</span>'),
            ("Label", "11 · caps", "Medium 500", '<span class="lbl">Clip actions</span>'),
            ("Rail label", "10", "Medium 500", f'<span style="font-size: 10px; font-weight: 500; color: {C["text2"]}">Auto Zoom</span>')]
    tr = "".join(f'<tr><td style="width: 170px">{a}<div class="mono">{b} · {c}</div></td><td>{d}</td></tr>' for a, b, c, d in rows)
    body = (f'<div class="panel"><table>{tr}</table></div>'
            f'<div class="panel" style="margin-top: 14px; font-size: 13px; line-height: 20px; color: {C["text2"]}">'
            f'<b style="color: {C["orange"]}">Dikkat:</b> Uygulamada ağırlığı font yüzü taşır (Poppins-Medium, Poppins-SemiBold). Poppins yüzünün yanına '
            f'<span class="mono">fontWeight</span> yazmak RN 0.83+ üzerinde Black çizdirir. Yalnız 400/500/600 dosyaları paketli.</div>')
    card("Typography", "Foundations", "Poppins 400 · 500 · 600", 760, "Foundations", "Typography", "Tek aile: Poppins. iPad'de aynı ölçek; başlıklar ekran büyüdü diye büyümez, sütun sayısı artar.", body,
         """# Typography

From `apps/mobile/src/constants/fontFamily.ts`. The weight comes from the face (`Poppins-SemiBold`), never from a
`fontWeight` next to it.""")


def sizes():
    items = [("Pill", "100", "buttons, chips"), ("Sheet", "20–24", "form sheets, popovers"), ("Card", "16", "cards, tool tiles"), ("Tile", "13", "rail items, grid buttons"),
             ("Control", "11", "square buttons, fields"), ("Clip", "8", "timeline clips")]
    r = "".join(f'<div style="width: 136px"><div style="height: 70px; border-radius: {v.split("–")[0]}px; border: 2px solid {C["accent"]}; background: {C["a10"]}"></div>'
                f'<div style="font-size: 13px; font-weight: 500; margin-top: 8px">{n} · {v}</div><div class="cap" style="margin-top: 2px">{u}</div></div>' for n, v, u in items)
    dims = [("Gutter", "16 pt (iPhone) · 24 pt (iPad content)"), ("Touch target", "≥ 44 pt; rail items 68 × 50"), ("Top bar", "56 pt, starts at x 96 (window controls)"),
            ("Tool rail", "84 pt"), ("Inspector", "320 pt docked · floats at 700–1023 pt"), ("Sidebar", "280 pt"), ("Timeline rows", "video 62 · captions/text 30 · audio 40")]
    t = "".join(f'<tr><td style="width: 200px">{a}</td><td style="color: {C["text2"]}">{b}</td></tr>' for a, b in dims)
    card("SizesRadius", "Foundations", "Radii, spacing, iPad panel widths", 700, "Foundations", "Sizes and radius",
         "iPhone'daki yarıçaplar aynen kalır. iPad'e özgü ölçüler: kenar çubuğu, araç çubuğu, inspector ve pencere düğmeleri için bırakılan alan.",
         f'<div style="display: flex; gap: 12px">{r}</div><div class="panel" style="margin-top: 22px"><table>{t}</table></div>',
         """# Sizes and radius

Radii as the app uses them today. iPad panel widths are the proposal's (`design/tools/gen_app.py`).""")


def icons():
    names = sorted(ICONS)
    cells = "".join(f'<div style="width: 98px; height: 78px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 7px; border-radius: 12px; background: {C["bg"]}">'
                    f'{icon(n, 24, C["text"])}<span class="mono" style="font-size: 9.5px">{n}</span></div>' for n in names)
    card("Icons", "Foundations", f"{len(names)} icons from the app's set", 1240, "Foundations", "Icons",
         "Uygulamanın ikon seti (Figma sayfası 656:11030, <span class=\"mono\">&lt;Icon&gt;</span>). Setin çizimi olmayan beş iPad ikonu (kenar çubuğu, ev, ızgara, kişi, yardım) aynı çizgi kalınlığıyla eklenmeli.",
         f'<div style="display: flex; flex-wrap: wrap; gap: 6px">{cells}</div>',
         """# Icons

`apps/mobile/src/components/common/icons/generated/iconGlyphs.tsx`, drawn by `<Icon>`. Needed for iPad and missing
from the set: sidebar toggle, home, grid (All tools), person (account), help.""")


def layers():
    kinds = [("media", "Video / photo", "video"), ("caption", "Captions", "captions"), ("text", "Text", "text"), ("audio", "Music, voiceover, dub", "music"), ("sticker", "Sticker", "sticker")]
    row = "".join(f'<div style="display: flex; align-items: center; gap: 14px; height: 52px"><span style="width: 48px; height: 40px; border-radius: 9px; background: {C["card"]}; position: relative; display: flex; align-items: center; justify-content: center; overflow: hidden">'
                  f'<span style="position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: {KIND[k]}"></span>{icon(i, 16, C["text2"])}</span>'
                  f'<span style="width: 260px; height: 28px; border-radius: 7px; background: {KIND[k]}"></span><span style="font-size: 13px">{l}</span><span class="mono">{KIND[k]}</span></div>' for k, l, i in kinds)
    tl = rel(872, 330, ed.timeline(0, 0, 872, 330, select="clip", voiceover=True), C["bg"])
    card("LayerColors", "Editor", "Row colours and the timeline", 900, "Editor", "Layers and timeline",
         "Her satır türünün rengi LayerLabel'dan gelir. iPad'de satır başlıkları yapışkandır (kaydırınca kaybolmaz) ve bütün satırlar aynı anda görünür.",
         f'<div class="panel">{row}</div><div style="margin-top: 16px">{tl}</div><div class="cap">Seçili klip: yeşil çerçeve, iki ucunda kırpma tutamacı; üstte Böl ⌘B · Çoğalt ⌘D · Sil ⌫ ve yakınlaştırma.</div>',
         """# Layers and timeline

Colours: `LAYER_KIND_COLORS` in `apps/mobile/src/components/editStudio/advance/LayerLabel.tsx`. Rows: flat timeline
model (no primary video, up to five rows). The iPad timeline is `ed.timeline()` in `design/tools/editor.py`.""")


def buttons():
    b = (f'<div style="display: flex; gap: 14px; flex-wrap: wrap; align-items: center">'
         f'<span class="btn-g">{icon("plus", 18, C["on"])}New project</span><span class="btn-g">Export Video</span>'
         f'<span class="btn-g">Create dub {credit_badge("42")}</span><span class="btn-s">Change clip</span><span class="btn-s">Reset</span>'
         f'<span class="btn-g" style="background: {C["red"]}; color: #fff">Remove 5 · −4.0 s</span></div>'
         f'<div style="display: flex; gap: 14px; margin-top: 22px; align-items: center">{round_btn("chevron-left", 38, label="Back")}{round_btn("close", 32, isz=14, color=C["text3"])}'
         f'{sq_btn("undo", label="Undo")}{sq_btn("redo", label="Redo", color=C["text3"])}'
         f'<span style="width: 46px; height: 46px; border-radius: 50%; background: {C["accent"]}; display: flex; align-items: center; justify-content: center">{icon("plus", 22, C["on"])}</span>'
         f'<span style="width: 34px; height: 34px; border-radius: 50%; background: {C["accent"]}; display: flex; align-items: center; justify-content: center">{icon("play", 16, C["on"])}</span></div>')
    card("Buttons", "Controls", "Primary, secondary, round, square, destructive", 520, "Controls", "Buttons",
         "Birincil eylem yeşil hap; ikincil koyu hap. Kredi harcayan eylem fiyatını düğmenin içinde gösterir. iPad'de düğmeler sayfayı boydan boya kaplamaz: form sayfasının sağ bölmesinde ya da altında durur.",
         f'<div class="panel">{b}</div>',
         """# Buttons

Primary (`btn-g`), secondary (`btn-s`), round and square icon buttons, the floating add button, the play button.""")


def choices():
    body = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px">'
            f'<div class="panel"><div class="lbl" style="margin-bottom: 12px">Chips</div>{chips(["Shorts & posts", "Stories", "Video edits"], "Shorts & posts")}'
            f'<div class="lbl" style="margin: 20px 0 12px">Segmented</div>{seg(["Clip", "Adjust", "Filters", "Zoom"], "Clip", 380)}</div>'
            f'<div class="panel"><div class="lbl" style="margin-bottom: 12px">Slider</div>{slider("Volume", "80%", .8, 380)}<div style="height: 16px"></div>{slider("Temperature", "+12", .62, 380, center=True)}'
            f'<div class="lbl" style="margin: 20px 0 12px">Switch</div><div style="display: flex; gap: 14px">{switch(True)}{switch(False)}</div></div></div>')
    card("Choices", "Controls", "Chips, segmented, sliders, switches", 560, "Controls", "Choices",
         "Bir kez seçilen her şey: sekmeler segmented, filtreler chip, değerler slider. iPad'de slider'lar inspector genişliğinde (280 pt) ve klavye ok tuşlarıyla da değişir.",
         body, """# Choices

Chips, segmented controls, sliders (from-zero and centred) and switches as `parts.py` draws them.""")


def rail_card():
    r = rel(84, 754, ed.rail(0, 0, 84, 754, "Captions"), C["bg"])
    expl = (f'<div style="flex: 1; font-size: 13.5px; line-height: 22px; color: {C["text2"]}">'
            f'<div class="lbl" style="margin-bottom: 8px">Durumlar</div>'
            f'<div class="row" style="margin-bottom: 8px"><span style="width: 52px; height: 44px; border-radius: 13px; background: {C["a10"]}; display: flex; align-items: center; justify-content: center">{icon("captions", 22, C["accent"])}</span>Açık araç (paneli inspector’da)</div>'
            f'<div class="row" style="margin-bottom: 8px"><span style="width: 52px; height: 44px; display: flex; align-items: center; justify-content: center; position: relative">{icon("zoom", 22)}<span style="position: absolute; right: 8px; top: 6px">{dot(C["accent"], 5)}</span></span>Projeye uygulanmış</div>'
            f'<div class="row" style="margin-bottom: 18px"><span style="width: 52px; height: 44px; display: flex; align-items: center; justify-content: center; position: relative">{icon("waveform", 22)}<span style="position: absolute; right: 6px; top: 4px">{icon("spark", 11, C["accent"])}</span></span>Kredi harcar</div>'
            f'<div class="lbl" style="margin-bottom: 8px">Kurallar</div>'
            f'Araç çubuğu iPhone\'daki “+” menüsünü (Media, Text, Sticker, Sound) ve alt araç satırını (Captions … Canvas) tek sütunda toplar. '
            f'Kaydırma yok: 11 araç 834 pt yüksekliğe sığar. İmleçle üzerine gelince ad ve kısayol ipucu çıkar. Yeni araç eklenirse grubu (Add / AI / Project) belli olmalı.</div>')
    card("ToolRail", "Editor", "Every editor tool, always visible", 900, "Editor", "Tool rail",
         "iPad editörünün ana fikri: hiçbir araç bir menünün ya da kaydırılan bir satırın arkasında değil.",
         f'<div style="display: flex; gap: 32px">{r}{expl}</div>', """# Tool rail

Proposal. Today the tools live in the bottom tool row (`EditStudioBottomView`) and the `+` add menu (`ActionMenu`).""")


def inspector_card():
    a = rel(320, 760, ed.inspector(0, 0, 320, 760, "Clip 1", ins.clip(), tabs=["Clip", "Adjust", "Filters", "Zoom"], tab_on="Clip", icon_name="video", subtitle="0:00 – 0:09.6 · from your library"), C["bg"])
    b = rel(320, 760, ed.inspector(0, 0, 320, 760, "Dubbing", ins.dubbing(), icon_name="waveform", footer=f'<span class="btn-g" style="flex: 1">Create dub {credit_badge("42")}</span>'), C["bg"])
    expl = (f'<div style="flex: 1; font-size: 13px; line-height: 21px; color: {C["text2"]}"><div class="lbl" style="margin-bottom: 8px">Ne zaman ne gösterir</div>'
            f'Hiçbir şey seçili değil → <b>Project</b> (oran, arka plan, uygulanan AI araçları).<br>Klip seçili → <b>Clip · Adjust · Filters · Zoom</b> sekmeleri.<br>'
            f'Araç çubuğundan bir araç → o aracın paneli.<br><br>iPhone\'daki her alt sayfa (Adjust, Ratio, Volume, Speed, Zoom, Filters, Dub, Add Text, Sound) burada bir sekme ya da panel olur; önizleme kapanmaz.<br><br>'
            f'Alt çubuk yalnız onay isteyen panellerde: Done / Reset, Create dub, Remove.</div>')
    card("Inspector", "Editor", "The panel that replaces the iPhone's sheets", 880, "Editor", "Inspector",
         "Sağda 320 pt. Yatayda sabit, dikeyde önizlemenin üstünde yüzer; ⌥⌘I ya da üst çubuktaki düğmeyle gizlenir.",
         f'<div style="display: flex; gap: 22px">{a}{b}{expl}</div>', """# Inspector

Proposal. Replaces the editor's bottom sheets: `EditStudioBottomSheet`, `sheetContents/*`, the Add Text and Sound
screens and the AI Dubbing screen.""")


def sidebar_card():
    s = rel(280, 834, sh.sidebar(834), C["card"])
    expl = (f'<div style="flex: 1; font-size: 13px; line-height: 21px; color: {C["text2"]}"><div class="lbl" style="margin-bottom: 8px">Neyi birleştirir</div>'
            f'Başlıktaki menü (Projeler çekmecesi), profil düğmesi (Ayarlar), arama ve “What\'s your idea?” (Yardım) tek yerde.<br><br>'
            f'≥ 1024 pt: hep açık. 700–1023 pt: başlıktaki düğmeyle üstte açılır. &lt; 700 pt: iPhone\'daki çekmece.<br><br>'
            f'Projeler: son 6–8 proje; “See all” sayfa olarak açar (ızgara, arama, sağ tık menüsü). Yüklemeler satırı çalışan işi sayar.<br><br>'
            f'<b>Yeni metin:</b> “Uploads”, “1 running”, “See all”, “⌘K” — en.json ve tr.json\'a eklenmeli.</div>')
    card("Sidebar", "Navigation", "Projects, tools, help and account", 920, "Navigation", "Sidebar",
         "iPad'in ana gezinmesi. Pencere düğmeleri sol üstte kaldığı için içerik 54 pt aşağıdan başlar.", f'<div style="display: flex; gap: 32px">{s}{expl}</div>',
         """# Sidebar

Proposal. Today: `ProjectsDrawerScreen`, the Home header's menu and profile buttons, `SettingsSheetScreen`,
`HelpChatScreen`.""")


def home_card():
    deck = rel(872, 88, sh.tool_deck(0, 0, 872, n=7))
    ideas = "".join(f'<img src="../assets/media/{s}" alt="" style="width: 160px; height: 284px; object-fit: cover; border-radius: 16px">' for s in sh.IDEAS[:5])
    tools = rel(872, 256, sh.all_tools(0, 0, 872, cols=3))
    card("HomeCards", "Home", "Tool deck, idea cards, tool cards", 980, "Home", "Home cards",
         "iPhone'daki kartlar aynen kalır, sayılar değişir: deste 4 → 6 araç, fikir ızgarası 2 → 3 (dikey) / 4 (yatay) sütun.",
         f'<div class="lbl" style="margin-bottom: 10px">Tool deck</div>{deck}<div class="lbl" style="margin: 22px 0 10px">Idea cards</div><div style="display: flex; gap: 12px">{ideas}</div>'
         f'<div class="lbl" style="margin: 22px 0 10px">All tools</div>{tools}',
         """# Home cards

`apps/mobile/src/constants/homeTools.ts` (tools, icons, groups), copy from `HOME_TOOLS` in `en.json`; idea cards are
the panel's home flows (covers cropped from the iPhone captures).""")


def overlays():
    menu = rel(260, 380, sh.context_menu(10, 10, [("Open in Editor", "edit-studio"), ("Rename", "edit"), ("Duplicate", "duplicate"), "-", ("Share video", "share"), ("Copy Transcript", "copy"), "-", ("Delete Project", "delete", "red")]))
    tip = (f'<div style="position: relative; height: 80px"><span style="position: absolute; left: 0; top: 24px">{sq_btn("ai-trim", 52, 44, isz=22)}</span>'
           f'<span class="tip" style="left: 64px; top: 30px">Split · ⌘B</span></div>')
    rows = [("Bottom sheet (iPhone)", "Form sheet, ortada, 540–1000 pt", "Seçimler, kurulum adımları, dil, dışa aktarma"),
            ("Bottom sheet (iPhone)", "Popover, düğmeye oklu", "Ayarlar, oran, hız gibi kısa listeler"),
            ("Editör alt sayfası", "Inspector paneli", "Adjust, Filters, Volume, Speed, Zoom, Dub, Text, Sound"),
            ("Uzun basma menüsü", "Context menu (uzun bas ya da sağ tık)", "Proje, klip, altyazı kelimesi"),
            ("Tam ekran sayfa", "İki bölmeli sayfa ya da yan panel", "Yardım sohbeti, araç girişleri")]
    t = "".join(f'<tr><td>{a}</td><td style="color: {C["text"]}">{b}</td><td style="color: {C["text3"]}">{c}</td></tr>' for a, b, c in rows)
    card("Overlays", "Overlays", "Sheets become form sheets, popovers and panels", 820, "Overlays", "Sheets on iPad",
         "iPhone'da her şey alttan açılan bir sayfa. iPad'de içeriğin yerine geçmeyen üç kalıp var; hangisinin kullanılacağı tabloda.",
         f'<div class="panel"><table><tr><th>iPhone</th><th>iPad</th><th>Nerede</th></tr>{t}</table></div>'
         f'<div style="display: flex; gap: 40px; margin-top: 18px; align-items: flex-start">{menu}<div><div class="lbl" style="margin-bottom: 6px">Pointer hover</div>{tip}</div></div>',
         """# Sheets on iPad

Today: `@gorhom/bottom-sheet` route sheets (`RouteBottomSheet`), native formSheets with `fitToContents`, action sheets.
iPad: `presentation: 'formSheet'` without `fitToContents` at regular width, `UIPopoverPresentationController` for
popovers, context menus via `UIContextMenuInteraction` (react-native-ios-context-menu or a native module).""")


def breakpoints():
    rows = [("≥ 1024 pt", "regular", "iPad landscape; Stage Manager wide window; external display", "Sidebar open · rail · inspector docked · 4 idea columns"),
            ("700 – 1023 pt", "medium", "iPad portrait; ⅔ Split View", "Sidebar behind a button · rail · inspector floats · 3 idea columns"),
            ("< 700 pt", "compact", "½ and ⅓ Split View; Slide Over; iPhone", "The iPhone layout, unchanged")]
    t = "".join(f'<tr><td style="color: {C["accent"]}; font-weight: 600; width: 120px">{a}</td><td style="width: 90px">{b}</td><td style="color: {C["text3"]}">{c}</td><td>{d}</td></tr>' for a, b, c, d in rows)
    code = ("const { width } = useWindowDimensions();\nconst layout = width >= 1024 ? 'regular' : width >= 700 ? 'medium' : 'compact';")
    todo = ["Info.plist / pbxproj: TARGETED_DEVICE_FAMILY = \"1,2\" (bugün yalnız iPhone).",
            "src/constants/layout.ts ekran boyutunu bir kez okuyor (67 kullanım, ~43 dosya) → useWindowDimensions ile canlı ölçü.",
            "Editör araç satırı width / 3.5 ile hesaplanıyor; Home 2 sütun sabit; çekmece 300 pt sabit.",
            "UIRequiresFullScreen yok: Split View ve Stage Manager açılır; her genişlik yukarıdaki üç düzenden birine düşmeli.",
            "Dikeyden yataya dönüşte oynatıcı ve zaman çizelgesi yeniden ölçülmeli (bugün iPhone'da dönüş kapalı)."]
    li = "".join(f'<li style="margin-bottom: 6px">{esc(x)}</li>' for x in todo)
    card("Breakpoints", "iPad", "Three layouts by window width", 760, "iPad", "Breakpoints",
         "Cihaz ya da yön değil, pencerenin genişliği karar verir. Bu, Split View ve Stage Manager'ı da kendiliğinden kapsar.",
         f'<div class="panel"><table><tr><th>Genişlik</th><th>Ad</th><th>Nerede olur</th><th>Düzen</th></tr>{t}</table></div>'
         f'<div class="panel" style="margin-top: 14px"><div class="lbl" style="margin-bottom: 8px">Kodda</div><pre class="mono" style="margin: 0; color: {C["text2"]}; font-size: 12.5px">{esc(code)}</pre></div>'
         f'<div class="panel" style="margin-top: 14px; font-size: 13px; line-height: 20px; color: {C["text2"]}"><div class="lbl" style="margin-bottom: 8px">Bugün kırılanlar</div><ul style="margin: 0; padding-left: 18px">{li}</ul></div>',
         """# Breakpoints

Proposal. What blocks it today: `UIDeviceFamily = [1]` in the built Info.plist (no `TARGETED_DEVICE_FAMILY` in the
project), and `apps/mobile/src/constants/layout.ts`, which reads the window size once.""")


def keyboard():
    groups = [("Playback", [("Space", "Play / pause"), ("J K L", "Back · pause · forward"), ("← →", "One frame"), ("⇧ ← →", "One second"), ("Home / End", "Start / end")]),
              ("Edit", [("⌘Z / ⇧⌘Z", "Undo / redo"), ("⌘B", "Split at playhead"), ("⌘D", "Duplicate"), ("⌫", "Delete"), ("⌥[ / ⌥]", "Trim start / end to playhead"), ("⌘T", "Add transition")]),
              ("Panels", [("⌥⌘I", "Show / hide inspector"), ("⌃⌘S", "Show / hide sidebar"), ("⌘ + / ⌘ −", "Zoom the timeline"), ("⌘E", "Export"), ("⌘K", "Search tools and ideas"), ("⌘N", "New project")])]
    cols = ""
    for g, items in groups:
        r = "".join(f'<div style="display: flex; justify-content: space-between; align-items: center; height: 38px; border-bottom: 1px solid {C["line2"]}"><span style="font-size: 13px; color: {C["text2"]}">{b}</span>'
                    f'<span style="display: flex; gap: 4px">{"".join(f"<span class=kbd>{k}</span>" for k in a.split(" ") if k not in ("/",))}</span></div>' for a, b in items)
        cols += f'<div class="panel" style="flex: 1"><div class="lbl" style="margin-bottom: 6px">{g}</div>{r}</div>'
    card("Keyboard", "iPad", "Shortcuts the menu bar lists", 560, "iPad", "Keyboard",
         "Magic Keyboard ile editör klavyeden kullanılabilmeli. iPadOS 26+ menü çubuğu bu komutları kısayollarıyla listeler (UIMenuBuilder / UIKeyCommand).",
         f'<div style="display: flex; gap: 14px">{cols}</div>', """# Keyboard

Proposal. Registered with `UIKeyCommand` in a `buildMenu(with:)` override so the iPadOS menu bar lists them; the JS side
gets them through one native module that emits the command name.""")


def pointer():
    drop = rel(420, 200, sh.hero(0, 0, 420, 176, dropping=True).replace("Start a new project", "Start a new project"), C["stage"])
    items = [("Hover", "Araç çubuğu ve küçük düğmeler: ad + kısayol ipucu; klip kenarında imleç kırpma okuna döner."),
             ("Secondary click", "Proje, klip ve altyazı kelimesinde context menu (uzun basmayla aynı menü)."),
             ("Drag in", "Photos ya da Files'tan video: Home'a bırakınca yeni proje, zaman çizelgesine bırakınca o noktaya klip."),
             ("Drag out", "Dışa aktarılmış video Photos, Files ya da Mail'e sürüklenebilir."),
             ("Pinch", "Zaman çizelgesinde yakınlaştırma; önizlemede iki parmakla klip ölçeği (bugünkü gibi).")]
    t = "".join(f'<tr><td style="width: 150px; color: {C["text"]}">{a}</td><td style="color: {C["text2"]}">{b}</td></tr>' for a, b in items)
    card("PointerDrag", "iPad", "Pointer, context menus, drag and drop", 620, "iPad", "Pointer and drag and drop",
         "iPad'de video çoğu zaman başka bir uygulamadan gelir. Sürükle-bırak, galeri seçicisine gitmeden proje başlatır.",
         f'<div style="display: flex; gap: 24px"><div>{drop}<div class="cap">Bırakma alanı, sürükleme üstündeyken</div></div><div class="panel" style="flex: 1"><table>{t}</table></div></div>',
         """# Pointer and drag and drop

Proposal. Drop: `UIDropInteraction` on Home and the timeline (UTType.movie, .image); drag out: `UIDragInteraction` on
the export result. Hover: `UIPointerInteraction` / `.hoverEffect`.""")


README = """# voio · design system

Bu sayfa voio uygulamasının iPad hazırlığı için yapıldı: bugünkü iPhone ekranları, iPad'de bugün nasıl göründüğü ve
iPad için önerilen düzen. Kartlar uygulamanın kendi token'ları (renk, Poppins, ikon seti) ile çizildi; canvas
çerçeveleri de aynı parçalarla çiziliyor (`design/tools/`).

## Sayfalar (App)

- **iPad · öneri** — 28 ekran. Editör önce: yatay (10 durum + dışa aktarma + menü çubuğu), dikey, dar pencere. Sonra
  ana ekran, kenar çubuğu, Tüm araçlar, Projeler, Ayarlar, Yardım, video fikri ve akışlar.
- **iPad · bugün** — build 24, iPad Pro 11 (M5) simülatörü, iPadOS 27.2. Uygulama yalnız iPhone için derleniyor
  (`UIDeviceFamily = [1]`), iPad onu telefon boyutlu bir pencerede açıyor.
- **iPhone · mevcut** — uygulamanın bugünkü iPhone ekranları (iPhone simülatörü, prod'a giriş yapmamış kullanıcı,
  hiçbir AI aracı çalıştırılmadı). Sarı notlar yakalama sırasında görülen sorunlar.

## iPad önerisinin ilkeleri

1. **Her araç tek dokunuş.** Editörde soldaki araç çubuğu iPhone'daki “+” menüsü ile alt araç satırının hepsini tutar.
2. **Önizleme küçülmez.** Paneller önizlemenin ya da zaman çizelgesinin yerini almaz; zaman çizelgesi bütün satırları
   aynı anda gösterir.
3. **Sayfa değil panel.** iPhone'da alttan açılan her sayfa iPad'de inspector paneli, form sayfası ya da popover olur.
4. **Klavye ve imleç.** Space, ⌘B, ⌘Z…; menü çubuğu her komutu listeler; sağ tık menüsü; Photos/Files'tan sürükle-bırak.
5. **Pencere genişliği karar verir.** ≥ 1024 pt geniş, 700–1023 pt orta, < 700 pt iPhone düzeni (Split View, Slide Over).

## Uygulamaya geçiş (kod)

- Hedef aile: `TARGETED_DEVICE_FAMILY = "1,2"`; iPad için yön kilidi yok, `UIRequiresFullScreen` yok.
- `src/constants/layout.ts` ekran boyutunu bir kez okuyor (67 kullanım): `useWindowDimensions` üzerinden canlı
  ölçüye geçmeli; editör araç satırı (`width / 3.5`), Home'un 2 sütunu ve 300 pt çekmece buna bağlı.
- Sayfalar: gorhom route sheet'leri iPad'de form sheet / popover olarak sunulmalı; `fitToContents` formSheet'ler
  geniş ekranda sabit boyut almalı.
- Editör: yeni bir “regular” düzen (rail + inspector) mevcut bileşenleri yeniden kullanır; sheetContents/* içerikleri
  inspector panellerine taşınır.
- Klavye: `UIKeyCommand` + menü çubuğu; sürükle-bırak: `UIDropInteraction`.
- Adapty akışları telefon için tasarlı: iPad'de telefon genişliğinde bir sayfada sunulur (dashboard'da iPad düzeni ayrıca kurulabilir).

## Yeni metinler

iPad'e özgü metinler henüz `en.json` / `tr.json`'da yok: “or drop a video here”, “Drop to open in the editor”,
“Uploads”, “1 running”, “See all”, menü çubuğu komut adları, kısayol ipuçları.

## Yeniden üretmek

```
python3 design/tools/gen_app.py --captures <yakalama klasörü>   # app canvas + çerçeveler
python3 design/tools/gen_system.py                               # bu sayfa
python3 design/tools/build_data.py && python3 design/tools/render.py   # görüntüleyici verisi ve küçük resimler
```
"""


def main():
    os.makedirs(os.path.join(OUT, "components"), exist_ok=True)
    for f in (cover, colors, typography, sizes, icons, layers, buttons, choices, rail_card, inspector_card, sidebar_card, home_card, overlays, breakpoints, keyboard, pointer):
        f()
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write(README)
    print(len(os.listdir(os.path.join(OUT, "components"))), "cards")


if __name__ == "__main__":
    main()
