#!/usr/bin/env python3
"""Build the images for the GitHub profile README.

    python3 build.py

Writes the header, the section rules, one card per project and the telemetry panel into
assets/. All of it is plain SVG with CSS animation, no scripts and no outside fonts, which is
what GitHub allows in an image. Star counts and the contribution trace are read from GitHub
through the `gh` command when this runs, so run it again to refresh them. The eye is the same
shape the Sovereign start-up draws, computed from the same curves.
"""
import json
import os
import re
import subprocess
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
BG, CYAN, DIM, RED, TEXT, MUTED, LINE = "#0a0a0f", "#22d3ee", "#0e7490", "#f04a4a", "#e0e0e8", "#8d8fad", "#20213a"
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
COLS, ROWS, PX = 57, 22, 6


def kind(px, py):
    """Lid, iris, pupil or nothing at a point of the eye."""
    ax, ay = abs(px), abs(py)
    if not (ax < 28 and ay <= 9.6 * (1 - (ax / 28.0) ** 1.55)):
        return ""
    if not (ax < 25.2 and ay <= 7.7 * (1 - (ax / 25.2) ** 1.55)):
        return "lid"
    if (px / 1.35) ** 2 + (py / 6.3) ** 2 <= 1:
        return "pupil"
    return "iris" if 4.4 <= (px * px + py * py) ** 0.5 <= 7.1 else ""


def eye(x0, y0):
    """The eye as runs of pixels, one group per row so the rows can light up in turn."""
    out = []
    for r in range(ROWS):
        runs, c = [], 0
        while c < COLS:
            k = kind(c - (COLS - 1) / 2, r - (ROWS - 1) / 2)
            n = c
            while n < COLS and kind(n - (COLS - 1) / 2, r - (ROWS - 1) / 2) == k:
                n += 1
            if k:
                runs.append(f'<rect class="{k}" x="{x0 + c * PX}" y="{y0 + r * PX}" width="{(n - c) * PX}" height="{PX + 0.7}"/>')
            c = n
        out.append(f'<g class="row" style="animation-delay:{r * 0.045:.3f}s">{"".join(runs)}</g>')
    return "\n".join(out)


def header():
    w, h = 1200, 340
    ex, ey = 70, (h - ROWS * PX) // 2 - 8
    tx = ex + COLS * PX + 70
    lines = [("uplink established.", CYAN, 1.5), ("I make tools I wanted to exist.", TEXT, 2.2), ("I am listening.", CYAN, 3.0)]
    status = "".join(
        f'<text class="say" style="animation-delay:{d}s" x="{tx}" y="{196 + i * 28}" fill="{col}">'
        f'<tspan fill="{DIM}">&gt; </tspan>{t}</text>' for i, (t, col, d) in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="jc denton. I am listening.">
<style>
.row{{opacity:0;animation:on .25s steps(2) forwards}}
.lid,.iris{{fill:{CYAN}}}
.pupil{{fill:{DIM};animation:wake .5s 1.1s steps(3) forwards}}
.blink{{transform-origin:{ex + COLS * PX / 2}px {ey + ROWS * PX / 2}px;animation:blink 9s 5s infinite}}
.name{{font:600 54px {MONO};letter-spacing:.2em;fill:{CYAN};opacity:0;animation:on .4s 1.2s forwards}}
.say{{font:17px {MONO};opacity:0;animation:on .3s forwards}}
.tag{{font:12px {MONO};letter-spacing:.2em;fill:{MUTED}}}
.cur{{fill:{CYAN};opacity:0;animation:on .1s 3.4s forwards,cur 1.1s 3.4s steps(1) infinite}}
@keyframes on{{to{{opacity:1}}}}
@keyframes wake{{to{{fill:{RED}}}}}
@keyframes blink{{0%,96%,100%{{transform:scaleY(1)}}98%{{transform:scaleY(.08)}}}}
@keyframes cur{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.row,.name,.say,.cur{{animation:none;opacity:1}}.pupil{{animation:none;fill:{RED}}}.blink{{animation:none}}}}
</style>
<defs>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#0891b2" opacity=".05"/></pattern>
<radialGradient id="glow" cx="22%" cy="50%" r="55%"><stop offset="0" stop-color="{CYAN}" stop-opacity=".13"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#glow)"/><rect width="{w}" height="{h}" fill="url(#scan)"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{LINE}"/>
<path d="M1 22V1h21M{w - 1} {h - 22}v21h-21" fill="none" stroke="{DIM}" stroke-width="2"/>
<text class="tag" x="28" y="34">// PROFILE</text><text class="tag" x="{w - 28}" y="34" text-anchor="end">STATUS NOMINAL</text>
<g class="blink">
{eye(ex, ey)}
</g>
<text class="name" x="{tx}" y="140">JC DENTON</text>
{status}
<rect class="cur" x="{tx + 178}" y="{196 + (len(lines) - 1) * 28 - 15}" width="10" height="18"/>
</svg>
'''


def rule(label):
    w, h = 1200, 34
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">
<rect width="{w}" height="{h}" fill="{BG}"/>
<text x="16" y="22" style="font:600 13px {MONO};letter-spacing:.2em" fill="{CYAN}"><tspan fill="{DIM}">// </tspan>{label.upper()}</text>
<path d="M{len(label) * 11 + 70} 17H{w - 16}" stroke="{LINE}"/><rect x="{w - 20}" y="13" width="8" height="8" fill="{DIM}"/>
</svg>
'''


