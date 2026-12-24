#!/usr/bin/env python3
"""Builds the animated SVGs used by the profile README. Standard library only.

    python3 scripts/build.py            # everything
    python3 scripts/build.py --pulse    # only the contribution chart (daily Action)

SVGs shown through <img> cannot run scripts or load remote files, so all motion
is SMIL/CSS and the fonts are embedded.
"""
import base64
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
LOGIN = "visionEye0"
W = 880

THEMES = {
    "light": dict(canvas="#f6f6f3", card="#ffffff", ink="#141414", muted="#6b6b66",
                  line="#d6d6cf", grid="#e9e9e3", bar="#141414", good="#0b8457", bad="#d92d20"),
    "dark": dict(canvas="#0f0f0e", card="#191917", ink="#f4f4ef", muted="#a3a39b",
                 line="#3a3a35", grid="#1b1b19", bar="#f4f4ef", good="#34d399", bad="#ff6b5e"),
}
SIGNAL = "#f2600c"

STOPS = [
    ("2021", "BCA", "Bachelor of Computer Applications", "Bangalore University · 2021", "#8a8a84",
     ["Computer science fundamentals."]),
    ("2022", "DCKAP", "Frontend Developer → Penetration Tester", "Mar 2022 – Sep 2023", "#2563eb",
     ["Built headless Next.js storefronts for US clients.",
      "Found a critical stored XSS in the flagship product."]),
    ("2024", "Jardyan", "Lead Full-Stack Engineer", "Jan 2024 – Aug 2025", "#0e9f6e",
     ["Built a journal publishing platform from scratch:",
      "editor, payments, admin dashboard, deployment."]),
    ("2025", "Potafo", "Full-Stack Developer", "Nov 2025 – Nov 2026", "#f2600c",
     ["Split a Django monolith into FastAPI microservices.",
      "Moved maps to OpenStreetMap: 60% lower licence fees."]),
    ("2026", "ActionLabs", "Senior Software Engineer", "Dec 2026 – now", "#8b5cf6",
     ["Building software for US clients."]),
]

STACK = [
    [("Python", "#3776ab"), ("FastAPI", "#009688"), ("Django", "#0c7a4b"), ("Node.js", "#5fa04e"),
     ("TypeScript", "#3178c6"), ("JavaScript", "#e8c500"), ("Flask", "#8a8a84"), ("GraphQL", "#e10098"),
     ("MySQL", "#4479a1")],
    [("React", "#22b8dd"), ("Next.js", "#8a8a84"), ("React Native", "#22b8dd"), ("MapLibre GL", "#295daa"),
     ("OpenStreetMap", "#7ebc6f"), ("Nginx", "#009639"), ("Linux", "#d9a400"),
     ("GitHub Actions", "#2088ff"), ("Pen testing", "#d92d20")],
]


def font(name):
    data = (ROOT / "scripts" / "fonts" / f"{name}.woff2").read_bytes()
    return "data:font/woff2;base64," + base64.b64encode(data).decode()


