#!/usr/bin/env python3
"""Extract the app's icon drawings (apps/mobile/src/components/common/icons/generated/iconGlyphs.tsx)
into tools/icons.json: {name: {size: "<path …/>…"}} with fill="currentColor", for the frame generator.

  python3 design/tools/extract_icons.py <voio checkout>
"""
import json, os, re, sys
src = open(os.path.join(sys.argv[1], "apps/mobile/src/components/common/icons/generated/iconGlyphs.tsx"), encoding="utf-8").read()
out = {}
for m in re.finditer(r'const ([a-zA-Z0-9]+?)(\d+): IconGlyph = .*?viewBox="0 0 (\d+) (\d+)"[^>]*>(.*?)</Svg>', src, re.S):
    ident, size, vw, vh, body = m.groups()
    paths = []
    for p in re.finditer(r'<Path ([^>]*?)/>', body, re.S):
        attrs = p.group(1)
        attrs = attrs.replace("fill={color}", 'fill="currentColor"').replace("stroke={color}", 'stroke="currentColor"')
        attrs = re.sub(r'fillRule=', 'fill-rule=', attrs); attrs = re.sub(r'clipRule=', 'clip-rule=', attrs)
        attrs = re.sub(r'strokeWidth=\{?"?([\d.]+)"?\}?', r'stroke-width="\1"', attrs)
        attrs = re.sub(r'strokeLinecap=', 'stroke-linecap=', attrs); attrs = re.sub(r'strokeLinejoin=', 'stroke-linejoin=', attrs)
        attrs = re.sub(r'\{([\d.]+)\}', r'"\1"', attrs)
        paths.append(f"<path {attrs.strip()}/>")
    out.setdefault(ident, {})[size] = {"vb": f"0 0 {vw} {vh}", "d": "".join(paths)}
# names in the TSX are camelCase identifiers; map back to the kebab names used by <Icon name>
names = re.findall(r'^  "?([a-z0-9-]+)"?: \{', src, re.M)
camel = lambda n: re.sub(r'-([a-z0-9])', lambda m: m.group(1).upper(), n)
final = {n: out[camel(n)] for n in names if camel(n) in out}
missing = [n for n in names if camel(n) not in out]
json.dump(final, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons.json"), "w"), separators=(",", ":"))
print(len(final), "icons", "missing:", missing)
