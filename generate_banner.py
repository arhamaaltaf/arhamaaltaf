#!/usr/bin/env python3
"""
Generates assets/banner.svg — an animated pixel-art room.
  * The monitor scrolls your latest commits (pulled from the GitHub API).
  * Each book on the shelf is one language from your repos.
  * Stars twinkle, the clock ticks, the coffee steams, the cat snoozes.

Run by .github/workflows/banner.yml every 6 hours.
Local preview with fake data:  python scripts/generate_banner.py --demo
"""
import datetime
import json
import math
import os
import sys
import urllib.request
from html import escape

USER = os.environ.get("GH_USER", "arhamaaltaf")
NAME = os.environ.get("DISPLAY_NAME", "ARHAM ALTAF")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("OUT", "assets/banner.svg")

W, H = 880, 320

LANG_COLORS = {
    "Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A", "HTML": "#E34C26", "CSS": "#663399", "Java": "#B07219",
    "C++": "#F34B7D", "C": "#A8B9CC", "C#": "#178600", "Go": "#00ADD8", "Rust": "#DEA584",
    "Shell": "#89E051", "Solidity": "#AA6746", "Kotlin": "#A97BFF", "PHP": "#4F5D95",
    "Dart": "#00B4AB", "R": "#198CE7", "SQL": "#E38C00", "Vue": "#41B883",
}


# ----------------------------------------------------------------- data ----
def api(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "pixel-banner"},
    )
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fetch():
    repos = [r for r in api(f"/users/{USER}/repos?per_page=100&sort=pushed") if not r.get("fork")]
    langs = []
    for r in repos:
        if r.get("language") and r["language"] not in langs:
            langs.append(r["language"])
    commits = []
    for r in repos[:6]:
        try:
            for c in api(f"/repos/{USER}/{r['name']}/commits?author={USER}&per_page=5"):
                commits.append((c["commit"]["author"]["date"], r["name"],
                                c["commit"]["message"].splitlines()[0]))
        except Exception:
            continue  # empty repo, etc.
    commits.sort(reverse=True)
    return [(repo, msg) for _, repo, msg in commits[:10]], langs[:9]


def demo():
    return [
        ("aqi-predictor-karachi", "Auto: Updated models"),
        ("appco", "Explain duplicate owner email"),
        ("appco", "Configured website with server"),
        ("appco", "Fixed conflicts"),
        ("aqd-ai", "Add sensor ingestion pipeline"),
        ("internpk", "Initial scaffold"),
        ("aqi-predictor-karachi", "Tune XGBoost params"),
    ], ["Jupyter Notebook", "TypeScript", "Python", "JavaScript", "HTML"]


