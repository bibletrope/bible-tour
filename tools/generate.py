#!/usr/bin/env python3
"""Generate the Bible Overview Reading Plan 2027 PWA from the source spreadsheet."""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "K5DnNkap-2027 Bible Reading Plan ESV.xlsx"
WEEKS_DIR = ROOT / "weeks"

BG_BASE = "https://www.biblegateway.com/passage/?search="
BG_VERSION = "&version=ESVUK"

SECTIONS = {
    "I. KNOWING THE HEART OF GOD THE FATHER": {
        "title": "I. Knowing the Heart of God the Father", "color": "#6e2970",
    },
    "II. TRUSTING THE WORK OF CHRIST THE SON": {
        "title": "II. Trusting the Work of Christ the Son", "color": "#983756",
    },
    "III. LIVING THE LIFE OF THE HOLY SPIRIT": {
        "title": "III. Living the Life of the Holy Spirit", "color": "#c2570f",
    },
    "GOD'S WORD": {"title": "God's Word", "color": "#197600"},
    "MONTHLY": {"title": "Monthly Memory Verses", "color": "#334155"},
}

MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def clean(s):
    if s is None:
        return ""
    s = str(s).replace("\u200b", "").replace("\ufeff", "")
    return s.strip()


def norm_search(s):
    s = clean(s)
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace(";", ",")
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("Chron.", "Chronicles")
    return s


def bg_link(*refs):
    search = "; ".join(norm_search(r) for r in refs if clean(r))
    return BG_BASE + quote(search) + BG_VERSION


def esc(s):
    return html.escape(clean(s), quote=True)


def sec_key(s):
    return clean(s).replace("\u2019", "'").upper()


def section_of(s):
    return SECTIONS[sec_key(s)]


def parse_plan():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb["Readings"]
    weeks = []
    months = []
    current_section = None
    mode = "weeks"
    for r in range(2, ws.max_row + 1):
        wk = ws.cell(row=r, column=1).value
        date = ws.cell(row=r, column=2).value
        main = ws.cell(row=r, column=3).value
        second = ws.cell(row=r, column=4).value
        notes = ws.cell(row=r, column=5).value
        memory = ws.cell(row=r, column=6).value
        theme = ws.cell(row=r, column=7).value
        section = ws.cell(row=r, column=8).value
        if clean(main) == "Additional Monthly Memory Verses":
            mode = "months"
            continue
        if mode == "months":
            if clean(date):
                verse = next((clean(v) for v in (second, notes, memory) if clean(v)), "")
                months.append({
                    "month": clean(date),
                    "ref": clean(main),
                    "verse": verse,
                })
            continue
        if wk is not None:
            if clean(section):
                current_section = clean(section)
            weeks.append({
                "num": int(wk),
                "date": date,
                "section": current_section,
                "theme": clean(theme),
                "memory": clean(memory),
                "days": [],
            })
        if weeks and clean(main):
            weeks[-1]["days"].append({
                "main": clean(main),
                "second": clean(second),
                "notes": clean(notes),
            })
    return weeks, months


def split_memory(memory):
    if not memory:
        return "", ""
    parts = memory.split("\n", 1)
    ref = clean(parts[0])
    text = clean(parts[1]) if len(parts) > 1 else ""
    return ref, text


PAGE_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="{theme_color}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="stylesheet" href="{root}styles.css">
<link rel="icon" href="{root}icons/btr-favicon.svg">
<title>{title}</title>
</head>
<body>
"""

PAGE_FOOT = """
<script src="{root}app.js"></script>
</body>
</html>
"""


def week_page(w):
    sec = section_of(w["section"])
    color = sec["color"]
    month = MONTH_ABBR[w["date"].month - 1]
    label = f"Week {w['num']} {month}"
    days_html = []
    for i, d in enumerate(w["days"]):
        key = f"wk{w['num']}-d{i}"
        readings = " \u00b7 ".join(x for x in [d["main"], d["second"]] if x)
        days_html.append(f"""
<li class="day">
  <label class="day-row">
    <input type="checkbox" class="day-check" data-key="{key}">
    <span class="day-name">Day {i + 1} - {esc(d['notes'])}</span>
  </label>
  <div class="day-body">
    <a class="reading-link" href="{bg_link(d['main'], d['second'])}" target="_blank" rel="noopener">{esc(readings)}</a>
  </div>
</li>""")
    mv_ref, mv_text = split_memory(w["memory"])
    memory_html = ""
    if mv_ref or mv_text:
        memory_html = f"""
