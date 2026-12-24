"""Draws the charts for this profile and the project READMEs as self-contained SVG files.

Every charted value comes from scripts/chart-data.json, which verify-claims.py in the portfolio
repository computes from the public source files. Text is drawn as Mona Sans outlines (SIL Open
Font License), so it looks the same on every device.

    pip install fonttools brotli
    python scripts/build_art.py MonaSans-variable.woff2 [output folder]
"""
import base64, json, random, sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
DATA = json.loads((HERE / "chart-data.json").read_text(encoding="utf-8"))
FONT = sys.argv[1]
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "assets"

# The portfolio's studio colours. Accent marks the finding or the main action, and nothing else.
STUDIO, RAISED, LINE = "#131824", "#1e2738", "#313c51"
TEXT, MUTED, STEEL = "#eef2f8", "#aeb9ca", "#7d8ba0"
ACCENT, INK = "#f5b82e", "#10151f"
# width axis, weight axis, letter spacing in em
STYLES = {"name": (118, 800, -.045), "title": (112, 720, -.03), "finding": (104, 650, -.02), "body": (100, 480, 0), "strong": (100, 650, -.005), "data": (88, 520, 0), "value": (88, 680, 0)}


class Face:
    """One style of the variable font: measures text, applies kerning and collects the glyphs in use."""

    def __init__(self, key):
        width, weight, self.tracking = STYLES[key]
        self.key, font = key, instantiateVariableFont(TTFont(FONT), {"wdth": width, "wght": weight})
        self.cmap, self.glyphs, self.advance = font.getBestCmap(), font.getGlyphSet(), font["hmtx"].metrics
        self.upm, self.used, table = font["head"].unitsPerEm, {}, font["GPOS"].table
        lookups = {i for f in table.FeatureList.FeatureRecord if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex}
        self.pairs = [getattr(s, "ExtSubTable", s) for i in sorted(lookups) for s in table.LookupList.Lookup[i].SubTable]

    def kern(self, left, right):
        for s in self.pairs:
            if left not in s.Coverage.glyphs:
                continue
            if s.Format == 1:
                value = next((r.Value1 for r in s.PairSet[s.Coverage.glyphs.index(left)].PairValueRecord if r.SecondGlyph == right), None)
                if value is None:
                    continue
            else:
                value = s.Class1Record[s.ClassDef1.classDefs.get(left, 0)].Class2Record[s.ClassDef2.classDefs.get(right, 0)].Value1
            return getattr(value, "XAdvance", 0) or 0
        return 0

    def layout(self, text):
        x, places, previous = 0, [], None
        for char in text.replace("\u00a0", " "):
            name = self.cmap[ord(char)]
            x += self.kern(previous, name) if previous else 0
            places.append((char, name, x))
            x += self.advance[name][0] + self.tracking * self.upm
            previous = name
        return places, x - self.tracking * self.upm

    def width(self, text, size):
        return self.layout(text)[1] * size / self.upm


FACES = {}


def face(key):
    if key not in FACES:
        FACES[key] = Face(key)
    return FACES[key]


def half_up(value, digits=0):
    """Rounds 30.25 to 30.3, as the portfolio does; Python alone would give 30.2."""
    return int(value * 10 ** digits + .5) / 10 ** digits


