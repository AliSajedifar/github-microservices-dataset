"""Build the three README figures from local data using Python's standard library."""

import csv
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "figures"
INK = "#13283B"
MUTED = "#506479"
PAPER = "#FFFFFF"
GRID = "#DCE4EB"
# One color and one high-contrast text color per language, shared across figures.
COLORS = {
    "Java": ("#254C8D", PAPER),
    "TypeScript": ("#007F76", PAPER),
    "Python": ("#F2BD48", INK),
    "JavaScript": ("#7755A6", PAPER),
    "Go": ("#DB644C", "#151B29"),
    "C#": ("#73B9D6", INK),
    "Other": ("#C7D1DE", INK),
}


def read_counts():
    source = DATA / "cohorts.csv"
    with source.open(encoding="utf-8-sig", newline="") as file:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(file)]
    if [r["year"] for r in rows] != list(range(2015, 2027)):
        raise ValueError("Expected one row per creation year from 2015 through 2026.")
    for row in rows:
        total = sum(row[k] for k in COLORS)
        if min(row.values()) < 0 or not 0 < total == row["microservices"] <= row["classified"] <= row["collected"]:
            raise ValueError(f"Invalid counts for {row['year']}.")
    records = DATA / "repositories.csv"
    if records.is_file():
        from repositories import verify
        counts = verify(records, source)
        for row in rows:
            row.update({k: counts[row["year"]][k] for k in COLORS})
    return rows


def label(x, y, value, size=22, color=INK, weight=400, align="start"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{align}">{escape(str(value))}</text>')


def rect(x, y, w, h, color, radius=0):
    return (f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'rx="{radius}" fill="{color}"/>')


def write_svg(name, title, description, height, shapes):
    items = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" '
        f'width="1200" height="{height}" role="img" aria-labelledby="title desc">',
        f"<title id=\"title\">{escape(title)}</title>",
        f"<desc id=\"desc\">{escape(description)}</desc>",
        rect(0, 0, 1200, height, PAPER),
        '<g font-family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif" '
        'style="font-variant-numeric:tabular-nums">',
        label(42, 59, title, 34, weight=700),
        *shapes,
        "</g></svg>",
    ]
    (OUT / name).write_text("\n".join(items) + "\n", encoding="utf-8")


def pie(rows):
    counts = {k: sum(row[k] for row in rows) for k in COLORS}
    total = sum(counts.values())
    title = "Primary languages across the collection"
    shapes = [label(43, 99, f"{total:,} microservice repositories created from 2015 through September 25, 2026", 22, MUTED)]
    cx, cy, radius = 299, 370, 222
    left, right = 615, 1144
    shapes.extend([
        label(left, 158, "GitHub primary language", 21, MUTED, 600),
        label(right, 158, "Repositories", 21, MUTED, 600, "end"),
        rect(left, 177, right-left, 2, GRID),
    ])

    def point(angle, distance):
        return cx + distance * math.cos(angle), cy + distance * math.sin(angle)

    start = -math.pi / 2
    for i, (name, count) in enumerate(counts.items()):
        fill, text_color = COLORS[name]
        angle = 2 * math.pi * count / total
        end = start + angle
        a, b = point(start, radius)
        c, d = point(end, radius)
        pct = 100 * count / total
        tooltip = f"{name} — {count:,} repositories ({pct:.2f}%)"
        shapes.append(
            f'<path d="M {cx},{cy} L {a:.3f},{b:.3f} A {radius},{radius} 0 {int(angle > math.pi)},1 '
            f'{c:.3f},{d:.3f} Z" fill="{fill}" stroke="white" stroke-width="3">'
            f'<title>{escape(tooltip)}</title></path>')
        x, y = point(start + angle/2, radius * (.62 if pct >= 16 else .72))
        shapes.append(label(x, y + 8, f"{pct:.1f}%", 24, text_color, 700, "middle"))
        start = end
        y = 220 + i * 58
        shapes.extend([rect(left, y-19, 21, 21, fill, 4),
                       label(left+39, y, name, 25, weight=500),
                       label(right, y, f"{count:,}", 26, INK, 650, "end")])
        if i < len(counts) - 1:
            shapes.append(rect(left, y+19, right-left, 1.2, GRID))
    description = "Each repository appears once. " + ", ".join(f"{k} {v}" for k,v in counts.items()) + "."
    write_svg("languages.svg", title, description, 639, shapes)


def bars(rows, relative=False):
    title = ("Language shares by creation year" if relative else
             "Microservice repositories by creation year")
    subtitle = ("Each column represents 100% of that year’s microservice repositories."
                if relative else "Each column shows how many repositories were created that year.")
    shapes = [label(43, 99, subtitle, 22, MUTED)]
    legend_x = [44, 177, 378, 541, 746, 859, 971]
    for x, (name, colors) in zip(legend_x, COLORS.items()):
        shapes += [rect(x, 134, 20, 20, colors[0], 4), label(x+30, 152, name, 22, weight=500)]
    left, right, top, bottom = 95, 1167, 208, 595
    max_count = max(r["microservices"] for r in rows)
    ymax = 100 if relative else math.ceil(max_count / 100) * 100
    step = 25 if relative else 100
    pitch = (right-left) / len(rows)
    width = pitch * .655
    shapes.append(rect(right-pitch+3, top-18, pitch-6, bottom-top+70, "#F1F5F8", 7))
    for value in range(0, ymax+1, step):
        y = bottom - (bottom-top) * value/ymax
        shapes.extend([rect(left, y, right-left, 1.4 if value else 2, GRID if value else "#BCCAD6"),
                       label(left-15, y+7, f"{value}%" if relative else str(value), 20, MUTED, 500, "end")])
    for i, row in enumerate(rows):
        x = left + pitch * (i+.5)
        total = row["microservices"]
        y = bottom
        for name, (color, text_color) in COLORS.items():
            n = row[name]
            if not n:
                continue
            h = (bottom-top) * n / (total if relative else ymax)
            y -= h
            tooltip = f"{row['year']} · {name} · {n} of {total} ({100*n/total:.2f}%)"
            shapes.extend([f"<g><title>{escape(tooltip)}</title>",
                           rect(x-width/2, y, width, h+.02, color)])
            if h >= 32 and not relative:
                shapes.append(label(x, y+h/2+6, n, 19, text_color, 650, "middle"))
            shapes.append("</g>")
        if not relative:
            shapes.append(label(x, y-12, total, 23, INK, 700, "middle"))
        shapes.append(label(x, bottom+36, str(row["year"]), 20, INK, 550, "middle"))
    shapes.append(label(43, 688, "2026 covers January 1 through September 25 UTC.", 21, MUTED))
    shapes.append(label(right, 688, "GitHub primary language", 21, MUTED, 500, "end"))
    description = ("Colors show language shares within each year. " if relative else
                   "Colors show counts by language. Totals above each column. ")
    description += "Yearly totals are " + ", ".join(str(r["microservices"]) for r in rows) + ". The last year is partial."
    write_svg("shares-by-year.svg" if relative else "by-year.svg", title, description, 723, shapes)


def main():
    rows = read_counts()
    OUT.mkdir(exist_ok=True)
    pie(rows)
    bars(rows)
    bars(rows, relative=True)
    print(f"Built three SVG figures from {sum(r['microservices'] for r in rows):,} repositories.")


if __name__ == "__main__":
    main()
