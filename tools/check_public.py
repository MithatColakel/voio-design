#!/usr/bin/env python3
"""Stop the update if the public site holds something that must not be public.

  python3 tools/check_public.py <site folder>

Fails on: a Firebase client file, key, certificate or env file by name; a likely key or token (Google API key,
"sk-" or Adapty-style keys, a 32-hex string); an e-mail address outside example.com; an IP address other than
127.0.0.1 / 0.0.0.0; an Apple team id field; a page that loads a script, style or font from another host.
"""
import os, re, sys

ROOT = sys.argv[1]
NAMES = re.compile(r"(^|/)(GoogleService-Info[^/]*\.plist|google-services[^/]*\.json|\.env[^/]*|\.npmrc|eas\.json|[^/]*\.(pem|p8|p12|key|keystore|jks|mobileprovision))$", re.I)
TEXT = (".html", ".js", ".json", ".md", ".css", ".py", ".sh", ".txt", ".svg")
RULES = [
    ("google api key", re.compile(r"AIza[0-9A-Za-z_\-]{30,}")),
    ("secret key", re.compile(r"\b(sk|rk|pk)_(live|test)_[0-9A-Za-z]{10,}|\bsk-[A-Za-z0-9]{20,}")),
    ("adapty key", re.compile(r"public_live_[0-9A-Za-z._\-]{10,}")),
    ("32-hex token", re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{32}(?![0-9a-fA-F])")),
    ("e-mail", re.compile(r"[A-Za-z0-9._%+\-]+@(?!example\.com\b)[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")),
    ("ip address", re.compile(r"\b(?!127\.0\.0\.1\b)(?!0\.0\.0\.0\b)(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("apple team id", re.compile(r"appleTeamId|DEVELOPMENT_TEAM\s*=\s*[A-Z0-9]{10}")),
    ("remote load", re.compile(r"<(?:script|link)[^>]+(?:src|href)=\"https?://|@import\s+url\(\"?https?://|url\(\"?https?://[^)]*\.(?:woff2?|otf|ttf)", re.I)),
]
bad = []
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in (".git", "shots")]
    for f in files:
        p = os.path.join(root, f); rel = os.path.relpath(p, ROOT)
        if NAMES.search(rel):
            bad.append((rel, "forbidden file name"))
        if not f.endswith(TEXT) or rel.startswith("tools/check_public.py"):
            continue
        s = open(p, encoding="utf-8", errors="ignore").read()
        for name, rx in RULES:
            m = rx.search(s)
            if m:
                bad.append((rel, f"{name} (line {s.count(chr(10), 0, m.start()) + 1})"))
if bad:
    for rel, why in bad:
        print(f"NOT PUBLIC: {rel}: {why}")
    sys.exit(1)
print("check_public: OK")