def n(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


class Art:
    """A drawing with a shared glyph list, so each letter shape is stored once."""

    def __init__(self, width, height, title, css="", panel=True):
        self.w, self.h, self.title, self.css, self.body, self.used = width, height, title, css, [], {}
        if panel:
            self.body.append(f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="{STUDIO}" stroke="{LINE}"/>')

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, text, style="body", size=16, fill=TEXT, anchor="start", cls=""):
        f = face(style)
        places, total = f.layout(text)
        scale = size / f.upm
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * total * scale
        uses = []
        for char, name, at in places:
            if char != " ":
                key = f"{style[0]}{style[-1]}{name}".replace(".", "_")
                self.used[key] = (f, name)
                uses.append(f'<use href="#{key}" x="{round(at)}"/>' if round(at) else f'<use href="#{key}"/>')
        self.add(f'<g transform="translate({n(x)} {n(y)}) scale({scale:.5f} {-scale:.5f})" fill="{fill}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{"".join(uses)}</g>')
        return total * scale

    def lines(self, x, y, text, width, style="body", size=16, leading=1.3, fill=TEXT):
        """Wraps text into lines of similar length and returns the baseline of the last line."""

        def wrap(limit):
            rows = [""]
            for word in text.split(" "):
                trial = f"{rows[-1]} {word}".strip()
                if rows[-1] and face(style).width(trial, size) > limit:
                    rows.append(word)
                else:
                    rows[-1] = trial
            return rows

        fewest = len(wrap(width))
        while width > 40 and len(wrap(width - 4)) == fewest:
            width -= 4
        rows = wrap(width)
        for i, row in enumerate(rows):
            self.text(x, y + i * size * leading, row, style, size, fill)
        return y + (len(rows) - 1) * size * leading

    def bar(self, x, y, width, height, fill, up=False, cls=""):
        """Square at the baseline, rounded at the data end."""
        r = min(4, width / 2, height)
        d = (f"M{n(x)} {n(y + height)}V{n(y + r)}q0 {-r} {r} {-r}h{n(width - 2 * r)}q{r} 0 {r} {r}V{n(y + height)}z" if up
             else f"M{n(x)} {n(y)}h{n(width - r)}q{r} 0 {r} {r}v{n(height - 2 * r)}q0 {r} {-r} {r}h{n(r - width)}z")
        self.add(f'<path d="{d}" fill="{fill}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}/>')

    def rule(self, x1, y, x2, stroke=LINE, dash="", weight=1):
        self.add(f'<path d="M{n(x1)} {n(y)}H{n(x2)}" stroke="{stroke}" stroke-width="{weight}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def save(self, name):
        glyphs = []
        for key, (f, glyph) in sorted(self.used.items()):
            pen = SVGPathPen(f.glyphs, ntos=lambda v: str(round(v)))
            f.glyphs[glyph].draw(pen)
            glyphs.append(f'<path id="{key}" d="{pen.getCommands()}"/>')
        style = f"<style>{self.css}</style>" if self.css else ""
        path = OUT / f"{name}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img"><title>{escape(self.title)}</title>{style}<defs>{"".join(glyphs)}</defs>{"".join(self.body)}</svg>\n', encoding="utf-8", newline="\n")
        print(f"{path.name:34} {self.w}x{self.h}  {path.stat().st_size / 1024:5.1f} KB")


# Plays once. A README image cannot see the reader's reduced-motion setting, so there is a still copy too.
MOTION = """.p{animation:settle 1.2s cubic-bezier(.2,.8,.2,1) backwards}
.s{animation:grow .5s ease-out 1.5s backwards;transform-box:fill-box;transform-origin:50% 100%}
.k{animation:show .6s ease-out 2s backwards}
@keyframes settle{from{transform:translate(var(--x),var(--y))}}
@keyframes grow{from{transform:scaleY(0)}}
@keyframes show{from{opacity:0}}"""


def hero(name, w, h, pad, rows, y0, height, small):
    """41 months of revenue start scattered and settle into order: data made clear."""
    art = Art(w, h, "Omar Rezk. Data Analyst, BI Analyst and Power BI Developer. Data made clear. Decisions made better.", MOTION)
    months = DATA["wwiMonthly"]
    peak = max(range(len(months)), key=lambda i: months[i]["net"])
    step, scale, dice = (w - 2 * pad) / (len(months) - 1), height / months[peak]["net"], random.Random(41)
    r = min(4, step * .26)
    for i, month in enumerate(months):
        x, y = pad + i * step, y0 - month["net"] * scale
        dx, dy = dice.uniform(pad - x, w - pad - x) * .45, dice.uniform(-y * .72, y0 - y)
        art.add(f'<path class="s" d="M{n(x)} {y0}V{n(y + r)}" stroke="{LINE}" stroke-width="1.6"/>')
        art.add(f'<circle class="p" cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{STEEL}" style="--x:{dx:.0f}px;--y:{dy:.0f}px;animation-delay:{i * 12}ms"/>')
        if i == peak:
            art.add(f'<g class="k"><path d="M{n(x)} {y0}V{n(y)}" stroke="{ACCENT}" stroke-width="2.4"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 1.7)}" fill="{ACCENT}" stroke="{STUDIO}" stroke-width="2"/></g>')
            art.text(min(x, w - pad - 80), y - r * 1.7 - 9, f"July 2015: ${month['net'] / 1e6:.2f}M", "value", small + 1, TEXT, "middle", "k")
        if month["month"].endswith("-01"):
            art.text(x, y0 + small * 1.55, month["month"][:4], "data", small, MUTED)
    art.rule(pad, y0 + .5, w - pad)
    for y, style, size, fill, text in rows:
        art.text(pad - (size * .04 if style == "name" else 0), y, text, style, size, fill)
    art.lines(pad, y0 + small * 3.1, "Monthly net revenue at Wide World Importers, January 2013 to May 2016", w - 2 * pad, "data", small, 1.35, MUTED)
    art.save(name)
    art.css = ""
    art.save(f"{name}-still")


def losses(art, x, y, w, h, wide):
    loss = DATA["wwiLosses"]
    rows = [(m["label"], m["value"], ACCENT) for m in loss["masks"]] + [(f"The other {loss['others']['count']} items together", loss["others"]["value"], STEEL)]
    for i, (label, value, fill) in enumerate(rows):
        base = y + 13 + i * (h - 34) / (len(rows) - 1)
        art.text(x, base, label, "body", 16)
        art.text(x + w, base, f"${value:,.0f}", "value", 16, anchor="end")
        art.bar(x, base + 9, w * value / rows[0][1], 12, fill)


def ledger(art, x, y, w, h, wide):
    d = DATA["finsightLedger"]
    rows = [("Raw rows", f"{d['raw']:,}"), ("Duplicates removed", f"–{d['raw'] - d['clean']}"), ("Transactions kept", f"{d['clean']:,}")]
    for i, (label, value) in enumerate(rows):
        base = y + 14 + i * (34 if wide else 27)
        if i:
            art.rule(x, base - (22 if wide else 18.5), x + w, STEEL if i == 2 else LINE)
        art.text(x, base, label, "strong" if i == 2 else "body", 15.5)
        art.text(x + w, base, value, "value", 16, anchor="end")
    top, share = y + h - 50, d["early"] / d["clean"]
    art.add(f'<path d="M{x + 4} {n(top)}h{n(w * share - 5)}v28h{n(5 - w * share)}q-4 0 -4 -4v-20q0 -4 4 -4z" fill="{ACCENT}"/>')
    art.add(f'<path d="M{n(x + w * share + 1)} {n(top)}h{n(w * (1 - share) - 5)}q4 0 4 4v20q0 4 -4 4h{n(5 - w * (1 - share))}z" fill="{STEEL}"/>')
    art.text(x, top + 47, f"{d['early']:,} flagged ({share:.1%})", "value", 16)
    art.text(x + w, top + 47, f"{d['clean'] - d['early']:,} valid dates", "data", 15, MUTED, "end")


def columns(art, x, y, w, h, items, hot):
    top, slot, base = max(v for _, v, _ in items), w / len(items), y + h - 24
    for i, (label, value, shown) in enumerate(items):
        middle, height = x + slot * (i + .5), (h - 46) * value / top
        art.bar(middle - 13, base - height, 26, height, ACCENT if i == hot else STEEL, up=True)
        art.text(middle, base - height - 8, shown, "value" if i == hot else "data", 15, TEXT if i == hot else MUTED, "middle")
        art.text(middle, base + 20, label, "data", 15, TEXT if i == hot else MUTED, "middle")
    art.rule(x, base + .5, x + w, STEEL)


def weekdays(art, x, y, w, h, wide):
    days = DATA["uberWeekdays"]
    columns(art, x, y, w, h, [(d["day"][:3], d["perDay"], f"{half_up(d['perDay']):,.0f}") for d in days], max(range(7), key=lambda i: days[i]["perDay"]))


def grades(art, x, y, w, h, wide):
    columns(art, x, y, w, h, [(g["grade"], g["rate"], f"{half_up(g['rate'], 1):.1f}%") for g in DATA["bankGrades"]], 6)


def regions(art, x, y, w, h, wide):
    rows, first, gap = DATA["salesRegions"], 70, 22
    half, top = (w - first - gap) / 2, max(r["sales"] for r in rows)
    art.text(x + first, y + 11, "Sales", "data", 14.5, MUTED)
    art.text(x + first + half + gap, y + 11, "Profit margin", "data", 14.5, MUTED)
    for i, r in enumerate(rows):
        base, hot = y + 33 + i * (h - 22) / len(rows), r["region"] == "South"
        art.text(x, base + 6, r["region"], "strong", 15.5)
        art.text(x + first, base, f"${r['sales'] / 1000:.0f}K", "data", 15, TEXT)
        art.bar(x + first, base + 5, half * r["sales"] / top, 9, STEEL)
        art.text(x + first + half + gap, base, f"{r['margin']}%", "value" if hot else "data", 15, TEXT)
        art.bar(x + first + half + gap, base + 5, half * r["margin"] / 40, 9, ACCENT if hot else STEEL)


def mix(a, b, share):
    pairs = zip(bytes.fromhex(a[1:]), bytes.fromhex(b[1:]))
    return "#" + "".join(f"{round(p + (q - p) * share):02x}" for p, q in pairs)


def heatmap(art, x, y, w, h, wide):
    hours, days = DATA["pizzaHours"]["hours"], DATA["pizzaHours"]["days"]
    peak, first = max(o for d in days for o in d["orders"]), 38
    cw, ch = (w - first) / len(hours), (h - 24) / 7
    for i, day in enumerate(days):
        art.text(x, y + ch * (i + .5) + 5, day["day"][:3], "data", 14.5, MUTED)
        for j, orders in enumerate(day["orders"]):
            left, top = x + first + j * cw, y + i * ch
            art.add(f'<rect x="{n(left)}" y="{n(top)}" width="{n(cw - 2)}" height="{n(ch - 2)}" rx="2" fill="{ACCENT if orders == peak else mix(RAISED, MUTED, (orders / peak) ** 1.6)}"/>')
            if orders == peak:
                art.text(left + cw / 2 - 1, top + ch / 2 + 4, str(peak), "value", 13 if wide else 12, INK, "middle")
    for j in (0, 2, 6, 10):
        art.text(x + first + j * cw, y + h - 5, f"{(hours[j] - 1) % 12 + 1} {'am' if hours[j] < 12 else 'pm'}", "data", 14.5, MUTED)


# file name: project, finding, what is charted, chart, height of the narrow version, alternative text
FINDINGS = {
    "wide-world-importers": ("Wide World Importers", "Four mask sizes cause 85.65% of recorded line losses.", "Gross loss on invoice lines, January 2013 to May 2016", losses, 440),
    "finsight": ("FinSight", "Nearly one in five transactions is dated before its customer registered.", "Transaction rows, from raw file to audited table", ledger, 356),
    "uber": ("Uber Trips", "Sunday only leads because June had five. Per\u00a0day, Wednesday is busiest.", "Average trips per day, June 2024", weekdays, 356),
    "bank-loan": ("Bank Loan", "Charge-offs climb from 5.7% of grade A loans to 31.3% of grade G.", "Share of loans charged off, by grade", grades, 356),
    "sales": ("Sales Hub", "The South, the smallest region, keeps the best margin: 38.5%.", "Sales and profit margin by region, 2014 to 2017", regions, 356),
    "pizza": ("Pizza Sales", "The single busiest hour is Thursday at 1 pm.", "Orders by weekday and hour, 2015. Lighter means more.", heatmap, 366),
}


def findings():
    for name, (project, finding, chart, draw, height) in FINDINGS.items():
        title = f"{project}: {finding} {chart}"
        wide = Art(846, 300 if draw is losses else 270, title)
        wide.text(40, 52, project, "strong", 16, MUTED)
        last = wide.lines(40, 94, finding, 320, "finding", 29, 1.18)
        wide.lines(40, last + 38, chart, 300, "data", 15.5, 1.4, MUTED)
        draw(wide, 410, 36, 396, wide.h - 72, True)
        wide.save(f"findings/{name}")
        card = Art(415, height, title)
        card.text(28, 42, project, "strong", 16, MUTED)
        last = card.lines(28, 75, finding, 360, "finding", 23.5, 1.2)
        card.lines(28, height - 24, chart, 380, "data", 15, 1.4, MUTED)
        top = max(last + 24, 75 + 23.5 * 1.2 * 2 + 24)
        draw(card, 28, top, 359, height - 56 - top, False)
        card.save(f"findings/{name}-card")


FLOW = [("48", "Bronze", "tables as received"), ("31", "Silver", "tables cleaned"), ("18", "Gold", "views for analysis"), ("71", "Model", "DAX measures"), ("8", "Report", "Power BI pages")]
CHECK = "213 of 213 measure comparisons matched the release baseline"


def tick(art, x, y):
    art.add(f'<path d="M{n(x)} {n(y)}l5 5.5l10 -11.5" fill="none" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def flow():
    title = "How the project data moves: " + ", ".join(f"{layer}, {count} {what}" for count, layer, what in FLOW) + f". {CHECK}."
    wide, step = Art(846, 226, title), 163
    wide.rule(44, 104, 44 + 4 * step, STEEL, weight=2)
    for i, (count, layer, what) in enumerate(FLOW):
        x = 40 + i * step
        wide.text(x - 1, 84, count, "title", 50)
        wide.add(f'<circle cx="{x + 6}" cy="104" r="7" fill="{STEEL}" stroke="{STUDIO}" stroke-width="3"/>')
        wide.text(x, 138, layer, "strong", 17)
        wide.text(x, 160, what, "data", 15.5, MUTED)
    tick(wide, 41, 196)
    wide.text(66, 201, CHECK, "body", 16)
    wide.save("flow")
    narrow = Art(400, 420, title)
    narrow.add(f'<path d="M35 46V{46 + 4 * 66}" stroke="{STEEL}" stroke-width="2"/>')
    for i, (count, layer, what) in enumerate(FLOW):
        y = 46 + i * 66
        narrow.add(f'<circle cx="35" cy="{y}" r="7" fill="{STEEL}" stroke="{STUDIO}" stroke-width="3"/>')
        narrow.text(64, y + 15, count, "title", 44)
        narrow.text(142, y - 2, layer, "strong", 18)
        narrow.text(142, y + 20, what, "data", 17, MUTED)
    tick(narrow, 28, 366)
    narrow.lines(56, 371, CHECK, 320, "body", 17, 1.35)
    narrow.save("flow-narrow")


def teaching():
    facts = [("168", "students"), ("26", "sessions"), ("4.73", "average rating out of 5")]
    title = "Teaching at eYouth in DECI 2026: 168 students, 26 sessions, average rating 4.73 out of 5."
    for name, w, h, xs, y, size, label in (("teaching", 846, 132, (40, 268, 470), 72, 52, 16.5), ("teaching-narrow", 400, 150, (24, 124, 214), 74, 44, 16)):
        art = Art(w, h, title)
        for x, (value, what) in zip(xs, facts):
            art.text(x - 2, y, value, "title", size)
            if value == "4.73":  # the only measured score, drawn on its own scale
                start = x + face("title").width(value, size) + 18 if w > 400 else x
                top, width = (y - 13, w - 40 - start) if w > 400 else (h - 24, w - 24 - x)
                art.add(f'<path d="M{n(start)} {top}h{n(width)}" stroke="{LINE}" stroke-width="8" stroke-linecap="round"/><path d="M{n(start)} {top}h{n(width * 4.73 / 5)}" stroke="{ACCENT}" stroke-width="8" stroke-linecap="round"/>')
            art.text(x, y + label * 1.75, what if w > 400 else what.replace("average ", "").replace(" out of 5", " of 5"), "body", label, MUTED)
        art.save(name)


MARKS = {  # brand marks from the portfolio's contact page: view box, then path
    "kaggle": ((-1.2, 6.6, 8.4), "M.1025 7.3475c-.0681 0-.1022.0341-.1022.102v6.752c0 .0681.034.1022.1022.1022h.7049c.068 0 .1022-.034.1022-.1023v-1.481l.4187-.3985 1.5016 1.91c.041.0477.0884.0716.143.0716h.9091c.0476 0 .0748-.0135.0817-.0407.0135-.041.0066-.075-.0206-.1023l-1.9816-2.4618 1.9002-1.8384c.0204-.0205.0237-.051.01-.092-.0137-.0339-.0408-.051-.0816-.051h-.9398c-.0477 0-.0953.024-.143.0716L.9096 11.607V7.4496c0-.0679-.0342-.102-.1022-.102z"),
    "github": ((0, 0, 24), "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"),
    "linkedin": ((0, 0, 24), "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"),
    "email": ((0, 0, 24), "M2 4h20a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm10 9.2L21.4 6.4H2.6zm0 2.5L2 8.5V17.6h20V8.5z"),
}


def mark(art, name, x, y, size):
    (left, top, box), path = MARKS[name]
    art.add(f'<path transform="translate({x} {y}) scale({size / box:.4f}) translate({-left} {-top})" fill="{TEXT}" fill-rule="evenodd" d="{path}"/>')


def buttons():
    for name, label, icon in (("work", "Explore my work", None), ("cv", "Download CV", None), ("linkedin", "LinkedIn", "linkedin"), ("email", "Email me", "email"), ("kaggle", "Kaggle", "kaggle")):
        main, lead = name == "work", 26 if icon else 0
        width = round(face("strong").width(label, 16) + 34 + lead)
        art = Art(width, 44, label, panel=False)
        art.add(f'<rect x=".75" y=".75" width="{width - 1.5}" height="42.5" rx="7" fill="{ACCENT if main else RAISED}" stroke="{ACCENT if main else LINE}" stroke-width="1.5"/>')
        if icon:
            mark(art, icon, 17, 14, 16)
        art.text(17 + lead, 27.5, label, "strong", 16, INK if main else TEXT)
        art.save(f"buttons/{name}")


PYTHON = ("M31.885 16c-8.124 0-7.617 3.523-7.617 3.523l.01 3.65h7.752v1.095H21.197S16 23.678 16 31.876c0 8.196 4.537 7.906 4.537 7.906h2.708v-3.804s-.146-4.537 4.465-4.537h7.688s4.32.07 4.32-4.175v-7.019S40.374 16 31.885 16zm-4.275 2.454a1.394 1.394 0 1 1 0 2.79 1.393 1.393 0 0 1-1.395-1.395c0-.771.624-1.395 1.395-1.395z",
          "M32.115 47.833c8.124 0 7.617-3.523 7.617-3.523l-.01-3.65H31.97v-1.095h10.832S48 40.155 48 31.958c0-8.197-4.537-7.906-4.537-7.906h-2.708v3.803s.146 4.537-4.465 4.537h-7.688s-4.32-.07-4.32 4.175v7.019s-.656 4.247 7.833 4.247zm4.275-2.454a1.393 1.393 0 0 1-1.395-1.395 1.394 1.394 0 1 1 1.395 1.395z")


def icons():
    """Tool marks on one tile, so they read the same on light and dark pages."""

    def tile(name, title, draw):
        art = Art(40, 40, title, panel=False)
        art.add(f'<rect x=".5" y=".5" width="39" height="39" rx="9" fill="{STUDIO}" stroke="{LINE}"/>')
        draw(art)
        art.save(f"icons/{name}")

    def letters(fill, text, size):
        def draw(art):
            art.add(f'<rect x="8" y="8" width="24" height="24" rx="4" fill="{fill}"/>')
            art.text(20, 20 + size * .36, text, "value", size, "#fff", "middle")
        return draw

    tile("power-bi", "Power BI", lambda a: [a.add(f'<rect x="{x}" y="{y}" width="6" height="{31 - y}" rx="1.6" fill="{c}"/>') for x, y, c in ((9, 20, "#f7dc6b"), (17, 14, "#f2c811"), (25, 8, "#d99b0b"))])
    tile("sql-server", "SQL Server", lambda a: [a.add(f'<path d="M9 {y}c0 2.2 4.9 4 11 4s11-1.8 11-4v4.6c0 2.2-4.9 4-11 4s-11-1.8-11-4z" fill="#e4575c"/>') for y in (12.6, 18.6, 24.6)] + [a.add('<ellipse cx="20" cy="11.4" rx="11" ry="3.9" fill="#f08a8d"/>')])
    tile("python", "Python", lambda a: [a.add(f'<path transform="translate(8 8) scale(.75) translate(-16 -16)" fill="{c}" fill-rule="evenodd" d="{d}"/>') for d, c in zip(PYTHON, ("#5a9fd4", "#ffd43b"))])
    tile("excel", "Excel", letters("#1f9a5c", "X", 19))
    tile("typescript", "TypeScript", letters("#3178c6", "TS", 15))
    tile("github", "GitHub", lambda a: mark(a, "github", 8, 8, 24))


VIEWS = {  # file name: title, text, call to action, is it a video
    "report": ("The Power BI report", "Eight pages from our team’s project. Ahmed Saleh Abdelzaher supplied the report.", "Watch the walkthrough", True),
    "meridian": ("Meridian, the web app", "My own website on the project’s exported data, in English and Arabic.", "Open the live site", False),
}


def views():
    for name, (title, text, action, video) in VIEWS.items():
        art = Art(415, 384, f"{title}. {text} {action}.")
        picture = base64.b64encode((HERE / "views" / f"{name}.webp").read_bytes()).decode()
        art.add(f'<clipPath id="c"><rect x="12" y="12" width="391" height="220" rx="6"/></clipPath><image x="12" y="12" width="391" height="220" clip-path="url(#c)" href="data:image/webp;base64,{picture}"/>')
        art.text(24, 269, title, "finding", 22)
        art.lines(24, 295, text, 372, "body", 15.5, 1.4, MUTED)
        art.add(f'<path d="{"M25 345v13l11 -6.500z" if video else "M25 351.500h11m-4.500 -5l5 5l-5 5"}" fill="{ACCENT if video else "none"}" stroke="{ACCENT}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        art.text(46, 357, action, "strong", 16)
        art.save(f"views/{name}")


if __name__ == "__main__":
    hero("hero", 846, 446, 40, [(118, "name", 98, TEXT, "Omar Rezk"), (158, "body", 19, MUTED, "Data Analyst, BI Analyst and Power BI Developer in Cairo"), (201, "finding", 28, TEXT, "Data made clear. Decisions made better.")], 376, 118, 15)
    hero("hero-narrow", 400, 510, 24, [(76, "name", 60, TEXT, "Omar Rezk"), (113, "body", 19, MUTED, "Data Analyst, BI Analyst and"), (139, "body", 19, MUTED, "Power BI Developer in Cairo"), (186, "finding", 27, TEXT, "Data made clear."), (219, "finding", 27, TEXT, "Decisions made better.")], 424, 118, 15)
    findings()
    flow()
    teaching()
    buttons()
    icons()
    views()
