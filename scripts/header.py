"""Writes assets/header-light.svg and assets/header-dark.svg.

Text is drawn as outlines, because an SVG shown through <img> on GitHub cannot
load web fonts. The fonts are fetched once into scripts/.fonts (gitignored).

    python3 -m venv .venv && .venv/bin/pip install fonttools uharfbuzz
    .venv/bin/python scripts/header.py
"""
import pathlib
import urllib.request

from textpath import shape, text_path

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "scripts" / ".fonts"
FONTS = {
    "sans": ("BricolageGrotesque.ttf",
             "https://github.com/google/fonts/raw/main/ofl/bricolagegrotesque/"
             "BricolageGrotesque%5Bopsz,wdth,wght%5D.ttf"),
    "mono": ("JetBrainsMono.ttf",
             "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/"
             "JetBrainsMono%5Bwght%5D.ttf"),
}

# Colour tokens of lemiorhanergin.com (assets/site.css in lemiorhan.github.io).
THEMES = {
    "light": dict(paper="#F4F6FA", rule="#D2D9E5", ink="#0F2647", soft="#4A5D7C",
                  accent="#FF6B1A", accent_text="#C2410C"),
    "dark": dict(paper="#0B1A30", rule="#22385A", ink="#E6ECF6", soft="#97A8C4",
                 accent="#FF7A2E", accent_text="#FF9752"),
}

W, H = 1000, 340
# git prints "HEAD -> main" with a plain hyphen and angle bracket; JetBrains Mono would join them.
PLAIN = {"kern": True, "liga": False, "calt": False}
NAME = "Lemi Orhan Ergin"
ROLE = (("Software crafter.",), ("Co-founder of ", "Craftgate", "."))
PROMPT = ("$", " git log --oneline --graph")
# The hero log on lemiorhanergin.com, newest first.
LOG = [("2020", "Craftgate"), ("2018", "Craftbase"), ("2017", "iyzico"),
       ("2015", "ACM"), ("2012", "Sony"), ("2012", "GittiGidiyor")]


def font(key):
    name, url = FONTS[key]
    path = FONT_DIR / name
    if not path.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return str(path)


def path_el(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def build(theme):
    c = THEMES[theme]
    sans, mono = font("sans"), font("mono")
    display = {"wght": 800, "wdth": 75, "opsz": 96}
    body = {"wght": 560, "wdth": 100, "opsz": 24}
    label = {"wght": 640, "wdth": 100, "opsz": 18}
    mono_axes = {"wght": 450}

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
           f'width="{W}" height="{H}" role="img" aria-labelledby="t">',
           f'<title id="t">Lemi Orhan Ergin. Software crafter. Co-founder of Craftgate.</title>',
           '<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0.55" stop-color="{c["paper"]}" stop-opacity="0"/>'
           f'<stop offset="1" stop-color="{c["paper"]}" stop-opacity="1"/>'
           '</linearGradient></defs>',
           f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" '
           f'fill="{c["paper"]}" stroke="{c["rule"]}" stroke-width="2"/>']

    x0 = 52
    d, w = text_path(PROMPT[0], mono, 19, x0, 74, mono_axes, features=PLAIN)
    out.append(path_el(d, c["accent_text"]))
    d, _ = text_path(PROMPT[1], mono, 19, x0 + w, 74, mono_axes, features=PLAIN)
    out.append(path_el(d, c["soft"]))

    d, name_w = text_path(NAME, sans, 116, x0 - 4, 176, display, tracking=-0.005)
    out.append(path_el(d, c["ink"]))

    for line_no, line in enumerate(ROLE):
        x, y = x0, 236 + line_no * 48
        for part in line:
            d, w = text_path(part, sans, 40, x, y, body)
            out.append(path_el(d, c["ink"]))
            if part == "Craftgate":
                out.append(f'<rect x="{x:.1f}" y="{y + 9}" width="{w:.1f}" height="3.5" '
                           f'rx="1.5" fill="{c["accent"]}"/>')
            x += w

    gx = 792
    top = 62
    pill_text = "HEAD -> main"
    _, pw, _, _ = shape(pill_text, mono, 16, mono_axes, PLAIN)
    pill_w = pw + 26
    out.append(f'<line x1="{gx}" y1="{top + 14}" x2="{gx}" y2="{H - 2}" '
               f'stroke="{c["ink"]}" stroke-width="3"/>')
    out.append(f'<rect x="{gx - pill_w / 2:.1f}" y="{top - 14}" width="{pill_w:.1f}" height="28" '
               f'rx="14" fill="{c["paper"]}" stroke="{c["accent"]}" stroke-width="2"/>')
    d, _ = text_path(pill_text, mono, 16, gx, top + 6, mono_axes, anchor="middle", features=PLAIN)
    out.append(path_el(d, c["accent_text"]))

    row = 40
    for i, (year, org) in enumerate(LOG):
        y = top + 46 + i * row
        d, _ = text_path(year, mono, 17, gx - 24, y + 6, mono_axes, anchor="end", features=PLAIN)
        out.append(path_el(d, c["soft"]))
        out.append(f'<circle cx="{gx}" cy="{y}" r="7.5" fill="{c["paper"]}" '
                   f'stroke="{c["ink"]}" stroke-width="3"/>')
        d, _ = text_path(org, sans, 23, gx + 22, y + 8, label)
        out.append(path_el(d, c["ink"]))

    out.append(f'<rect x="{gx - 90}" y="170" width="{W - 2 - (gx - 90)}" height="{H - 172}" '
               f'fill="url(#fade)"/>')
    out.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" '
               f'stroke="{c["rule"]}" stroke-width="2"/>')
    out.append('</svg>')
    return "\n".join(out) + "\n", name_w


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    for theme in THEMES:
        svg, name_w = build(theme)
        target = ROOT / "assets" / f"header-{theme}.svg"
        target.write_text(svg)
        print(f"{target.relative_to(ROOT)}  {len(svg) / 1024:.1f} KiB  name width {name_w:.0f}px")
