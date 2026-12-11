#!/usr/bin/env bash
# Copy design/ at a commit of the voio repository into the public review checkout, check it, build and render.
#   design/tools/publish.sh <voio checkout> <commit> <review checkout>
# Then: cd <review checkout> && python3 -m http.server   (look), git add -A && git commit && git push.
set -euo pipefail
SRC="$1"; COMMIT="$2"; DST="$3"
[ -d "$DST/.git" ] || { echo "STOP: $DST is not a git checkout" >&2; exit 1; }
find "$DST" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
git -C "$SRC" archive "$COMMIT" design | tar -x -C "$DST" --strip-components=1
touch "$DST/.nojekyll"
python3 "$DST/tools/check_public.py" "$DST"
# Claude Design supplies support.js on claude.ai; a normal browser needs no script.
for d in "$DST"/app/project "$DST"/website/project; do
  if [ -d "$d" ]; then printf '/* Placeholder: Claude Design provides support.js on claude.ai. The frames need no script in a normal browser. */\n' > "$d/support.js"; fi
done
# Keep the review copy out of search engines.
python3 - "$DST" <<'PYEOF'
import os, sys
for root, dirs, files in os.walk(sys.argv[1]):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in files:
        if f.endswith(".html"):
            p = os.path.join(root, f); s = open(p, encoding="utf-8").read()
            if 'name="robots"' not in s:
                s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow">', 1)
                open(p, "w", encoding="utf-8").write(s)
PYEOF
python3 "$DST/tools/build_data.py" "$(git -C "$SRC" rev-parse --short "$COMMIT")" main
python3 "$DST/tools/render.py"
echo "Done. Look at it (cd $DST && python3 -m http.server), then commit and push."