def svg(height, t, title, body, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{escape(title, True)}">
<title>{escape(title)}</title>
<style>
@font-face{{font-family:D;src:url({font('display')}) format('woff2')}}
@font-face{{font-family:M;src:url({font('mono')}) format('woff2')}}
.d{{font-family:D,system-ui,sans-serif;font-weight:800;fill:{t['ink']}}}
.m{{font-family:M,ui-monospace,Menlo,Consolas,monospace;font-weight:500;fill:{t['ink']}}}
.mu{{fill:{t['muted']}}}
{extra_css}
@media (prefers-reduced-motion:reduce){{.mv{{display:none}}.an{{animation:none!important}}}}
</style>
<defs>
<pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{t['grid']}"/></pattern>
<clipPath id="r"><rect width="{W}" height="{height}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#r)">
<rect width="{W}" height="{height}" fill="{t['canvas']}"/><rect width="{W}" height="{height}" fill="url(#g)"/>
{body}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="20" fill="none" stroke="{t['line']}"/>
</svg>
"""


def window(spans, total, attr="opacity", on="1", off="0", fade=0.25):
    """<animate> that switches an attribute on during each (start, end) second span."""
    pts = [(0.0, off)]
    for a, b in spans:
        a0, b0 = max(a, 0.001), min(b, total - 0.001)
        pts += [(a0, off), (min(a0 + fade, b0), on), (max(b0 - fade, a0 + fade), on), (b0, off)]
    pts.append((total, off))
    times = ";".join(f"{p / total:.4f}" for p, _ in pts)
    vals = ";".join(v for _, v in pts)
    return (f'<animate attributeName="{attr}" dur="{total}s" repeatCount="indefinite" '
            f'keyTimes="{times}" values="{vals}"/>')


# ---------------------------------------------------------------- hero

def hero(t):
    total = 14
    size, cw = 24, 24 * 0.6
    phrases = ["products people use.", "APIs that survive retries.", "software that is hard to break."]
    each = total / len(phrases)
    typed = ""
    for i, p in enumerate(phrases):
        full = len(p) * cw + 2
        kt, vals = [0.0], [0.0]
        start = i * each
        for n in range(1, len(p) + 1):
            kt.append((start + 0.15 + n * 0.055) / total)
            vals.append(n * cw + 1)
        end = start + each - 0.12
        kt.append(end / total)
        vals.append(0.0)
        anim = (f'dur="{total}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="{";".join(f"{k:.4f}" for k in kt)}"')
        v = ";".join(f"{x:.1f}" for x in vals)
        cx = ";".join(f"{160 + x:.1f}" for x in vals)
        # The first phrase is the static fallback when animation is unsupported.
        base = full if i == 0 else 0
        typed += (f'<clipPath id="t{i}"><rect x="160" y="150" height="40" width="{base:.1f}">'
                  f'<animate attributeName="width" values="{v}" {anim}/></rect></clipPath>'
                  f'<g clip-path="url(#t{i})"><text x="160" y="178" class="m" font-size="{size}">{p}</text>'
                  f'<rect x="160" y="186" width="{full:.0f}" height="3" fill="{SIGNAL}"/></g>'
                  f'<g class="mv" opacity="0">{window([(start, start + each)], total, fade=0.01)}'
                  f'<rect x="160" y="156" width="3" height="28" fill="{SIGNAL}">'
                  f'<animate attributeName="x" values="{cx}" {anim}/></rect></g>')

    ys = {"orders": 272, "payments": 342, "delivery": 412}

    def box(x, y, w, label, stroke=t["line"]):
        return (f'<rect x="{x}" y="{y - 22}" width="{w}" height="44" rx="11" fill="{t["card"]}" stroke="{stroke}" stroke-width="1.5"/>'
                f'<text x="{x + w / 2}" y="{y + 6}" class="m" font-size="17" text-anchor="middle">{label}</text>')

    def route(svc, stop="db"):
        y = ys[svc]
        p = f"M92 342H350C410 342 410 {y} 470 {y}"
        if stop == "db":
            p += f"H590C660 {y} 660 342 740 342"
        return p

    wires = "".join(f'<path d="{route(s)}" fill="none" stroke="{t["line"]}" stroke-width="2"/>' for s in ys)

    def packet(path, start, dur, colour, label="", bounce=False):
        a, b = start / total, (start + dur) / total
        if bounce:
            mid = (start + dur * 0.45) / total
            kp, kt = "0;0;1;0.35;0.35", f"0;{a:.4f};{mid:.4f};{b:.4f};1"
        else:
            kp, kt = "0;0;1;1", f"0;{a:.4f};{b:.4f};1"
        tag = ""
        if label:
            w = len(label) * 9 + 18
            tag = (f'<rect x="{-w / 2}" y="-54" width="{w}" height="26" rx="8" fill="{colour}"/>'
                   f'<text y="-36" class="m" font-size="15" text-anchor="middle" style="fill:#fff">{escape(label)}</text>')
        return (f'<g class="mv" opacity="0">{window([(start, start + dur)], total, fade=0.15)}'
                f'<animateMotion dur="{total}s" repeatCount="indefinite" calcMode="linear" '
                f'keyPoints="{kp}" keyTimes="{kt}" path="{path}"/>'
                f'<circle r="13" fill="{colour}" opacity=".2"/><circle r="7" fill="{colour}"/>{tag}</g>')

    blue, green, red = "#2563eb", "#0b8457", "#d92d20"
    packets = (
        packet(route("orders"), 0.3, 2.8, blue, "order")
        + packet(route("payments"), 2.9, 2.8, green, "evt_42")
        + packet(route("payments", "svc"), 6.0, 1.7, "#9a5b00", "evt_42")
        + packet("M92 342H212", 9.0, 1.9, red, "<script>", bounce=True)
        + packet(route("delivery"), 11.0, 2.7, blue, "track")
        + "".join(packet(route(s), st, 2.4, t["muted"]) for s, st in
                  (("delivery", 1.4), ("orders", 4.3), ("delivery", 7.0), ("orders", 8.3), ("payments", 10.4)))
    )

    log = [
        ((0.3, 2.9), "200", "order created", t["good"]),
        ((2.9, 6.0), "200", "webhook evt_42 processed once", t["good"]),
        ((6.0, 9.0), "200", "evt_42 seen before, safely ignored", SIGNAL),
        ((9.0, 11.0), "403", "script injection blocked at the gateway", t["bad"]),
        ((11.0, 14.0), "200", "delivery update streamed", t["good"]),
    ]
    logs = "".join(
        f'<g opacity="{1 if i == 1 else 0}">{window([span], total, fade=0.15)}'
        f'<text x="64" y="479" class="m" font-size="17"><tspan style="fill:{c}">{code}</tspan>'
        f'<tspan dx="12">{escape(msg)}</tspan></text></g>'
        for i, (span, code, msg, c) in enumerate(log))

    flash = lambda span, x, y, w, c: (
        f'<rect x="{x - 5}" y="{y - 27}" width="{w + 10}" height="54" rx="15" fill="none" stroke="{c}" '
        f'stroke-width="3" opacity="0" class="mv">{window([span], total, fade=0.2)}</rect>')

    body = f"""
<text x="42" y="112" class="d" font-size="80" letter-spacing="-2.5">Pranav Krishna</text>
<text x="44" y="178" class="m mu" font-size="{size}">I build</text>
{typed}
<g transform="translate(776 92)"><g class="an st"><rect x="-46" y="-46" width="92" height="92" rx="20" fill="{SIGNAL}"/>
<text y="4" text-anchor="middle" class="d" font-size="40" style="fill:#fff">PK</text>
<text y="27" text-anchor="middle" class="m" font-size="11" letter-spacing=".8" style="fill:#fff">SINCE 2022</text></g></g>
{wires}
<circle cx="76" cy="342" r="17" fill="{t['card']}" stroke="{t['line']}" stroke-width="1.5"/><circle cx="76" cy="342" r="6" fill="{SIGNAL}"/>
<text x="76" y="384" class="m mu" font-size="15" text-anchor="middle">internet</text>
{packets}
{box(212, 342, 118, "gateway")}
{box(470, ys["orders"], 120, "orders")}{box(470, ys["payments"], 120, "payments")}{box(470, ys["delivery"], 120, "delivery")}
<path d="M740 326v36c0 7 16 12 37 12s37-5 37-12v-36" fill="{t['card']}" stroke="{t['line']}" stroke-width="1.5"/>
<ellipse cx="777" cy="326" rx="37" ry="12" fill="{t['card']}" stroke="{t['line']}" stroke-width="1.5"/>
<text x="777" y="361" class="m" font-size="16" text-anchor="middle">db</text>
{flash((7.5, 8.9), 470, 342, 120, SIGNAL)}{flash((9.75, 11.0), 212, 342, 118, t['bad'])}
<rect x="42" y="452" width="796" height="42" rx="12" fill="{t['card']}" stroke="{t['line']}"/>
{logs}
"""
    css = (".st{animation:w 7s ease-in-out infinite}"
           "@keyframes w{0%,100%{transform:rotate(8deg)}50%{transform:rotate(-5deg) scale(1.05)}}")
    title = ("Pranav Krishna. Animated diagram: requests flow through a gateway and services to a database, "
             "a duplicate webhook is ignored and a script injection is blocked.")
    return svg(516, t, title, body, css)


# ---------------------------------------------------------------- career line

def career(t):
    seg, n = 4.0, len(STOPS)
    total = seg * n
    xs = [92 + i * 174 for i in range(n)]
    y = 112
    kt, pos = [0.0], [xs[0]]
    for i in range(1, n):
        kt += [(i * seg - 0.9) / total, i * seg / total]
        pos += [xs[i - 1], xs[i]]
    kt.append(1.0)
    pos.append(xs[-1])
    times = ";".join(f"{k:.4f}" for k in kt)
    ease = ";".join(["0 0 1 1" if i % 2 == 0 else ".5 0 .2 1" for i in range(len(kt) - 1)])
    spline = f'dur="{total}s" repeatCount="indefinite" calcMode="spline" keySplines="{ease}" keyTimes="{times}"'

    stops = cards = ""
    for i, (year, name, role, when, c, facts) in enumerate(STOPS):
        x, span = xs[i], (i * seg, (i + 1) * seg)
        last = i == n - 1
        stops += (f'<circle cx="{x}" cy="{y}" r="9" fill="{t["canvas"]}" stroke="{c}" stroke-width="4"/>'
                  f'<circle cx="{x}" cy="{y}" r="16" fill="none" stroke="{c}" stroke-width="2" opacity="0" class="mv">{window([span], total)}</circle>'
                  f'<text x="{x}" y="{y + 40}" class="m" font-size="17" text-anchor="middle">{name}</text>'
                  f'<text x="{x}" y="{y + 61}" class="m mu" font-size="15" text-anchor="middle">{year}</text>')
        lines = "".join(f'<text x="72" y="{294 + j * 26}" class="m mu" font-size="17">{escape(f)}</text>'
                        for j, f in enumerate(facts))
        cards += (f'<g opacity="{1 if last else 0}">{window([span], total)}'
                  f'<rect x="42" y="198" width="6" height="140" rx="3" fill="{c}"/>'
                  f'<text x="72" y="256" class="d" font-size="28" letter-spacing="-.5">{escape(role)}</text>'
                  f'<text x="72" y="222" class="m" font-size="16" style="fill:{c}">{escape(name)} · {escape(when)}</text>{lines}</g>')

    bus = f"""<g class="mv"><animateTransform attributeName="transform" type="translate" values="{';'.join(f'{p} {y}' for p in pos)}" {spline}/>
<g class="an bob"><rect x="-37" y="-55" width="74" height="34" rx="9" fill="{SIGNAL}"/>
<g fill="{t['canvas']}"><rect x="-29" y="-48" width="13" height="12" rx="3"/><rect x="-12" y="-48" width="13" height="12" rx="3"/><rect x="5" y="-48" width="13" height="12" rx="3"/><rect x="22" y="-48" width="11" height="17" rx="3"/></g></g>
<g fill="{t['ink']}"><circle cx="-19" cy="-20" r="6"/><circle cx="19" cy="-20" r="6"/></g></g>"""
    body = f"""
<path d="M0 {y}H{W}" stroke="{t['line']}" stroke-width="5"/>
<rect y="{y - 2.5}" height="5" width="{xs[-1]}" fill="{t['ink']}"><animate attributeName="width" values="{';'.join(map(str, pos))}" {spline}/></rect>
{stops}{bus}{cards}
"""
    css = ".bob{animation:b .7s ease-in-out infinite}@keyframes b{50%{transform:translateY(-1.5px)}}"
    title = "Career line: " + "; ".join(f"{s[1]}, {s[2]}, {s[3]}" for s in STOPS)
    return svg(364, t, title, body, css)


# ---------------------------------------------------------------- stack

def stack(t):
    rows, css = "", ""
    for r, items in enumerate(STACK):
        x, pills = 0, ""
        for name, c in items:
            w = len(name) * 10.8 + 50
            pills += (f'<g transform="translate({x:.1f} 0)"><rect width="{w:.1f}" height="44" rx="22" fill="{t["card"]}" stroke="{t["line"]}"/>'
                      f'<circle cx="22" cy="22" r="6" fill="{c}"/><text x="37" y="28.5" class="m" font-size="18">{name}</text></g>')
            x += w + 12
        a, b = (0, -x) if r == 0 else (-x, 0)
        css += (f".r{r}{{animation:s{r} {x / 34:.0f}s linear infinite}}"
                f"@keyframes s{r}{{from{{transform:translateX({a:.1f}px)}}to{{transform:translateX({b:.1f}px)}}}}")
        rows += (f'<g transform="translate(20 {24 + r * 58})"><g class="an r{r}">{pills}'
                 f'<g transform="translate({x:.1f} 0)">{pills}</g></g></g>')
    fade = (f'<defs><linearGradient id="f"><stop stop-color="{t["canvas"]}"/><stop offset=".08" stop-color="{t["canvas"]}" stop-opacity="0"/>'
            f'<stop offset=".92" stop-color="{t["canvas"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["canvas"]}"/></linearGradient></defs>'
            f'<rect width="{W}" height="150" fill="url(#f)"/>')
    return svg(150, t, "Stack: " + ", ".join(n for row in STACK for n, _ in row), rows + fade, css)


# ---------------------------------------------------------------- live contribution pulse

def fetch():
    query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{date contributionCount}}}}}}' % LOGIN)
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                     {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    else:
        data = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"]))
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def pulse(t, cal):
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    active = sum(d["contributionCount"] > 0 for w in cal["weeks"] for d in w["contributionDays"])
    today = dt.date.fromisoformat(cal["weeks"][-1]["contributionDays"][-1]["date"])
    step, base, top = 796 / len(weeks), 214, max(weeks) or 1
    bars = ""
    for i, v in enumerate(weeks):
        h = 4 if v == 0 else 8 + v / top * 96
        c = SIGNAL if i == len(weeks) - 1 else t["line"] if v == 0 else t["bar"]
        bars += (f'<rect class="an b" style="animation-delay:{i * 0.06:.2f}s" x="{42 + i * step:.1f}" y="{base - h:.1f}" '
                 f'width="{step - 5:.1f}" height="{h:.1f}" rx="3" fill="{c}"/>')
    body = f"""
<text x="42" y="80" class="d" font-size="54" letter-spacing="-1.5">{cal['totalContributions']}</text>
<text x="{42 + len(str(cal['totalContributions'])) * 32 + 16}" y="58" class="m" font-size="17">contributions in the last year</text>
<text x="{42 + len(str(cal['totalContributions'])) * 32 + 16}" y="80" class="m mu" font-size="17">across {active} active days</text>
<text x="838" y="58" class="m mu" font-size="15" text-anchor="end">redrawn daily</text>
<text x="838" y="80" class="m" font-size="15" text-anchor="end">{today.day} {today:%b %Y}</text>
{bars}
"""
    css = (".b{transform-box:fill-box;transform-origin:50% 100%;animation:p 4.2s ease-in-out infinite}"
           "@keyframes p{0%,30%,100%{transform:scaleY(1);opacity:1}12%{transform:scaleY(1.18);opacity:.55}}")
    return svg(238, t, f"{cal['totalContributions']} GitHub contributions in the last year across {active} active days", body, css)


# ---------------------------------------------------------------- link buttons

def button(label, primary):
    w = len(label) * 10.2 + 44
    fill, ink = (SIGNAL, "#fff") if primary else ("#141414", "#fff")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="44" viewBox="0 0 {w:.0f} 44" role="img" aria-label="{label}">'
            f'<style>@font-face{{font-family:M;src:url({font("mono")}) format("woff2")}}</style>'
            f'<rect x=".5" y=".5" width="{w - 1:.0f}" height="43" rx="21.5" fill="{fill}" stroke="#fff" stroke-opacity=".25"/>'
            f'<text x="50%" y="28" text-anchor="middle" font-family="M,ui-monospace,monospace" font-weight="500" font-size="17" fill="{ink}">{label}</text></svg>\n')


def main():
    OUT.mkdir(exist_ok=True)
    cal = fetch()
    for name, t in THEMES.items():
        (OUT / f"pulse-{name}.svg").write_text(pulse(t, cal), encoding="utf-8")
        if "--pulse" in sys.argv:
            continue
        (OUT / f"hero-{name}.svg").write_text(hero(t), encoding="utf-8")
        (OUT / f"career-{name}.svg").write_text(career(t), encoding="utf-8")
        (OUT / f"stack-{name}.svg").write_text(stack(t), encoding="utf-8")
    if "--pulse" not in sys.argv:
        for label, primary in (("Portfolio", True), ("LinkedIn", False), ("Email", False)):
            (OUT / f"btn-{label.lower()}.svg").write_text(button(label, primary), encoding="utf-8")


if __name__ == "__main__":
    main()