<hr class="divider">
<section class="memory">
  <h2>Memory Verse</h2>
  <p class="mv-ref">{esc(mv_ref)}</p>
  <p class="mv-text">{esc(mv_text)}</p>
</section>"""
    week_of = f"{w['date'].day} {w['date'].strftime('%b %Y')}"
    return PAGE_HEAD.format(theme_color=color, root="../", title=f"{label} \u00b7 Bible Plan 2027") + f"""
<header class="section-header" style="background:{color}">
  <h1>{esc(sec['title'])}</h1>
</header>
<main class="week">
  <p class="theme">{esc(w['theme'])}</p>
  <p class="week-of">{label} \u00b7 week of {week_of}</p>
  <ol class="days">{''.join(days_html)}
  </ol>{memory_html}
  <p><a class="back" href="../home.html">\u2190 All weeks</a></p>
</main>
""" + PAGE_FOOT.format(root="../")


def home_page(weeks, months):
    buttons = []
    for w in weeks:
        sec = section_of(w["section"])
        month = MONTH_ABBR[w["date"].month - 1]
        buttons.append(
            f'<a class="week-btn" style="background:{sec["color"]}" href="weeks/week-{w["num"]:02d}.html" data-week="{w["num"]}">'
            f'<span class="wb-label">Week {w["num"]}<br>{month}</span>'
            f'<span class="wb-progress" data-progress-for="{w["num"]}"></span></a>')
    return PAGE_HEAD.format(theme_color="#0c2414", root="", title="Bible Plan 2027 \u00b7 Home") + f"""
<header class="section-header" style="background:#0c2414">
  <h1>Bible Overview Reading Plan 2027</h1>
</header>
<main class="home">
  <p class="theme">Five days of reading a week — tick the box to track your progress. Use Saturday and Sunday to catch up.</p>
  <div class="grid">{''.join(buttons)}
  </div>

  <footer class="credit">by <a href="https://praiseefc.org" target="_blank" rel="noopener">Praise Church</a></footer>
</main>
""" + PAGE_FOOT.format(root="")


def splash_page():
    return PAGE_HEAD.format(theme_color="#0c2414", root="", title="The Bible Tour Plan 2027") + """
<div class="splash">
  <div class="splash-inner splash-brand">
    <img class="splash-logo" src="assets/logo.svg" alt="The Bible Tour logo">
    <h1>The Bible Tour Plan 2027</h1>
    <p class="splash-sub">Read through the Bible in overview \u2014 five readings a week, with a memory verse to carry.</p>
    <a class="enter" href="home.html">Start Reading</a>
    <p class="credit">by <a href="https://praiseefc.org" target="_blank" rel="noopener">Praise Church</a></p>
  </div>
</div>
""" + PAGE_FOOT.format(root="")


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main():
    weeks, months = parse_plan()
    assert len(weeks) == 35, f"expected 35 weeks, got {len(weeks)}"
    months = []
    for w in weeks:
        assert len(w["days"]) == 5, f"week {w['num']} has {len(w['days'])} days"

    write(ROOT / "index.html", splash_page())
    write(ROOT / "home.html", home_page(weeks, months))
    for w in weeks:
        write(WEEKS_DIR / f"week-{w['num']:02d}.html", week_page(w))

    pages = ["./", "./index.html", "./home.html", "./styles.css", "./app.js",
             "./manifest.webmanifest", "./assets/splash-bg.svg", "./icons/icon.svg"]
    pages += [f"./weeks/week-{w['num']:02d}.html" for w in weeks]
    assets_js = ",\n    ".join(f"'{p}'" for p in pages)
    write(ROOT / "sw.js", f"""const CACHE = 'brp2027-v9';
const ASSETS = [
    {assets_js}
];

self.addEventListener('install', (event) => {{
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
}});

self.addEventListener('fetch', (event) => {{
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request).then((response) => {{
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(event.request, copy));
      return response;
    }}).catch(() => caches.match('./index.html')))
  );
}});
""")

    write(ROOT / "manifest.webmanifest", json.dumps({
        "name": "Bible Overview Reading Plan 2027",
        "short_name": "Bible Plan 2027",
        "description": "A year of Bible reading: five readings a week and a memory verse, with ESV-UK links.",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#0c2414",
        "theme_color": "#0c2414",
        "icons": [
            {"src": "icons/btr-favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
            {"src": "icons/btr-favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"},
        ],
    }, indent=2))

    print(f"Generated {len(weeks)} week pages, home, splash, sw.js, manifest.")


if __name__ == "__main__":
    main()