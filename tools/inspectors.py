"""Inspector panel bodies (the right column of the iPad editor). Each returns HTML for a 280 pt wide column."""
from dc import esc, icon
from parts import C, KIND, MEDIA, slider, switch, seg, chips, section, dot, credit_badge
from editor import ratio_cards, list_row, grid_buttons

W = 280


def project():
    ai = (list_row("captions", "Captions", "Bold Pop · English", switch(True))
          + list_row("zoom", "Auto Zoom", "3 zooms on clip 1", switch(True))
          + list_row("censor", "Censor", "Masks swear words in captions", switch(False))
          + list_row("denoise", "Denoise", "Not run yet · about 1 min", f'<span class="chip" style="height: 28px">Run</span>'))
    more = chips(["Change caption style", "Add music", "Add a voiceover", "Trim", "Dub it", "Clean the audio"])
    return (section("Canvas", ratio_cards("9:16", W), top=18)
            + section("Content fit", seg(["Auto", "Fill", "Fit"], "Auto", W))
            + section("AI on this project", ai, gap=4)
            + section("Anything else?", more)
            + f'<div class="b" style="margin-top: 18px; font-size: 11.5px">3 clips · 0:42 · exports 1080 × 1920</div>')


def clip():
    rot = seg(["0°", "90°", "180°", "270°"], "0°", W)
    fades = (f'<div style="display: flex; gap: 8px; margin-top: 12px">'
             f'<div style="flex: 1"><div class="b" style="font-size: 11.5px; margin-bottom: 6px">Fade in</div>{seg(["Off", "0.5 s", "1 s"], "Off")}</div>'
             f'<div style="flex: 1"><div class="b" style="font-size: 11.5px; margin-bottom: 6px">Fade out</div>{seg(["Off", "0.5 s", "1 s"], "0.5 s")}</div></div>')
    acts = grid_buttons([("copy", "Replace"), ("reverse", "Reverse"), ("ai-trim", "Split"), ("captions", "Captions"),
                         ("waveform", "Dub"), ("delete", "Delete", C["red"])], 3, W, 60)
    return (section("Speed", seg(["0.5×", "0.75×", "1×", "1.5×", "2×"], "1×", W), top=18)
            + section("Sound", slider("Volume", "80%", 0.8, W) + fades)
            + section("On the canvas", seg(["Fill the canvas", "Box"], "Fill the canvas", W))
            + section("Rotate", rot)
            + section("Clip actions", acts)
            + f'<div style="display: flex; align-items: center; justify-content: space-between; margin-top: 16px"><span style="font-size: 13px; color: {C["text2"]}">Clean audio (Denoise)</span>{switch(False)}</div>')


def adjust():
    sl = [("Exposure", "0", .5), ("Brilliance", "+12", .56), ("Highlights", "−20", .4), ("Shadows", "+15", .575),
          ("Saturation", "+8", .54), ("Vibrance", "+10", .55), ("Warmth", "0", .5), ("Clarify", "0", .5), ("Straighten", "0", .5)]
    sliders = "".join(f'<div style="margin-top: 16px">{slider(a, b, c, W, center=True)}</div>' for a, b, c in sl)
    return (f'<div style="margin-top: 16px">{chips(["Light & colour", "White balance", "HSL", "Style"], "Light & colour", 6)}</div>'
            + f'<div style="margin-top: 4px">{slider("Auto Edit", "On", 1.0, W)}</div>' + sliders)


FILTERS = [("None", ""), ("Mono", "grayscale(1)"), ("Noir", "grayscale(1) contrast(1.5)"), ("Chrome", "saturate(1.4) contrast(1.1)"),
           ("Fade", "contrast(.8) brightness(1.1) saturate(.8)"), ("Instant", "sepia(.3) saturate(1.3)"), ("Process", "hue-rotate(-12deg) saturate(1.2)"),
           ("Tonal", "grayscale(1) brightness(1.1)"), ("Transfer", "sepia(.2) hue-rotate(10deg)"), ("Sepia", "sepia(1)"),
           ("Invert", "invert(1)"), ("Posterize", "contrast(2) saturate(1.6)")]


def filters():
    cells = ""
    for i, (name, f) in enumerate(FILTERS):
        on = name == "Instant"
        cells += (f'<div style="display: flex; flex-direction: column; gap: 5px; align-items: center">'
                  f'<div style="position: relative; width: 86px; height: 86px; border-radius: 12px; overflow: hidden; box-shadow: 0 0 0 {2 if on else 1}px {C["accent"] if on else C["line"]}">'
                  f'<img src="{MEDIA}/main-2.jpg" alt="" style="width: 86px; height: 120px; object-fit: cover; margin-top: -14px; filter: {f or "none"}"></div>'
                  f'<span style="font-size: 11px; font-weight: 500; color: {C["accent"] if on else C["text2"]}">{name}</span></div>')
    grid = f'<div style="display: grid; grid-template-columns: repeat(3, 86px); gap: 12px 11px; margin-top: 18px">{cells}</div>'
    return grid + f'<div style="margin-top: 18px">{slider("Strength", "70%", .7, W)}</div>'