# ------------------------------------------------------------- drawing ----
def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def short(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


def build(commits, langs):
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y")
    p = []  # svg parts

    # wall + wallpaper stripes
    p.append(rect(0, 0, W, 250, "#1E2140"))
    for x in range(0, W, 40):
        p.append(rect(x, 0, 2, 250, "#252a4f"))
    p.append(rect(0, 244, W, 6, "#15172E"))

    # monitor glow on wall
    p.append('<ellipse cx="440" cy="134" rx="170" ry="100" fill="url(#halo)" class="glow"/>')

    # window — night sky, moon, skyline, twinkling stars
    p.append(rect(44, 34, 162, 132, "#8B6A4A"))
    p.append(rect(50, 40, 150, 120, "#0B1636"))
    stars = [(62, 52), (92, 70), (110, 48), (140, 60), (70, 90), (184, 98), (150, 86), (98, 104)]
    for i, (sx, sy) in enumerate(stars):
        p.append(rect(sx, sy, 3, 3, "#E6EDF3", f'class="star" style="animation-delay:{i * 0.4:.1f}s"'))
    p.append('<circle cx="170" cy="66" r="12" fill="#F4E7B0"/><circle cx="165" cy="62" r="3" fill="#E3D396"/>'
             '<circle cx="174" cy="71" r="2" fill="#E3D396"/>')
    sky = [(50, 128, 22, 32), (72, 116, 18, 44), (90, 134, 26, 26), (116, 110, 20, 50),
           (136, 126, 24, 34), (160, 120, 18, 40), (178, 132, 22, 28)]
    for bx, by, bw, bh in sky:
        p.append(rect(bx, by, bw, bh, "#131E45"))
        for wy in range(by + 5, 156, 9):
            for wx in range(bx + 4, bx + bw - 3, 7):
                if (wx * 7 + wy * 3) % 5 < 2:
                    p.append(rect(wx, wy, 3, 4, "#F2C94C", 'opacity=".85"'))
    p.append(rect(123, 40, 4, 120, "#8B6A4A") + rect(50, 98, 150, 4, "#8B6A4A"))
    p.append(rect(38, 160, 174, 8, "#6E5238"))
    # cactus on sill
    p.append(rect(176, 146, 16, 14, "#B5653A") + rect(174, 144, 20, 4, "#C97A4A"))
    p.append(rect(181, 124, 6, 20, "#3FA34D") + rect(175, 130, 6, 4, "#3FA34D") + rect(175, 126, 3, 6, "#3FA34D")
             + rect(187, 134, 5, 4, "#3FA34D") + rect(190, 130, 3, 6, "#3FA34D"))

    # name sign
    p.append(rect(326, 12, 228, 42, "#2A2A2A") + rect(330, 16, 220, 34, "#F5ECD2"))
    p.append(f'<text x="440" y="40" text-anchor="middle" class="mono" font-size="20" font-weight="bold" '
             f'letter-spacing="3" fill="#1B1F3A">{escape(NAME)}</text>')

    # clock
    p.append('<circle cx="740" cy="68" r="24" fill="#2A2A2A"/><circle cx="740" cy="68" r="20" fill="#F5ECD2"/>')
    for k in range(12):
        a = math.radians(k * 30)
        p.append(rect(round(740 + 16 * math.sin(a)) - 1, round(68 - 16 * math.cos(a)) - 1, 2, 2, "#2A2A2A"))
    p.append('<line x1="740" y1="68" x2="740" y2="58" stroke="#2A2A2A" stroke-width="3">'
             '<animateTransform attributeName="transform" type="rotate" from="0 740 68" to="360 740 68" '
             'dur="120s" repeatCount="indefinite"/></line>')
    p.append('<line x1="740" y1="68" x2="740" y2="52" stroke="#2A2A2A" stroke-width="2">'
             '<animateTransform attributeName="transform" type="rotate" from="0 740 68" to="360 740 68" '
             'dur="10s" repeatCount="indefinite"/></line>')

    # shelf with one book per language
    p.append(rect(660, 150, 168, 6, "#7A5236") + rect(672, 156, 4, 10, "#5E3E28") + rect(812, 156, 4, 10, "#5E3E28"))
    books = langs or ["Python"]
    bx = 668
    for i, lang in enumerate(books):
        bh = 30 + (i * 7) % 10
        bw = 14 if i % 3 else 16
        col = LANG_COLORS.get(lang, "#8B949E")
        spine = rect(bx + 3, 150 - bh + 5, bw - 6, 2, "#FFFFFF", 'opacity=".5"')
        band = rect(bx + 3, 150 - 9, bw - 6, 2, "#000000", 'opacity=".25"')
        p.append(f'<g><title>{escape(lang)}</title>{rect(bx, 150 - bh, bw, bh, col)}{spine}{band}</g>')
        bx += bw + 2
    # a little plant on the end of the shelf
    p.append(rect(bx + 6, 136, 14, 14, "#B5653A") + rect(bx + 9, 124, 3, 12, "#3FA34D")
             + rect(bx + 13, 120, 3, 16, "#3FA34D") + rect(bx + 5, 128, 4, 3, "#3FA34D") + rect(bx + 16, 126, 4, 3, "#3FA34D"))

    # floor
    p.append(rect(0, 250, W, 70, "#4A3326"))
    for y in (270, 292):
        p.append(rect(0, y, W, 2, "#3D2A1F"))
    for i, x in enumerate(range(0, W, 120)):
        p.append(rect(x + (60 if i % 2 else 0), 252, 2, 18, "#3D2A1F"))
        p.append(rect(x + (0 if i % 2 else 60), 272, 2, 20, "#3D2A1F"))
    # rug
    p.append(rect(600, 280, 210, 26, "#6B2F45") + rect(606, 284, 198, 18, "#8A3D5A") + rect(612, 288, 186, 10, "#6B2F45"))

    # desk
    p.append(rect(260, 200, 360, 10, "#7A5236") + rect(260, 210, 360, 4, "#5E3E28"))
    p.append(rect(272, 214, 10, 36, "#5E3E28") + rect(598, 214, 10, 36, "#5E3E28"))

    # lamp + light cone
    p.append('<polygon points="284,140 312,140 336,200 262,200" fill="#F2C94C" class="glow" opacity=".15"/>')
    p.append(rect(286, 194, 22, 6, "#444C56") + rect(295, 140, 4, 54, "#444C56") + rect(280, 128, 36, 12, "#596370")
             + rect(288, 140, 18, 3, "#F2C94C"))

    # monitor
    p.append(rect(320, 72, 240, 124, "#2D333B") + rect(432, 196, 16, 4, "#2D333B"))
    p.append(rect(328, 80, 224, 106, "#0D1117") + rect(328, 80, 224, 12, "#161B22"))
    for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        p.append(rect(333 + i * 7, 84, 4, 4, c))
    p.append('<text x="358" y="89" class="mono" font-size="7.5" fill="#8B949E">~/' + escape(USER) + '</text>')
    p.append(rect(545, 83, 4, 6, "#3FB950", 'class="cursor"'))

    lines = [("", "$ git log --oneline", "#C9D1D9")]
    for repo, msg in commits or [("", "no commits yet - go build something!")]:
        repo_s = short(repo, 22)
        lines.append((repo_s, short(msg, 40 - len(repo_s) - 2), "#C9D1D9"))
    LH, TOP, VIEW = 12, 104, 93
    set_h = len(lines) * LH
    copies = math.ceil(VIEW / set_h) + 1
    text = []
    for c in range(copies):
        for i, (repo, msg, col) in enumerate(lines):
            y = TOP + (c * len(lines) + i) * LH
            if repo:
                text.append(f'<text x="334" y="{y}" class="mono" font-size="8.5">'
                            f'<tspan fill="#3FB950">{escape(repo)}:</tspan> <tspan fill="{col}">{escape(msg)}</tspan></text>')
            else:
                text.append(f'<text x="334" y="{y}" class="mono" font-size="8.5" fill="#F2C94C">{escape(msg)}</text>')
    dur = max(8, len(lines) * 1.6)
    p.append(f'<g clip-path="url(#scr)"><g class="scroll" style="animation-duration:{dur:.1f}s">'
             + "".join(text) + "</g></g>")

    # keyboard + mouse
    p.append(rect(388, 201, 104, 6, "#30363D"))
    for kx in range(392, 488, 8):
        p.append(rect(kx, 202, 5, 2, "#545D68"))
    p.append(rect(500, 202, 8, 5, "#30363D"))

    # coffee mug with steam
    p.append(rect(574, 186, 14, 14, "#E6EDF3") + rect(588, 189, 4, 2, "#E6EDF3") + rect(590, 189, 2, 8, "#E6EDF3")
             + rect(588, 195, 4, 2, "#E6EDF3") + rect(576, 188, 10, 2, "#6F4E37"))
    for i, sx in enumerate((577, 582)):
        p.append(rect(sx, 176, 2, 7, "#C9D1D9", f'class="steam" style="animation-delay:{i * 1.2}s"'))

    # chair
    p.append(rect(408, 216, 64, 6, "#2D333B") + rect(436, 222, 8, 22, "#2D333B") + rect(414, 244, 52, 4, "#2D333B")
             + rect(414, 248, 4, 2, "#111") + rect(462, 248, 4, 2, "#111"))

    # sleeping cat on rug
    p.append(f'<g class="tail">{rect(634, 280, 18, 5, "#E8A15B")}</g>')
    p.append(rect(650, 272, 48, 16, "#E8A15B") + rect(658, 272, 4, 16, "#C97F3C") + rect(670, 272, 4, 16, "#C97F3C")
             + rect(694, 266, 20, 18, "#E8A15B") + rect(694, 261, 5, 5, "#E8A15B") + rect(709, 261, 5, 5, "#E8A15B")
             + rect(699, 274, 5, 1, "#3B2A20") + rect(707, 274, 4, 1, "#3B2A20") + rect(704, 278, 2, 2, "#E06C75"))
    for i in range(3):
        p.append(f'<text x="716" y="258" class="mono z" font-size="{9 + i * 2}" fill="#C9D1D9" '
                 f'style="animation-delay:{i}s">z</text>')

    p.append(f'<text x="{W - 10}" y="{H - 8}" text-anchor="end" class="mono" font-size="8" fill="#C9A98A" '
             f'opacity=".7">auto-updated {today}</text>')

    css = f"""
    .mono{{font-family:'Courier New',ui-monospace,SFMono-Regular,Menlo,monospace}}
    rect{{shape-rendering:crispEdges}}
    @keyframes scroll{{from{{transform:translateY(0)}}to{{transform:translateY(-{set_h}px)}}}}
    .scroll{{animation:scroll linear infinite}}
    @keyframes twinkle{{0%,100%{{opacity:1}}50%{{opacity:.15}}}}
    .star{{animation:twinkle 3s ease-in-out infinite}}
    @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
    .cursor{{animation:blink 1s steps(1) infinite}}
    @keyframes steam{{0%{{transform:translateY(0);opacity:0}}30%{{opacity:.8}}100%{{transform:translateY(-14px);opacity:0}}}}
    .steam{{animation:steam 2.4s ease-out infinite}}
    @keyframes zz{{0%{{transform:translate(0,0);opacity:0}}20%{{opacity:1}}100%{{transform:translate(10px,-24px);opacity:0}}}}
    .z{{opacity:0;animation:zz 3s ease-out infinite}}
    @keyframes tail{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-20deg)}}}}
    .tail{{transform-box:fill-box;transform-origin:100% 50%;animation:tail 2.2s ease-in-out infinite}}
    @keyframes glow{{0%,100%{{opacity:.22}}50%{{opacity:.38}}}}
    .glow{{animation:glow 4s ease-in-out infinite}}
    """
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="{escape(NAME)} pixel room banner">'
            f'<style>{css}</style><defs><clipPath id="scr"><rect x="328" y="93" width="224" height="{VIEW}"/>'
            f'</clipPath><radialGradient id="halo"><stop offset="0" stop-color="#3FB950" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="#3FB950" stop-opacity="0"/></radialGradient></defs>' + "".join(p) + "</svg>")


if __name__ == "__main__":
    commits, langs = demo() if "--demo" in sys.argv else fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build(commits, langs))
    print(f"wrote {OUT}: {len(commits)} commits, {len(langs)} languages")
