"""Draws assets/contributions.svg from your real GitHub contribution calendar."""
import json, os, urllib.request
from datetime import date

OUT = "assets/contributions.svg"
LEVELS = {"NONE": "#22143a", "FIRST_QUARTILE": "#14603f", "SECOND_QUARTILE": "#1f9b5c",
          "THIRD_QUARTILE": "#2fd477", "FOURTH_QUARTILE": "#8dffbd"}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def stats(days):
    best_run = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best_run = max(best_run, run)
    # A day that is not over yet should not break the current streak.
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days
    current = 0
    for d in reversed(tail):
        if not d["contributionCount"]:
            break
        current += 1
    return current, best_run, max((d["contributionCount"] for d in days), default=0)


def text(x, y, s, size, fill, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def draw(cal):
    weeks = cal["weeks"] if cal else [{"contributionDays": [{"weekday": d} for d in range(7)]}] * 53
    x0, y0, step = 56, 88, 15
    cells, month, last_label = [], None, -3
    for w, week in enumerate(weeks):
        for d in week["contributionDays"]:
            x, y = x0 + w * step, y0 + d["weekday"] * step
            count = d.get("contributionCount", 0)
            fill = LEVELS[d.get("contributionLevel", "NONE")]
            hit = f' class="c hit" style="animation-delay:{w * 8 / len(weeks):.2f}s"' if count else ' class="c"'
            tip = f"<title>{d['date']}: {count} contribution(s)</title>" if "date" in d else ""
            cells.append(f'<g{hit}><rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{fill}">{tip}</rect></g>')
        first = week["contributionDays"][0]
        if "date" in first:
            m = date.fromisoformat(first["date"]).strftime("%b").upper()
            if m != month and w - last_label >= 3:
                cells.append(text(x0 + w * step, 80, m, 11, "#8a7ab8"))
                last_label = w
            month = m

    if cal:
        current, best, peak = stats([d for w in weeks for d in w["contributionDays"]])
        boxes = [("LAST 12 MONTHS", cal["totalContributions"]), ("CURRENT STREAK", current),
                 ("LONGEST STREAK", best), ("BUSIEST DAY", peak)]
    else:
        boxes = [(k, "--") for k in ("LAST 12 MONTHS", "CURRENT STREAK", "LONGEST STREAK", "BUSIEST DAY")]
    panel = ""
    for i, (label, value) in enumerate(boxes):
        x = 24 + i * 216
        panel += (f'<rect x="{x}" y="212" width="204" height="62" fill="#0a0612" stroke="#7b3fe4" stroke-width="2"/>'
                  + text(x + 12, 232, label, 12, "#c9b8ff") + text(x + 12, 262, value, 26, "#ff6a00"))

    sweep = len(weeks) * step
    status = "HOVER A SQUARE FOR DETAILS" if cal else "AWAITING FIRST SCAN"
    days_axis = "".join(text(48, y0 + i * step + 10, n, 10, "#8a7ab8", "end") for i, n in ((1, "MON"), (3, "WED"), (5, "FRI")))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 290" width="900" height="290" role="img" aria-label="Animated radar of GitHub contributions">
<style>text{{font-family:'Courier New',monospace;font-weight:700}}
.c:hover rect{{stroke:#ff6a00;stroke-width:3}}
.hit{{animation:hit 8s linear infinite}}@keyframes hit{{0%{{filter:brightness(2.4)}}8%,100%{{filter:brightness(1)}}}}
.sweep{{animation:sw 8s linear infinite;pointer-events:none}}@keyframes sw{{to{{transform:translateX({sweep}px)}}}}
.blink{{animation:bl 1.4s steps(2,start) infinite}}@keyframes bl{{to{{visibility:hidden}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sweep{{display:none}}}}</style>
<defs><linearGradient id="beam"><stop offset="0" stop-color="#ff6a00" stop-opacity="0"/><stop offset="1" stop-color="#ff6a00" stop-opacity=".45"/></linearGradient></defs>
<rect width="900" height="290" fill="#0f0819"/>
<rect x="2" y="2" width="896" height="286" fill="none" stroke="#ff6a00" stroke-width="2"/>
<rect x="2" y="2" width="896" height="36" fill="#ff6a00"/>
{text(20, 26, "CONTRIBUTION RADAR  //  SYNC SCAN", 17, "#0a0612")}{text(880, 26, status, 13, "#0a0612", "end")}
{days_axis}{"".join(cells)}
<g class="sweep"><rect x="{x0 - 40}" y="84" width="40" height="112" fill="url(#beam)"/><rect x="{x0}" y="84" width="2" height="112" fill="#ff6a00"/></g>
{panel}
<circle class="blink" cx="874" cy="56" r="5" fill="#3dff8a"/>
</svg>'''


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    calendar = fetch(os.environ.get("LOGIN", "sahilpahuja2234-ai"), token) if token else None
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(draw(calendar))