TEXT_STYLES = [("Aa", "#FFFFFF", "transparent", 600), ("Aa", "#1C1C1C", C["accent"], 700), ("Aa", "#FFFFFF", "#000000", 600),
               ("Aa", "#F59E0B", "transparent", 700), ("Aa", "#1C1C1C", "#FFFFFF", 600), ("Aa", "#06B6D4", "transparent", 700)]
SWATCHES = ["#FFFFFF", "#000000", C["accent"], "#F59E0B", "#FF453A", "#06B6D4", "#8B5CF6", "#FF6EB4", "#34C759", "#FFD60A"]


def text():
    field = (f'<div style="margin-top: 16px; height: 64px; border-radius: 12px; background: {C["stage"]}; border: 1px solid {C["accent"]}; padding: 10px 12px; box-sizing: border-box; '
             f'font-size: 15px; color: {C["text"]}">Morning habit #1<span style="display: inline-block; width: 2px; height: 18px; background: {C["accent"]}; vertical-align: -3px; margin-left: 1px"></span></div>')
    styles = ""
    for i, (t, col, bgc, wt) in enumerate(TEXT_STYLES):
        on = i == 1
        styles += (f'<div style="height: 58px; border-radius: 12px; background: {C["tile"]}; box-shadow: 0 0 0 {2 if on else 1}px {C["accent"] if on else C["line"]}; display: flex; align-items: center; justify-content: center">'
                   f'<span style="font-weight: {wt}; font-size: 20px; color: {col}; background: {bgc}; padding: 0 6px; border-radius: 5px">{t}</span></div>')
    sw = "".join(f'<span style="width: 22px; height: 22px; border-radius: 50%; background: {c}; box-shadow: 0 0 0 {2 if c == C["accent"] else 1}px {"#FFFFFF" if c == C["accent"] else C["line"]}"></span>' for c in SWATCHES)
    fonts = "".join(f'<span class="chip {"on" if f == "Poppins" else ""}" style="font-family: {f}, sans-serif">{f}</span>' for f in ("Poppins", "Anton", "Bebas Neue", "Montserrat", "Outfit"))
    return (field
            + f'<div style="margin-top: 14px">{seg(["Style", "Font", "Colour", "Highlight"], "Style", W)}</div>'
            + f'<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 16px">{styles}</div>'
            + section("Font", f'<div style="display: flex; gap: 6px; flex-wrap: wrap">{fonts}</div>', top=18)
            + f'<div style="margin-top: 18px">{slider("Size", "34 pt", .45, W)}</div>'
            + f'<div style="margin-top: 16px">{slider("Opacity", "100%", 1.0, W)}</div>'
            + section("Colour", f'<div style="display: flex; gap: 6px; flex-wrap: wrap">{sw}</div>', top=18)
            + f'<div style="display: flex; align-items: center; justify-content: space-between; margin-top: 18px"><span style="font-size: 13px; color: {C["text2"]}">Box highlight</span>{switch(True)}</div>')


LOOKS = [("Bold Pop", "#FFFFFF", C["accent"], "Poppins", 700), ("Karaoke", "#FFFFFF", "#F59E0B", "Poppins", 700),
         ("Clean", "#FFFFFF", None, "Poppins", 500), ("Boxed", "#1C1C1C", "#FFFFFF", "Poppins", 600),
         ("Impact", "#FFD60A", None, "Anton", 400), ("Neon", "#06B6D4", None, "Poppins", 700)]


