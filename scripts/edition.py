"""Profile plates. Run python scripts/edition.py MonaSans-variable.woff2 after
installing fonttools, brotli and Pillow. Uses the same glyphs and audited
numbers as build_art.py. Screens are full-size originals or WebP exports.
"""
import base64
from io import BytesIO
from functools import lru_cache
from pathlib import Path

from PIL import Image
from build_art import Art, DATA, OUT, face, half_up, mix, n

SCREENS = Path(__file__).resolve().parents[1] / "assets" / "screens"
INK, GOLD, PAPER = "#101d30", "#ffc64a", "#fffaf0"


@lru_cache(None)
def photo(name, width):
    with Image.open(SCREENS / (name + ".webp")) as im:
        im.thumbnail((width, width), Image.Resampling.LANCZOS)
        buf = BytesIO()
        im.save(buf, "WEBP", quality=87, method=5)
        return base64.b64encode(buf.getvalue()).decode(), im.height / im.width


def screen(a, name, x, y, w, radius=5, quality=1.65):
    pixels, ratio = photo(name, round(w * quality))
    h = round(w * ratio, 2)
    key = "crop-" + name
    a.add(f'<clipPath id="{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"/></clipPath>'
          f'<image x="{x}" y="{y}" width="{w}" height="{h}" clip-path="url(#{key})" href="data:image/webp;base64,{pixels}"/>')
    return h


def plate(w, h, title, bg, css=""):
    a = Art(w, h, title, css, panel=False)
    a.add(f'<clipPath id="page"><rect width="{w}" height="{h}" rx="12"/></clipPath>'
          f'<g clip-path="url(#page)"><rect width="{w}" height="{h}" fill="{bg}"/>')
    return a


def finish(a, name):
    a.add('</g>')
    a.save("edition/" + name)


def title(a, x, y, words, width, size, fill, style="title"):
    size = min(size, width / face(style).width(words, 1))
    a.text(x, y, words, style, size, fill)


def compass(a, x, y, size, color):
    a.add(f'<g transform="translate({x} {y}) scale({size / 20})" fill="{color}">')
    for i in range(8):
        length = 20 if i % 2 == 0 else 12
        a.add(f'<path transform="rotate({45*i})" d="M0 -{length}L3 0H-3Z"/>')
    a.add('</g>')


MOTION = """@media (prefers-reduced-motion:no-preference){
.trace{stroke-dasharray:1;animation:draw 2.4s cubic-bezier(.25,.5,.25,1) both}
.peak{transform-box:fill-box;transform-origin:center;animation:pin .7s 1.35s both}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes pin{0%{transform:scale(.3);opacity:0}65%{transform:scale(1.3)}100%{transform:scale(1);opacity:1}}}"""


