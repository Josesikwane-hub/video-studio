#!/usr/bin/env python3
"""Reads every story JSON and writes tracker.html (pink = needs you, glowing = Claude editing, green = done)."""
import glob
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = {
    "pink": "NEEDS YOU",
    "glowing": "CLAUDE IS EDITING",
    "green": "DONE",
}

cards = []
counts = {"pink": 0, "glowing": 0, "green": 0}
for path in sorted(glob.glob(os.path.join(ROOT, "channels", "*", "stories", "*.json"))):
    s = json.load(open(path))
    status = s.get("status", "pink")
    if status not in LABELS:
        status = "pink"
    counts[status] += 1
    channel = path.split(os.sep)[-3].replace("_", " ").title()
    cards.append(
        f'<div class="card {status}"><div class="tag">{LABELS[status]}</div>'
        f'<h3>{html.escape(s.get("title", s["id"]))}</h3>'
        f'<p class="ch">{html.escape(channel)} &middot; {html.escape(s["id"])}</p>'
        f'<p>{html.escape(s.get("note", ""))}</p></div>'
    )

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Studio Tracker</title>
<style>
  body {{ background:#0c0c10; color:#e8e8e8; font-family:system-ui,sans-serif; margin:0; padding:24px; }}
  h1 {{ margin:0 0 4px; }}
  .sum {{ color:#999; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:16px; }}
  .card {{ border-radius:12px; padding:16px; background:#16161c; border:2px solid; }}
  .card h3 {{ margin:8px 0 4px; font-size:1.05rem; }}
  .card p {{ margin:4px 0; font-size:.9rem; color:#bbb; }}
  .ch {{ color:#777 !important; font-size:.8rem !important; }}
  .tag {{ display:inline-block; font-size:.7rem; font-weight:700; letter-spacing:.08em; padding:3px 8px; border-radius:6px; color:#0c0c10; }}
  .pink {{ border-color:#ff5fa2; }}   .pink .tag {{ background:#ff5fa2; }}
  .green {{ border-color:#3ddc84; }}  .green .tag {{ background:#3ddc84; }}
  .glowing {{ border-color:#ffe066; box-shadow:0 0 18px #ffe06680; animation:glow 1.8s ease-in-out infinite alternate; }}
  .glowing .tag {{ background:#ffe066; }}
  @keyframes glow {{ from {{ box-shadow:0 0 6px #ffe06655; }} to {{ box-shadow:0 0 26px #ffe066cc; }} }}
</style></head><body>
<h1>Studio Tracker</h1>
<div class="sum">{counts['pink']} need you &middot; {counts['glowing']} being edited &middot; {counts['green']} done</div>
<div class="grid">{''.join(cards) or '<p>No stories yet.</p>'}</div>
</body></html>"""

open(os.path.join(ROOT, "tracker.html"), "w", encoding="utf-8").write(page)
print("tracker.html written", counts)