def caption_looks():
    tiles = ""
    for i, (name, fg, hl, font, wt) in enumerate(LOOKS):
        on = i == 0
        word2 = (f'<span style="background: {hl}; color: #1C1C1C; padding: 0 3px; border-radius: 3px">DAY.</span>' if hl and name != "Boxed"
                 else f'<span>DAY.</span>')
        boxed = f"background: {hl}; padding: 2px 6px; border-radius: 5px;" if name == "Boxed" else ""
        tiles += (f'<div style="display: flex; flex-direction: column; gap: 5px"><div style="position: relative; height: 64px; border-radius: 12px; overflow: hidden; box-shadow: 0 0 0 {2 if on else 1}px {C["accent"] if on else C["line"]}">'
                  f'<img src="{MEDIA}/main-6.jpg" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 50% 20%; filter: brightness(.55)">'
                  f'<span style="position: absolute; left: 0; right: 0; bottom: 14px; text-align: center; font-family: {font}; font-weight: {wt}; font-size: 13px; color: {fg}; text-shadow: 0 1px 2px #0008"><span style="{boxed}">SINGLE {word2}</span></span></div>'
                  f'<span style="font-size: 11px; font-weight: 500; color: {C["accent"] if on else C["text2"]}">{name}</span></div>')
    grid = f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px 10px; margin-top: 14px">{tiles}</div>'
    return (f'<div style="margin-top: 14px">{chips(["All", "Classic", "Popular", "Trend", "Fun"], "Popular", 6, wrap=False)}</div>' + grid
            + section("Words on screen", seg(["1 word", "3 words", "Full line"], "3 words", W), top=18)
            + section("Where", seg(["In the video", "Above media"], "In the video", W), top=16)
            + f'<div style="display: flex; align-items: center; justify-content: space-between; margin-top: 16px"><span style="font-size: 13px; color: {C["text2"]}">Censor swear words</span>{switch(False)}</div>')


TRANSCRIPT = [("0:00", "Here's the one habit that doubled my views"), ("0:04", "the same time, every single day."),
              ("0:09", "I'm going to show you my favorite spot"), ("0:16", "Just finished my workout! Let's go")]


def caption_words():
    lines = ""
    for i, (t, s) in enumerate(TRANSCRIPT):
        words = s.split(" ")
        ws = ""
        for j, wd in enumerate(words):
            sel = (i == 0 and wd == "doubled")
            ws += (f'<span style="padding: 1px 3px; border-radius: 4px; {"background: " + C["accent"] + "; color: #1C1C1C;" if sel else ""}">{esc(wd)}</span> ')
        lines += (f'<div style="display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid {C["line2"]}">'
                  f'<span style="font-size: 11px; color: {C["text3"]}; width: 30px; flex: none; padding-top: 2px; font-variant-numeric: tabular-nums">{t}</span>'
                  f'<span style="font-size: 14px; line-height: 22px; color: {C["text2"]}">{ws}</span></div>')
    word_actions = grid_buttons([("edit", "Edit text"), ("spark", "Emphasize"), ("text", "Underline"), ("eyedropper", "Colour"),
                                 ("music-note", "Sound"), ("eye-off", "Hide")], 3, W, 56)
    return (f'<div class="b" style="margin-top: 14px">Tap a word to change it. The words follow the speech; edits keep their timing.</div>'
            + f'<div style="margin-top: 6px">{lines}</div>'
            + section("“doubled” · 0:02.6", word_actions, top=18))


def sound():
    rows = ""
    for name, dur, on in (("Whoosh", "0:01", False), ("Pop", "0:00.5", True), ("Camera shutter", "0:01", False), ("Bass drop", "0:02", False), ("Record scratch", "0:01", False), ("Ding", "0:01", False)):
        play = (f'<span style="width: 32px; height: 32px; border-radius: 50%; background: {C["accent"] if on else C["tile"]}; display: flex; align-items: center; justify-content: center; flex: none">'
                f'{icon("pause" if on else "play", 13, C["on"] if on else C["text"])}</span>')
        rows += (f'<div style="display: flex; align-items: center; gap: 12px; height: 50px; border-bottom: 1px solid {C["line2"]}">{play}'
                 f'<div style="flex: 1"><div style="font-size: 13.5px; font-weight: 500; color: {C["accent"] if on else C["text2"]}">{name}</div><div style="font-size: 11px; color: {C["text3"]}">{dur}</div></div>'
                 f'<span class="chip" style="height: 28px">Add</span></div>')
    search = (f'<div style="margin-top: 14px; height: 38px; border-radius: 12px; background: {C["stage"]}; border: 1px solid {C["line2"]}; display: flex; align-items: center; gap: 8px; padding: 0 12px; color: {C["ph"]}; font-size: 13px">'
              f'{icon("search", 16, C["text3"])}Search sounds</div>')
    on_project = (list_row("music", "Lo-fi morning", "Music · whole video", f'<span style="font-size: 12px; color: {C["text3"]}">0:42</span>')
                  + f'<div style="margin-top: 12px">{slider("Music volume", "25%", .25, W)}</div>')
    return (f'<div style="margin-top: 14px">{seg(["Effects", "AI Music", "Voiceover"], "Effects", W)}</div>'
            + search + f'<div style="margin-top: 12px">{chips(["All", "Viral", "Pops", "Impacts"], "All", 6, wrap=False)}</div>'
            + f'<div style="margin-top: 6px">{rows}</div>' + section("On this project", on_project, gap=4, top=20))