def pipeline(a, x, y, step):
    """An isometric flow diagram. The stages describe work, with no plotted data."""
    a.add(f'<g transform="translate({x} {y})">'
          f'<path d="M0 0H{4*step}" stroke="#536e91" stroke-width="4"/>'
          f'<path class="trace" pathLength="1" d="M0 0H{4*step}" stroke="{GOLD}" stroke-width="2"/>')
    icons = [
        'M-9 -7H9M-9 -1H5M-9 5H8',
        'M-5 -7L-12 0L-5 7M5 -7L12 0L5 7M2 -10L-2 10',
        'M-10 0L-3 7L11 -7',
        'M-10 -6C-10 -12 10 -12 10 -6S-10 0 -10 -6V6C-10 12 10 12 10 6V-6M-10 0C-10 6 10 6 10 0',
        'M-10 -9H10V9H-10ZM-10 -3H10M-3 -3V9',
    ]
    for i, label in enumerate(("Extract", "Transform", "Validate", "Load", "Report")):
        top, side, stroke = (GOLD, "#b46c16", INK) if i == 2 else ("#254574", "#142a4d", "#d1eaff")
        a.add(f'<g transform="translate({i*step} 0)">'
              f'<path d="M-23 -13L0 -24L23 -13V12L0 23L-23 12Z" fill="{side}" stroke="{stroke}"/>'
              f'<path d="M-23 -13L0 -24L23 -13V6L0 17L-23 6Z" fill="{top}"/>'
              f'<path d="{icons[i]}" transform="translate(0 -3)" fill="none" stroke="{stroke}" '
              'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
        a.text(i*step, 46, label, "strong", 15, PAPER, "middle")
    a.add("</g>")


def cover(small, legacy=False):
    w, h = (400, 395) if small else (846, 344)
    a = plate(w, h, "Omar Rezk. Data Engineering, Data Analytics and Business Intelligence. Extract, transform, validate, load and report.", "#101d34", MOTION)
    # The same square suit portrait as the portfolio. Fade only the backdrop.
    px, py, side = (146, -8, 304) if small else (406, -23, 452)
    screen(a, "portrait", px, py, side, 0, 2)
    a.add(f'<linearGradient id="shade"><stop stop-color="#101d34"/>'
          f'<stop offset=".32" stop-color="#101d34" stop-opacity="0"/></linearGradient>'
          f'<rect x="{px}" width="{side}" height="{h}" fill="url(#shade)"/>')
    if small:
        a.add('<linearGradient id="base" x2="0" y2="1"><stop stop-color="#101d34" stop-opacity="0"/>'
              '<stop offset="1" stop-color="#101d34"/></linearGradient>'
              '<rect y="210" width="400" height="46" fill="url(#base)"/><rect y="256" width="400" height="139" fill="#101d34"/>')
        a.add('<linearGradient id="edge"><stop stop-color="#101d34"/>'
              '<stop offset="1" stop-color="#101d34" stop-opacity="0"/></linearGradient>'
              '<rect x="146" y="155" width="100" height="98" fill="url(#edge)"/>')
    x = 22 if small else 38
    compass(a, x + 10, 37 if small else 45, 13, GOLD)
    a.text(x+33, 42 if small else 50, "Cairo, Egypt", "strong", 16, PAPER)
    if small:
        a.text(x-2, 99, "Omar", "name", 53, PAPER)
        a.text(x-2, 148, "Rezk", "name", 53, PAPER)
        a.text(x, 189, "Data Engineering", "strong", 21, GOLD)
        a.text(x, 218, "Data Analytics", "strong", 18, PAPER)
        a.text(x, 243, "Business Intelligence", "strong", 18, PAPER)
        pipeline(a, 41, 319, 79)
    else:
        a.text(x-3, 125, "Omar Rezk", "name", 70, PAPER)
        a.text(x, 173, "Data Engineering", "title", 32, GOLD)
        a.text(x, 207, "Data Analytics  /  Business Intelligence", "strong", 22, PAPER)
        pipeline(a, x+32, 273, 94)
    if legacy:
        name = "hero-narrow" if small else "hero"
        a.add("</g>")
        a.save(name)
        a.css = ""
        a.save(name + "-still")
    else:
        still_pair(a, "cover", small)


def tools():
    # A project link for each skill. Keep the original six marks intact.
    tools = [
        ("power-bi", "Power BI", "DAX + Power Query", "#ffd262"),
        ("sql-server", "SQL Server", "T-SQL + KPI views", "#ff9692"),
        ("python", "Python", "pandas + Jupyter", "#91cdff"),
        ("excel", "Excel", "PivotTables", "#77e5b4"),
        ("typescript", "TypeScript", "D3 + web apps", "#91cdff"),
        ("github", "GitHub", "Git + Actions", "#dfbfff"),
    ]
    for i, (key, label, detail, color) in enumerate(tools):
        a = plate(135, 78, label + " / " + detail, "#152236")
        svg = (OUT / "icons" / (key + ".svg")).read_text(encoding="utf-8")
        a.add('<g transform="translate(5 6)"><g class="mark">' + svg + '</g></g>')
        title(a, 50, 31, label, 78, 15.5, PAPER, "strong")
        title(a, 12, 62, detail, 111, 14.5, color, "data")
        a.css = """@media (prefers-reduced-motion:no-preference){
.mark{animation:lift .65s ease-out DELAYs backwards}
@keyframes lift{from{transform:translateY(5px);opacity:.35}60%{transform:translateY(-2px)}to{transform:translateY(0);opacity:1}}}""".replace("DELAY", str(.15 + i*.12))
        finish(a, key)
        a.css = ""
        a.save("edition/" + key + "-still")
        a.w, a.h = 116, 67
        a.body = ['<g transform="scale(.858)">'] + a.body + ['</g>']
        a.save("edition/" + key + "-compact")


def still_pair(a, key, small):
    slug = key + ("-mobile" if small else "")
    finish(a, slug)
    a.css = ""
    a.save("edition/" + slug + "-still")


def journey(small):
    stages = [
        ("2019 – 2023", "Computers + AI", "Benha University", "#8bd8ff"),
        ("2023 – 2025", "Teaching Python", "Almentor", "#ffcd70"),
        ("2023 – 2026", "AI evaluation", "Alignerr + Outlier", "#ffb5af"),
        ("2026 – present", "Analytics + teaching", "Al Farouk + eYouth", "#8ce7bf"),
    ]
    w, h = (400, 302) if small else (846, 172)
    a = plate(w, h, "From Benha University to teaching and campaign analysis", "#122136", MOTION)
    path = "M41 39V258" if small else "M30 67H633"
    a.add(f'<path d="{path}" stroke="#70839b" stroke-width="2"/>'
          f'<path class="trace" d="{path}" pathLength="1" stroke="{GOLD}" stroke-width="2.5"/>')
    for i,(year, role, org, color) in enumerate(stages):
        x, y = (41,39+i*73) if small else (30+i*201,67)
        a.add(f'<circle cx="{x}" cy="{y}" r="15" fill="#122136"/>')
        compass(a, x, y, 13, color)
        if small:
            a.text(x+31, y+5, year, "data", 16, color)
            a.text(199, y-4, role, "strong", 18, PAPER)
            a.text(199, y+18, org, "body", 16, "#c8d7ea")
        else:
            a.text(x-6, 36, year, "strong", 16, color)
            title(a, x-6, 111, role, 183, 19, PAPER, "strong")
            a.text(x-6, 139, org, "body", 16, "#c8d7ea")
    still_pair(a, "path", small)


def teaching(small):
    w,h = (400,395) if small else (846,208)
    a = plate(w,h,"Teaching and mentoring at eYouth, Digital Egypt Cubs Initiative 2026", "#fdf1d9", MOTION)
    color = "#243bae"
    compass(a, 35, 36, 13, color)
    a.text(60, 42, "eYouth   /   DECI 2026", "strong", 19, color)
    a.add(f'<path d="M25 67H{w-25 if small else 532}" class="trace" pathLength="1" stroke="{color}" stroke-width="2"/>')
    for i,(value, label) in enumerate([("168","Students"), ("26","Sessions"), ("4.73/5","Student rating")]):
        x = [25,144,246][i] if small else 25+i*168
        a.text(x,122 if small else 139,value,"title",33 if small else 46,INK)
        a.text(x,150 if small else 174,label,"body",17 if small else 18,color)
    screen(a,"teaching",52 if small else 575,170 if small else 16,296 if small else 248,3,2)
    still_pair(a, "classroom", small)



# Each spread pairs an original screen with a second reading of the source.
# label, headline, lines, screenshot, paper, text, spot ink, screenshot on left
SPREADS = {
    "wwi": ("Supply chain   /   Power BI", "Wide World Importers",
            ["Four mask sizes made up", "85.65% of gross line losses."],
            "margin", "#ffe8d6", "#391e17", "#ab3715", False),
    "meridian": ("Web application   /   English + Arabic", "Meridian Intelligence",
                 ["What happens to profit", "if a higher price costs sales?"],
                 "observatory", "#09172a", "#f1f7ff", "#7bdeec", True),
    "finance": ("Financial data   /   Python + SQLite", "FinSight",
                ["9,333 transactions predate", "customer registration."],
                "finance", "#e3f1ff", "#11294c", "#1648b5", False),
    "loans": ("Credit risk   /   T-SQL", "Bank Loan Portfolio",
              ["Charge-offs climbed from", "5.7% in A to 31.3% in G."],
              "loans", "#30203e", "#fff4f9", "#ffb3ad", True),
    "sales": ("Retail   /   Excel + Power BI", "Sales Intelligence Hub",
              ["The smallest region earned", "the highest margin."],
              "sales", "#d9f4eb", "#0d332f", "#006557", False),
    "editor": ("Developer tools   /   Desktop", "Claude Code",
               ["Appearance Manager"],
               "editor", "#191c22", "#fafafa", "#c6f678", True),
}


def evidence(a, key, x, y, ink, spot):
    def label(dx, dy, value, size=16, color=ink, style="strong", anchor="start"):
        a.text(x+dx, y+dy, value, style, size, color, anchor)

    if key == "wwi":
        loss = DATA["wwiLosses"]
        masks = sum(m["value"] for m in loss["masks"])
        # Segment by item, in the source's descending order.
        left = 0
        for item in loss["masks"] + [loss["others"]]:
            width = 312*item["value"]/loss["total"]
            a.bar(x+left, y, width-2, 22, spot if "label" in item else "#93796e")
            left += width
        label(0, 49, f"${masks:,.0f} of ${loss['total']:,.0f}", 18, spot)
        label(0, 72, "January 2013 to May 2016", 16, ink, "data")
    if key == "meridian":
        for row, name in enumerate(("Explore 41 months of sales", "Model a price change", "Compare forecasting methods")):
            dy = row*29
            a.add(f'<path d="M{x} {y+dy+5}h16m-6 -6l6 6 -6 6" fill="none" stroke="{spot}" stroke-width="2"/>')
            label(29, dy+11, name, 17, spot, "body")
    if key == "finance":
        ledger = DATA["finsightLedger"]
        for i in range(100):
            cx, cy = x + 6 + (i % 25)*12.4, y + (i//25)*12
            flagged = i < round(100*ledger["early"]/ledger["clean"])
            dot = f'fill="{spot}"' if flagged else 'fill="none" stroke="#6384a9" stroke-width="1.6"'
            a.add(f'<circle cx="{n(cx)}" cy="{cy}" r="{4.6 if flagged else 3.8}" {dot}/>')
        label(0, 70, f'{ledger["early"]/ledger["clean"]:.1%} of {ledger["clean"]:,} rows flagged', 18, spot)
    if key == "loans":
        for i, row in enumerate(DATA["bankGrades"]):
            col = i*45
            h = row["rate"]*1.9
            a.bar(x+col, y+52-h, 34, h, spot if i in (0, 6) else "#b398cd", True)
            label(col+17, 74, row["grade"], 16, ink, "strong", "middle")
    if key == "sales":
        regions = DATA["salesRegions"]
        label(0, 6, "Region", 15, ink, "data")
        label(205, 6, "Sales", 15, ink, "data", "end")
        label(309, 6, "Margin", 15, ink, "data", "end")
        a.rule(x, y+15, x+309, "#81bbae")
        for i, row in enumerate((regions[0],regions[-1])):
            dy = 41+29*i
            label(0, dy, row["region"], 19)
            label(205, dy, f'${row["sales"]:,}', 19, spot if not i else ink, "strong", "end")
            label(309, dy, f'{row["margin"]}%', 19, spot if i else ink, "strong", "end")
    if key == "editor":
        label(0, -10, "I built a local status line editor.", 18, ink, "body")
        label(0, 20, "Drag components into rows", 18, ink, "body")
        label(0, 47, "and preview each change.", 18, ink, "body")
        label(0, 88, "7 presets   /   Reversible setup", 17, spot)


def spread(key, small):
    tag, name, lines, image, bg, ink, spot, reverse = SPREADS[key]
    w, h = (400, 524 if key=="editor" else 509 if key=="meridian" else 480) if small else (846, 300)
    a = plate(w, h, ". ".join([name, tag, " ".join(lines)]), bg)
    x = 25 if small else 486 if reverse else 30
    # Fine camera registration marks frame the original capture.
    sw = 360 if small else 422
    sx = 20 if small else 24 if reverse else w-sw-24
    sh = round(photo(image, round(sw*1.65))[1]*sw,2)
    sy = round(h-sh-20 if small else (h-sh)/2, 2)
    for xx, dx in [(sx-6, 1), (sx+sw+6, -1)]:
        for yy, dy in [(sy-6, 1), (sy+sh+6, -1)]:
            a.add(f'<path d="M{xx} {yy+dy*13}V{yy}h{dx*13}" fill="none" stroke="{spot}" stroke-width="1.5"/>')
    screen(a, image, sx, sy, sw)
    a.add(f'<g transform="translate({x} {22 if small else 30})">')
    compass(a, 9, 7, 10, spot)
    a.text(28, 13, tag, "data", 16.5, spot)
    title(a, 0, 60, name, 347 if small else 336, 38, ink)
    for i, line in enumerate(lines):
        title(a, 0, (91 if small else 97)+i*26, line, 345 if small else 334,
              24 if key=="editor" else 20.5, ink, "strong" if key=="editor" else "body")
    evidence(a, key, 0, 148 if small else 163, ink, spot)
    a.add('</g>')
    finish(a, key + ("-mobile" if small else ""))


def rhythms(pizza):
    key, name, tag, lines, bg, ink, spot = (
        ("pizza", "Pizza Sales", "Restaurants   /   2015", ["Friday led in total orders. Thursday", "at 1 pm was the busiest hour."], "#ffdf9c", "#37210e", "#9a300a")
        if pizza else
        ("uber", "Uber Trips", "Transport   /   June 2024", ["Sunday led on total trips. Averaging", "by day put Wednesday first."], "#123938", "#f3fffa", "#88f1be"))
    a = plate(415, 528, name + ". " + " ".join(lines), bg)
    compass(a, 32, 31, 10, spot)
    a.text(51, 37, tag, "data", 17, spot)
    a.text(22, 81, name, "title", 34, ink)
    for i, line in enumerate(lines):
        title(a, 22, 115+i*25, line, 371, 19.5, ink, "body")
    if pizza:
        heat = DATA["pizzaHours"]
        peak = max(max(d["orders"]) for d in heat["days"])
        for i, day in enumerate(heat["days"]):
            a.text(22, 173+15*i, day["day"][:3], "data", 13, ink)
            for j, count in enumerate(day["orders"]):
                x, y = 58+j*28, 162+i*15
                fill = mix("#fff0c7", "#d06221", count/peak)
                a.add(f'<rect x="{x}" y="{y}" width="26" height="13" rx="2" fill="{fill if count<peak else ink}"/>')
                if count==peak:
                    a.text(x+13,y+11,str(count),"value",12,"#ffffff","middle")
        for j in (0,2,6,10):
            a.text(58+j*28,286,["11 am","1 pm","5 pm","9 pm"][(0,2,6,10).index(j)],"data",14,ink)
    else:
        a.text(22, 175, "Average trips per day", "data", 16, spot)
        for i, row in enumerate(DATA["uberWeekdays"]):
            x = 24 + i*53
            h = row["perDay"]/60
            a.bar(x, 265-h, 40, h, spot if i==2 else "#61aaa2", True)
            a.text(x+20, 258-h, f'{half_up(row["perDay"]):,.0f}', "value", 14, ink, "middle")
            a.text(x+20, 286, row["day"][:3], "data", 15, ink, "middle")
    screen(a, key, 24, 302, 367)
    finish(a, key)


if __name__ == "__main__":
    for small in (False, True):
        cover(small)
        for key in SPREADS:
            spread(key, small)
    for pizza in (False, True):
        rhythms(pizza)
    tools()
    for small in (False, True):
        journey(small)
        teaching(small)