USER = "jcdentonintheflesh"
AMBER, GREEN, SLATE = "#fbbf24", "#34d399", "#5f6185"
# name, status, two lines of description. Stars and language come from GitHub.
PROJECTS = [
    ("sarif", "NOMINAL", "finds award flights and counts", "your visa days. runs locally."),
    ("sovereign", "CLASSIFIED", "tells you which claude code session", "is waiting on you. not out yet."),
    ("claude-cage", "NOMINAL", "claude code in a container, behind a", "network allowlist. its own login."),
    ("versalife", "CLASSIFIED", "the finance system I run my own", "money on. next.js, postgres."),
    ("sigil", "NOMINAL", "markdown reader for mac.", "native swift, six themes."),
    ("return-to-dim", "NOMINAL", "brings the dim theme back to x.", "one css file."),
]
STATE = {"NOMINAL": CYAN, "DORMANT": SLATE, "CLASSIFIED": "#a78bfa"}


def gh(*args):
    return json.loads(subprocess.run(["gh"] + list(args), capture_output=True, text=True, check=True).stdout)


def frame(w, h, label, right=""):
    return f'''<rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#scan)"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{LINE}"/>
<path d="M1 18V1h17M{w - 1} {h - 18}v17h-17" fill="none" stroke="{DIM}" stroke-width="2"/>
<text x="20" y="28" style="font:11px {MONO};letter-spacing:.2em" fill="{MUTED}">// {label}</text>
<text x="{w - 20}" y="28" text-anchor="end" style="font:11px {MONO};letter-spacing:.2em" fill="{MUTED}">{right}</text>'''


SCAN = '<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#0891b2" opacity=".05"/></pattern></defs>'


