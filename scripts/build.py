"""Redraws the mainframe, case files, evidence board and README folders from projects.json.

Required for each project: name, tagline, status, tools.
Optional: show, color, card, readout, facts, link, details.
"""
import glob
import json
import os
import re
from xml.sax.saxutils import escape

BG, AMB, GRN, DIM, PAPER = "#0f0819", "#ff6a00", "#3dff8a", "#4a2a80", "#e8dcff"
PALETTE = [GRN, "#ff4d6d", "#6fd3ff", AMB, "#b48cff", "#ffd23f"]
START, END = "<!-- projects:start -->", "<!-- projects:end -->"


def t(x, y, s, size=14, fill=AMB, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>'


def fit(s, size, width):
    """Shrink long text so it stays inside its box (Courier is about 0.6em wide)."""
    s = str(s)
    size = min(size, round(width / (max(len(s), 1) * 0.6), 1))
    if size < 10:
        size, s = 10, s[: int(width / 6) - 1] + "…"
    return s, size


def ft(x, y, s, size, width, fill, anchor="start", extra=""):
    s, size = fit(s, size, width)
    return t(x, y, s, size, fill, anchor, extra)


def svg(name, w, h, body, css, label):
    with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
        f.write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, {'"': '&quot;'})}">
<style>text{{font-family:'Courier New',ui-monospace,monospace;font-weight:700}}
.blink{{animation:bl 1.1s steps(2,start) infinite}}@keyframes bl{{to{{visibility:hidden}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ro.h0{{opacity:1}}}}</style>
{body}</svg>''')


def mainframe(projects):
    n = len(projects)
    pairs = n // 2
    if pairs == 1:
        rows = [193]
    else:
        rows = [86 + i * (214 if pairs == 2 else 122) for i in range(pairs)]
    cx = 450
    cy = max(247, (rows[0] + rows[-1]) // 2 + 54) if rows else 247

    spots, paths = [], []
    for i in range(pairs * 2):
        y, left = rows[i // 2], i % 2 == 0
        spots.append((36 if left else 604, y))
        target = cy + max(-32, min(32, y + 54 - cy))
        a, b, c = (296, 360, 420) if left else (604, 540, 480)
        paths.append(f"M{a} {y + 54} H{b} L{c} {target}")
    if n % 2:
        y = max(cy + 125, rows[-1] if rows else 0)
        spots.append((320, y))
        paths.append(f"M450 {y} V{cy + 43}")

    top = max(max(y for _, y in spots) + 108, cy + 95) + 20
    w, h = 900, top + 146
    b = f'''<defs><pattern id="hex" width="42" height="24" patternUnits="userSpaceOnUse"><path d="M0 12 L7 0 H21 L28 12 L21 24 H7 Z M28 12 H42" fill="none" stroke="{AMB}" stroke-opacity=".09"/></pattern>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.5" fill="#000" opacity=".35"/></pattern></defs>
<rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#hex)"/>'''
    b += f'<rect x="3" y="3" width="894" height="44" fill="{AMB}"/>' + t(20, 33, "CASE MAINFRAME // ARCHIVE CORE", 20, BG)
    b += t(880, 32, "LIVE", 16, BG, "end") + f'<circle class="blink" cx="826" cy="26" r="6" fill="{BG}"/>'

    for i, (p, path) in enumerate(zip(projects, paths)):
        col = p["color"]
        b += f'<path d="{path}" fill="none" stroke="{DIM}" stroke-width="3"/><path class="flow" d="{path}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="4 14"/>'
        b += f'<circle r="5" fill="{col}"><animateMotion dur="2s" begin="{i * 0.4:.1f}s" repeatCount="indefinite" path="{path}"/></circle>'

    for r, dash, dur, rev in [(92, "40 12", 24, False), (74, "6 8", 14, True), (56, "90 30", 9, False)]:
        a, z = (360, 0) if rev else (0, 360)
        b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{AMB}" stroke-width="3" stroke-dasharray="{dash}"><animateTransform attributeName="transform" type="rotate" from="{a} {cx} {cy}" to="{z} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></circle>'
    b += f'<circle class="pulse" cx="{cx}" cy="{cy}" r="44" fill="{AMB}"/>' + t(cx, cy - 2, "CORE", 20, BG, "middle") + t(cx, cy + 17, "SAHIL", 13, BG, "middle")

    for i, (p, (x, y)) in enumerate(zip(projects, spots)):
        col = p["color"]
        shape = f"M{x} {y} H{x + 236} L{x + 260} {y + 24} V{y + 108} H{x} Z"
        b += f'<path d="{shape}" fill="#1a0b2e" stroke="{col}" stroke-width="2"/>'
        b += f'<path class="hl h{i}" d="{shape}" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-width="6"/>'
        b += t(x + 14, y + 26, f"CASE {i + 1:02}", 13, col) + ft(x + 14, y + 57, p["card"], 24, 232, PAPER)
        b += ft(x + 14, y + 78, p["tagline"], 13, 232, AMB) + ft(x + 14, y + 99, f'[{p["status"]}]', 13, 232, col)

    b += f'<rect x="36" y="{top}" width="828" height="122" fill="#0a0612" stroke="{GRN}" stroke-width="2"/><rect x="36" y="{top}" width="828" height="28" fill="{GRN}"/>'
    b += t(50, top + 20, "ANALYSIS READOUT", 15, BG)
    for i, p in enumerate(projects):
        b += f'<g class="ro h{i}">' + t(850, top + 20, f"NOW SCANNING: CASE {i + 1:02}", 15, BG, "end")
        b += ft(56, top + 61, "> " + p["card"], 22, 780, p["color"])
        b += "".join(ft(56, top + 88 + j * 22, line, 16, 790, GRN) for j, line in enumerate(p["readout"][:2])) + "</g>"
    b += f'<rect class="sweep" width="{w}" height="50" y="-60" fill="{AMB}" opacity=".06"/><rect width="{w}" height="{h}" fill="url(#scan)"/>'
    b += f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="none" stroke="{AMB}" stroke-width="2"/>'

    css = f".sweep{{animation:sw 6s linear infinite}}@keyframes sw{{to{{transform:translateY({h + 120}px)}}}}"
    css += ".flow{animation:fl 1s linear infinite}@keyframes fl{to{stroke-dashoffset:-18}}.pulse{animation:pu 2s ease-in-out infinite}@keyframes pu{50%{opacity:.65}}"
    if n > 1:
        share = 100 / n
        css += f".hl,.ro{{opacity:0;animation:cy {4 * n}s linear infinite}}@keyframes cy{{0%,{share - 0.1:.2f}%{{opacity:1}}{share:.2f}%,100%{{opacity:0}}}}"
        css += "".join(f".h{i}{{animation-delay:{4 * i - 4 * n}s}}" for i in range(n))
    svg("mainframe", w, h, b, css, "Animated console cycling through: " + ", ".join(p["name"] for p in projects))


def case_file(number, p):
    w, h, col = 900, 330, p["color"]
    b = f'<rect width="{w}" height="{h}" fill="{BG}"/><path d="M24 46 V18 H250 L278 46 Z" fill="{AMB}"/>'
    b += f'<rect x="24" y="44" width="852" height="268" fill="#1a0b2e" stroke="{AMB}" stroke-width="2"/>'
    b += t(40, 38, f"CASE FILE #{number:02}", 17, BG) + ft(48, 88, p["name"].upper(), 32, 590, PAPER)
    b += f'<path d="M48 102 H852" stroke="{PAPER}" stroke-width="2"/>'
    for i, (key, value) in enumerate(p["facts"][:5]):
        y = 138 + i * 34
        b += f'<g class="row r{i}">' + ft(48, y, key, 16, 135, AMB) + ft(196, y, value, 16, 455, PAPER)
        b += f'<path d="M196 {y + 9} H650" stroke="{PAPER}" stroke-opacity=".25" stroke-dasharray="3 4"/></g>'
    b += f'<g transform="translate(758 235) rotate(-14)"><g class="stamp" fill="none" stroke="{col}"><circle r="72" stroke-width="5"/><circle r="62" stroke-width="1.5"/>'
    b += f'<rect x="-88" y="-21" width="176" height="42" fill="#1a0b2e" stroke-width="3"/>' + ft(0, 8, p["status"], 24, 164, col, "middle", 'stroke="none"') + "</g></g>"
    b += f'<g class="lens"><circle cx="680" cy="80" r="25" fill="#9fd8ff" fill-opacity=".25" stroke="{PAPER}" stroke-width="5"/><path d="M698 98 l22 22" stroke="{PAPER}" stroke-width="9" stroke-linecap="round"/></g>'
    css = ".row{animation:ro .4s ease-out both}@keyframes ro{from{opacity:0;transform:translateX(-14px)}}"
    css += "".join(f".r{i}{{animation-delay:{i * 0.25}s}}" for i in range(5))
    css += ".stamp{animation:st .45s ease-in 1.5s both}@keyframes st{from{opacity:0;transform:scale(2.2)}}.lens{animation:ln 7s ease-in-out infinite alternate}@keyframes ln{to{transform:translateX(130px)}}"
    label = f'Case file {number}: {p["name"]}. ' + ". ".join(f"{k}: {v}" for k, v in p["facts"])
    svg(f'case-{p["slug"]}', w, h, b, css, label)


def evidence_board(projects):
    tools = list(dict.fromkeys(tool for p in projects for tool in p["tools"]))
    half = (len(tools) + 1) // 2
    w, h = 900, max(half, len(projects), 3) * 105 + 75
    spread = lambda i, count: 80 + i * ((h - 175) / (count - 1)) if count > 1 else (h - 70) / 2
    tool_at = {tool: (40, spread(i, half)) for i, tool in enumerate(tools[:half])}
    tool_at.update({tool: (710, spread(i, len(tools) - half)) for i, tool in enumerate(tools[half:])})
    proj_at = [(350, spread(i, len(projects))) for i in range(len(projects))]

    b = f'<rect width="{w}" height="{h}" fill="{BG}"/><rect x="6" y="6" width="888" height="{h - 12}" fill="none" stroke="#7b3fe4" stroke-width="12"/>'
    b += t(450, 44, "EVIDENCE BOARD // WHAT CONNECTS TO WHAT", 20, AMB, "middle")
    k = 0
    for p, (px, py) in zip(projects, proj_at):
        for tool in p["tools"]:
            tx, ty = tool_at[tool]
            x1, x2 = (tx + 150, px) if tx < 400 else (tx, px + 200)
            b += f'<path class="str" style="animation-delay:{k * 0.2:.1f}s" pathLength="100" d="M{x1} {ty + 28:.0f} Q{(x1 + x2) / 2} {(ty + py) / 2 + 60:.0f} {x2} {py + 35:.0f}" fill="none" stroke="#ff4d6d" stroke-width="2"/>'
            k += 1

    def note(x, y, width, height, label, size, fill, tilt):
        return (f'<g transform="rotate({tilt} {x + width / 2} {y + height / 2:.0f})"><rect x="{x + 4}" y="{y + 5:.0f}" width="{width}" height="{height}" fill="#000" opacity=".4"/>'
                f'<rect x="{x}" y="{y:.0f}" width="{width}" height="{height}" fill="{fill}"/>' + ft(x + width / 2, round(y + height / 2 + 7), label, size, width - 14, PAPER, "middle")
                + f'<circle cx="{x + width / 2}" cy="{y + 6:.0f}" r="6" fill="#d62828" stroke="#fff" stroke-opacity=".5"/></g>')

    for i, (tool, (x, y)) in enumerate(tool_at.items()):
        b += note(x, y, 150, 56, tool, 18, "#1a0b2e", (-3, 2)[i % 2])
    for i, (p, (x, y)) in enumerate(zip(projects, proj_at)):
        b += note(x, y, 200, 66, p["card"], 20, "#3b1f66", (2, -2)[i % 2])
    css = ".str{stroke-dasharray:100;animation:dr 1s ease-out both}@keyframes dr{from{stroke-dashoffset:100}}"
    svg("evidence-board", w, h, b, css, "Evidence board linking tools to projects")


def folder(number, p):
    details = p.get("details") or [p["tagline"], "", " ".join(f"`{tool}`" for tool in p["tools"])]
    if isinstance(details, list):
        details = "\n".join(details)
    if p.get("link"):
        details += f'\n\n🔎 [Visit the scene (repository)]({p["link"]})'
    name = escape(p["name"])
    return f'''<details>
<summary><b>📁 CASE {number:02}: {name}</b> &nbsp;<code>{escape(p["status"])}</code></summary>
<br>
<img src="assets/case-{p["slug"]}.svg" width="100%" alt="{escape(p["name"], {'"': '&quot;'})} case file">

{details}

</details>'''


def load():
    with open("projects.json", encoding="utf-8") as f:
        everything = json.load(f)["projects"]
    projects, seen = [], set()
    for p in everything:
        if not p.get("show", True):
            continue
        missing = [k for k in ("name", "tagline", "status", "tools") if not p.get(k)]
        if missing:
            raise SystemExit(f'projects.json: "{p.get("name", "?")}" is missing {", ".join(missing)}')
        slug = re.sub(r"[^a-z0-9]+", "-", p["name"].lower()).strip("-") or "project"
        if slug in seen:
            raise SystemExit(f'projects.json: "{p["name"]}" is listed twice')
        seen.add(slug)
        p["slug"] = slug
        p.setdefault("color", PALETTE[len(projects) % len(PALETTE)])
        p.setdefault("card", p["name"].upper())
        p.setdefault("readout", [p["tagline"], "Tools: " + ", ".join(p["tools"])])
        p.setdefault("facts", [["SUBJECT", p["tagline"]], ["TOOLS", ", ".join(p["tools"])], ["STATUS", p["status"]]])
        projects.append(p)
    if not projects:
        raise SystemExit("projects.json: at least one project needs to be shown")
    return projects


def main():
    projects = load()
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    if START not in readme or END not in readme:
        raise SystemExit(f"README.md needs the {START} and {END} markers")

    for old in glob.glob("assets/case*.svg"):
        os.remove(old)
    for number, p in enumerate(projects, 1):
        case_file(number, p)
    mainframe(projects)
    evidence_board(projects)

    block = "\n\n".join(folder(n, p) for n, p in enumerate(projects, 1))
    before, rest = readme.split(START, 1)
    after = rest.split(END, 1)[1]
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(f"{before}{START}\n{block}\n{END}{after}")


if __name__ == "__main__":
    main()