def dubbing():
    langs = ""
    for name, sub, on in (("Español", "Spanish", True), ("Deutsch", "German", False), ("Français", "French", False),
                          ("Português (Brasil)", "Portuguese", False), ("Italiano", "Italian", False), ("Türkçe", "Turkish", False)):
        tick = (f'<span style="width: 24px; height: 24px; border-radius: 50%; background: {C["a10"]}; display: flex; align-items: center; justify-content: center">'
                f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="{C["accent"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg></span>'
                if on else f'<span style="width: 22px; height: 22px; border-radius: 50%; border: 1.5px solid {C["ph"]}"></span>')
        langs += (f'<div style="display: flex; align-items: center; justify-content: space-between; height: 46px; border-bottom: 1px solid {C["line2"]}">'
                  f'<div><div style="font-size: 13.5px; font-weight: 500; color: {C["accent"] if on else C["text2"]}">{name}</div><div style="font-size: 11px; color: {C["text3"]}">{sub}</div></div>{tick}</div>')
    search = (f'<div style="height: 38px; border-radius: 12px; background: {C["stage"]}; border: 1px solid {C["line2"]}; display: flex; align-items: center; gap: 8px; padding: 0 12px; color: {C["ph"]}; font-size: 13px">'
              f'{icon("search", 16, C["text3"])}Search 29 languages</div>')
    return (section("What to dub", seg(["This clip", "Whole video · 3 clips"], "Whole video · 3 clips", W), top=18)
            + section("Dub into", search + f'<div style="margin-top: 4px">{langs}</div>')
            + section("Original voice", seg(["Mute", "Lower", "Keep"], "Mute", W))
            + f'<div style="margin-top: 14px; padding: 12px; border-radius: 12px; background: {C["card"]}; font-size: 12px; line-height: 18px; color: {C["text3"]}">'
              f'Your voice and words are sent to our dubbing partner. Uses <b style="color: {C["text2"]}; font-weight: 600">42 credits</b> for 0:42 · you have 310.</div>')


CUTS = [("0:01.9", "0:02.4", "0.5 s pause", "remove"), ("0:05.5", "0:06.3", "0.8 s pause", "remove"), ("0:08.8", "0:09.5", "“um”", "remove"),
        ("0:11.0", "0:11.6", "0.6 s pause", "keep"), ("0:13.9", "0:15.2", "1.3 s pause", "remove"), ("0:17.2", "0:17.8", "0.6 s pause", "remove")]


def trim_cut():
    cur = (f'<div style="margin-top: 16px; padding: 14px; border-radius: 14px; background: {C["card"]}; border: 1px solid {C["red"]}">'
           f'<div style="display: flex; align-items: center; justify-content: space-between"><span style="font-size: 15px; font-weight: 600; color: {C["text"]}">Silence 2 of 6</span>'
           f'<span style="display: flex; gap: 6px"><span class="chip" style="height: 28px; padding: 0 8px">{icon("chevron-left", 14, C["text2"])}</span><span class="chip" style="height: 28px; padding: 0 8px">{icon("chevron-right", 14, C["text2"])}</span></span></div>'
           f'<div class="b" style="margin-top: 4px">0:05.5 – 0:06.3 · 0.8 s. Drag the red edges on the timeline to change it.</div>'
           f'<div style="margin-top: 12px">{seg(["Keep", "Remove"], "Remove", W-30)}</div></div>')
    rows = ""
    for a, b, what, state in CUTS:
        rem = state == "remove"
        rows += (f'<div style="display: flex; align-items: center; gap: 10px; height: 44px; border-bottom: 1px solid {C["line2"]}">'
                 f'<span style="width: 8px; height: 8px; border-radius: 2px; background: {C["red"] if rem else C["text3"]}"></span>'
                 f'<span style="font-size: 12.5px; color: {C["text2"]}; width: 104px; font-variant-numeric: tabular-nums">{a} – {b}</span>'
                 f'<span style="flex: 1; font-size: 12px; color: {C["text3"]}">{esc(what)}</span>'
                 f'<span style="font-size: 12px; font-weight: 500; color: {C["red"] if rem else C["text3"]}">{"Remove" if rem else "Keep"}</span></div>')
    return (f'<div class="b" style="margin-top: 6px">Found on this phone, no credits. Every cut shows red on the timeline.</div>' + cur
            + section("All cuts", rows, gap=4, top=18)
            + f'<div style="margin-top: 14px"><span class="chip">{icon("search", 14, C["text2"])}Scan again</span></div>')


def canvas():
    return (section("Aspect ratio", ratio_cards("9:16", W), top=18)
            + section("Content fit", seg(["Auto", "Fill", "Fit"], "Auto", W))
            + f'<div class="b" style="margin-top: 14px">Auto fills the canvas with clips of the same shape and fits the others with a blurred background.</div>')