def card(name, status, line1, line2, stars, lang):
    w, h, col = 590, 190, STATE[status]
    size = 30 if len(name) <= 14 else 22
    star = "" if not stars else (
        f'<rect x="{w - 112}" y="52" width="92" height="34" fill="none" stroke="{LINE}"/>'
        f'<path d="M{w - 94} 61l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z" fill="{AMBER}"/>'
        f'<text x="{w - 32}" y="76" text-anchor="end" style="font:600 18px {MONO}" fill="{TEXT}">{stars}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(name)}: {escape(line1 + " " + line2)}">
<style>.led{{animation:led 2.4s ease-in-out infinite}}@keyframes led{{50%{{opacity:.35}}}}@media (prefers-reduced-motion:reduce){{.led{{animation:none}}}}</style>
{SCAN}{frame(w, h, "PROJECT", escape(lang or ""))}
<text x="20" y="80" style="font:600 {size}px {MONO};letter-spacing:.04em" fill="{CYAN if status != "DORMANT" else TEXT}">{escape(name)}</text>
{star}
<text x="20" y="116" style="font:15px {MONO}" fill="{TEXT}">{escape(line1)}</text>
<text x="20" y="138" style="font:15px {MONO}" fill="{TEXT}">{escape(line2)}</text>
<rect class="{"led" if status == "NOMINAL" else ""}" x="20" y="158" width="9" height="9" fill="{col}"/>
<text x="38" y="167" style="font:600 11px {MONO};letter-spacing:.2em" fill="{col}">{status}</text>
</svg>
'''


def button(tag, label, solid):
    """A link button: a small tag on the left, the label on the right."""
    tw, lw, h = len(tag) * 9 + 26, len(label) * 9.6 + 34, 34
    w = int(tw + lw)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(tag + " " + label)}">
<rect width="{w}" height="{h}" fill="{BG}"/><rect x="{tw}" width="{w - tw}" height="{h}" fill="{CYAN if solid else BG}"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{CYAN if solid else DIM}"/>
<text x="{tw / 2}" y="22" text-anchor="middle" style="font:600 12px {MONO};letter-spacing:.14em" fill="{CYAN}">{escape(tag)}</text>
<text x="{tw + (w - tw) / 2}" y="22" text-anchor="middle" style="font:600 12px {MONO};letter-spacing:.14em" fill="{BG if solid else TEXT}">{escape(label)}</text>
</svg>
'''


def telemetry(days, repos, stars):
    """The year as a signal trace: one bar per week, and four readouts beside it."""
    w, h = 1200, 300
    weeks = [sum(c for _, c in days[i:i + 7]) for i in range(0, len(days), 7)]
    total, active, best = sum(c for _, c in days), sum(1 for _, c in days if c), max(days, key=lambda d: d[1])
    x0, y0, gw, gh_ = 470, 70, 690, 170
    top = max(weeks) or 1
    step = gw / len(weeks)
    bars = "".join(
        f'<rect class="bar" style="animation-delay:{i * 0.018:.2f}s" x="{x0 + i * step + 1:.1f}" y="{y0 + gh_ - max(2, v / top * gh_):.1f}" '
        f'width="{step - 3:.1f}" height="{max(2, v / top * gh_):.1f}" fill="{CYAN if v else LINE}" opacity="{0.35 + 0.65 * v / top if v else 1:.2f}"/>'
        for i, v in enumerate(weeks))
    months, seen = "", None
    for i in range(0, len(days), 7):
        m = days[i][0][5:7]
        if m != seen:
            seen = m
            if i < 21 and days[min(len(days) - 1, i + 21)][0][5:7] != m:
                continue                           # a sliver of a month at the left edge gets no label
            months += f'<text x="{x0 + i / 7 * step:.1f}" y="{y0 + gh_ + 20}" style="font:10px {MONO};letter-spacing:.1em" fill="{MUTED}">{["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"][int(m) - 1]}</text>'
    tiles = [("CONTRIBUTIONS", total, "last 12 months"), ("ACTIVE DAYS", active, "days with a commit"),
             ("BEST DAY", best[1], best[0]), ("STARS", stars, f"across {repos} public repos")]
    cells = "".join(
        f'<rect x="{30 + (i % 2) * 205}" y="{56 + (i // 2) * 108}" width="190" height="94" fill="#0e0e16" stroke="{LINE}"/>'
        f'<text x="{44 + (i % 2) * 205}" y="{78 + (i // 2) * 108}" style="font:10px {MONO};letter-spacing:.16em" fill="{MUTED}">{k}</text>'
        f'<text x="{44 + (i % 2) * 205}" y="{116 + (i // 2) * 108}" style="font:600 30px {MONO}" fill="{CYAN}">{v}</text>'
        f'<text x="{44 + (i % 2) * 205}" y="{137 + (i // 2) * 108}" style="font:10px {MONO}" fill="{SLATE}">{n}</text>'
        for i, (k, v, n) in enumerate(tiles))
    grid = "".join(f'<path d="M{x0} {y0 + gh_ * k / 4:.0f}H{x0 + gw}" stroke="{LINE}" stroke-dasharray="2 5"/>' for k in range(5))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{total} contributions in the last 12 months on {active} days">
<style>.bar{{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:up .5s ease-out forwards}}@keyframes up{{to{{transform:scaleY(1)}}}}@media (prefers-reduced-motion:reduce){{.bar{{animation:none;transform:none}}}}</style>
{SCAN}{frame(w, h, "TELEMETRY", "COMMITS PER WEEK")}
{cells}{grid}{bars}{months}
</svg>
'''


def claude_card(stats):
    """Claude Code usage, from the totals Claude Code keeps on this machine. Counts only:
    no project names, no prompts, no cost."""
    import datetime as dt
    w, h = 1200, 426
    days = {d["date"]: d["messageCount"] for d in stats["dailyActivity"]}
    kinds = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
    by_model = sorted(((m.replace("claude-", "").split("-2025")[0], sum(u.get(k, 0) for k in kinds))
                       for m, u in stats["modelUsage"].items()), key=lambda x: -x[1])
    tokens = sum(n for _, n in by_model)
    tools = sum(d.get("toolCallCount", 0) for d in stats["dailyActivity"])
    hours = stats.get("hourCounts", {})
    peak = int(max(hours, key=lambda k: hours[k])) if hours else 0
    longest = round(stats.get("longestSession", {}).get("duration", 0) / 86400000)
    short = lambda n: f"{n / 1e9:.1f}B" if n >= 1e9 else f"{n / 1e6:.0f}M" if n >= 1e6 else f"{n / 1e3:.1f}k" if n >= 1e4 else f"{n:,}"
    tiles = [("MESSAGES", short(stats["totalMessages"])), ("TOKENS", short(tokens)), ("TOOL CALLS", short(tools)),
             ("ACTIVE DAYS", str(len(days))), ("LONGEST SESSION", f"{longest} days"), ("PEAK HOUR", f"{peak % 12 or 12} {'AM' if peak < 12 else 'PM'}"),
             ("TOP MODEL", by_model[0][0]), ("SINCE", dt.date.fromisoformat(stats["firstSessionDate"][:10]).strftime("%b %Y").upper())]
    tw, th, gap = 128, 86, 10
    cells = "".join(
        f'<g class="tile" style="animation-delay:{i * 0.07:.2f}s">'
        f'<rect x="{30 + (i % 4) * (tw + gap)}" y="{56 + (i // 4) * (th + gap)}" width="{tw}" height="{th}" fill="#0e0e16" stroke="{LINE}"/>'
        f'<rect x="{30 + (i % 4) * (tw + gap)}" y="{56 + (i // 4) * (th + gap)}" width="3" height="{th}" fill="{CYAN}" opacity=".7"/>'
        f'<text x="{44 + (i % 4) * (tw + gap)}" y="{78 + (i // 4) * (th + gap)}" style="font:9.5px {MONO};letter-spacing:.14em" fill="{MUTED}">{k}</text>'
        f'<text x="{44 + (i % 4) * (tw + gap)}" y="{118 + (i // 4) * (th + gap)}" style="font:600 {26 if len(v) <= 5 else 20 if len(v) <= 8 else 15}px {MONO}" fill="{CYAN}">{v}</text></g>'
        for i, (k, v) in enumerate(tiles))
    # Activity: one square per day, a column per week. Squares light up in a sweep from the left.
    end = dt.date.fromisoformat(stats["lastComputedDate"])
    start = dt.date.fromisoformat(stats["firstSessionDate"][:10])
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks = (end - start).days // 7 + 1
    x0, y0 = 610, 82
    sz = min(15, (w - x0 - 34) / weeks - 3)
    top = max(days.values())
    grid, months, seen = "", "", None
    for i in range((end - start).days + 1):
        day = start + dt.timedelta(days=i)
        n = days.get(day.isoformat(), 0)
        x, y = x0 + (i // 7) * (sz + 3), y0 + (i % 7) * (sz + 3)
        if n:
            grid += f'<rect class="sq" style="animation-delay:{0.4 + (i // 7) * 0.035:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{CYAN}" fill-opacity="{0.3 + 0.7 * min(1, (n / top) ** 0.4):.2f}"/>'
        else:
            grid += f'<rect x="{x:.1f}" y="{y:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{LINE}"/>'
        if i % 7 == 0 and day.month != seen and (day.day <= 7 or seen is None):
            seen = day.month
            months += f'<text x="{x:.1f}" y="{y0 + 7 * (sz + 3) + 14:.1f}" style="font:9.5px {MONO};letter-spacing:.1em" fill="{MUTED}">{day.strftime("%b").upper()}</text>'
    # Models: where the tokens went, as bars that grow in.
    by, bx, bw = 262, 30, w - 60
    rows = ""
    for i, (name, n) in enumerate(by_model[:5]):
        y = by + 26 + i * 27
        width = max(3, (bw - 330) * n / by_model[0][1])
        rows += (f'<text x="{bx}" y="{y + 11}" style="font:12px {MONO}" fill="{TEXT}">{name}</text>'
                 f'<rect x="{bx + 150}" y="{y}" width="{bw - 330}" height="14" fill="{LINE}" opacity=".6"/>'
                 f'<rect class="bar" style="animation-delay:{0.8 + i * 0.12:.2f}s" x="{bx + 150}" y="{y}" width="{width:.1f}" height="14" fill="{CYAN}" opacity="{1 - i * 0.14:.2f}"/>'
                 f'<text x="{bx + bw}" y="{y + 11}" text-anchor="end" style="font:12px {MONO}" fill="{MUTED}">{short(n)} tokens</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Claude Code: {stats["totalMessages"]} messages and {short(tokens)} tokens on {len(days)} active days">
<style>
.tile{{opacity:0;animation:in .35s ease-out forwards}}
.sq{{opacity:0;animation:in .3s steps(2) forwards}}
.bar{{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow .7s cubic-bezier(.2,.7,.2,1) forwards}}
.sweep{{animation:sweep 7s 2.5s linear infinite;opacity:0}}
@keyframes in{{to{{opacity:1}}}}@keyframes grow{{to{{transform:scaleX(1)}}}}
@keyframes sweep{{0%{{transform:translateX(0);opacity:0}}5%{{opacity:.5}}45%{{opacity:.5}}50%,100%{{transform:translateX({w - x0 - 40}px);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.tile,.sq{{animation:none;opacity:1}}.bar{{animation:none;transform:none}}.sweep{{animation:none}}}}
</style>
{SCAN}{frame(w, h, "CLAUDE CODE", "COUNTED TO " + end.strftime("%d %b %Y").upper())}
{cells}
<text x="{x0}" y="{y0 - 14}" style="font:9.5px {MONO};letter-spacing:.16em" fill="{MUTED}">ACTIVITY, ONE SQUARE A DAY</text>
{grid}{months}
<rect class="sweep" x="{x0}" y="{y0 - 4}" width="2" height="{7 * (sz + 3) + 4:.0f}" fill="{CYAN}"/>
<path d="M{bx} {by}H{w - 30}" stroke="{LINE}"/>
<text x="{bx}" y="{by + 16}" style="font:9.5px {MONO};letter-spacing:.16em" fill="{MUTED}">TOKENS BY MODEL</text>
{rows}
</svg>
'''


def main():
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    out = {"header.svg": header(), "rule-open.svg": rule("projects"), "rule-closed.svg": rule("not public"), "rule-comms.svg": rule("comms"),
           "rule-telemetry.svg": rule("telemetry"), "btn-x.svg": button("X", "@VXDENTON", True),
           "btn-site.svg": button("//", "PORTFOLIO", False), "btn-tg.svg": button("TG", "VXDENTON", False)}
    public = {r["name"]: r for r in gh("repo", "list", USER, "--visibility", "public", "--limit", "100", "--json", "name,stargazerCount,primaryLanguage") if r["name"] != USER}
    for name, status, l1, l2 in PROJECTS:
        r = public.get(name)
        out[f"card-{name}.svg"] = card(name, status, l1, l2, r["stargazerCount"] if r else None,
                                       ((r or {}).get("primaryLanguage") or {}).get("name", "") if r else "PRIVATE")
    cal = gh("api", "graphql", "-f", "query={ user(login: \"%s\") { contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }" % USER)
    days = [(d["date"], d["contributionCount"]) for wk in cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    stats_file = os.path.expanduser("~/.claude/stats-cache.json")
    if os.path.exists(stats_file):                 # Claude Code writes this when you run /stats
        with open(stats_file, encoding="utf-8") as f:
            out["usage.svg"] = claude_card(json.load(f))
        out["rule-claude.svg"] = rule("claude code")
    out["telemetry.svg"] = telemetry(days, len(public), sum(r["stargazerCount"] for r in public.values()))
    for name, svg in list(out.items()):
        # A second copy with no backdrop, for GitHub's dark themes: the default one is near
        # black and "dimmed" is grey, and a fixed black panel only suits the first. The solid
        # copy is shown on the light theme, where it reads as a dark screen on the page.
        clear = re.sub(r'(<rect (?:x="[^"]*" )?width="[^"]*" height="[^"]*") fill="%s"/>' % BG, r'\1 fill="none"/>', svg)
        out[name.replace(".svg", "-clear.svg")] = clear.replace('fill="#0e0e16"', 'fill="#8d8fad" fill-opacity=".07"')
    for name, svg in out.items():
        with open(os.path.join(HERE, "assets", name), "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"wrote {len(out)} images")


if __name__ == "__main__":
    main()
