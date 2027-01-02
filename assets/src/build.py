"""Draws every animated picture on the profile page. Run: uv run --with fonttools --with brotli python assets/src/build.py"""
import base64, functools, html, io, math, pathlib, random, re
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent
BLUE, VIOLET, PINK, CYAN = "#5865F2", "#A652FF", "#FF5FD2", "#3FE0FF"
INK, SOFT = "#FFFFFF", "#C9C6F2"
STACK = {"typescript": "TypeScript", "python": "Python", "react": "React", "fastapi": "FastAPI", "nextdotjs": "Next.js", "postgresql": "PostgreSQL", "threedotjs": "three.js", "elevenlabs": "ElevenLabs",
         "tailwindcss": "Tailwind", "googlegemini": "Gemini", "convex": "Convex", "langgraph": "LangGraph", "cloudflare": "Cloudflare", "docker": "Docker", "raspberrypi": "Raspberry Pi", "vercel": "Vercel"}
esc = html.escape


@functools.cache
def face(weight, width):
    f = TTFont(SRC / "fonts/archivo-wdth-var.woff2")
    f.flavor = None
    f = instancer.instantiateVariableFont(f, {"wght": weight, "wdth": width})
    b = io.BytesIO(); f.save(b)
    return b.getvalue()


def font_css(text):
    css = ""
    for name, w, wd in (("D", 900, 118), ("B", 600, 100)):
        f = TTFont(io.BytesIO(face(w, wd)))
        s = subset.Subsetter(); s.populate(text=text + " "); s.subset(f)
        f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
        css += f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}"
    return css


CSS = """
.d{font-family:D,Arial Black,sans-serif}.b{font-family:B,Arial,sans-serif}
.spin{animation:spin 7s linear infinite;transform-box:fill-box;transform-origin:center}
.sh{animation:sh 6s cubic-bezier(.4,0,.3,1) infinite}
.pulse{animation:pulse 4s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{opacity:.45}50%{opacity:.95}}
"""


def svg(name, w, h, label, body, defs="", css=""):
    words = html.unescape(re.sub(r"<[^>]+>", " ", body))
    rest = "@media(prefers-reduced-motion:reduce){*{animation:none!important}.sh{display:none}}"
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">'
         f"<title>{esc(label)}</title><style>{font_css(words)}{CSS}{css}{rest}</style><defs>{defs}"
         f'<linearGradient id="g" x1="0" x2="1" y2="1"><stop stop-color="{CYAN}"/><stop offset=".3" stop-color="{BLUE}"/><stop offset=".62" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
         f'<linearGradient id="bg" x1="0" x2="1" y2="1"><stop stop-color="#0D0B26"/><stop offset=".55" stop-color="#1A1145"/><stop offset="1" stop-color="#331150"/></linearGradient>'
         f'<linearGradient id="shine"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f"</defs>{body}</svg>")
    (OUT / f"{name}.svg").write_text(s)
    print(f"{name}.svg {len(s) // 1024} KB")


def frame(w, h, inner, r=22, pad=12, bw=3, sweep=True):
    """A dark panel with a turning gradient border, a glow behind it and a light that crosses it."""
    x = y = pad; W, H = w - 2 * pad, h - 2 * pad; D = math.hypot(W, H) + 20
    defs = (f'<clipPath id="in"><rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}"/></clipPath>'
            f'<mask id="ring"><rect x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="none" stroke="#fff" stroke-width="{bw * 2}"/></mask>'
            f'<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{pad * .48:.1f}"/></filter>')
    body = (f'<rect class="pulse" x="{x}" y="{y}" width="{W}" height="{H}" rx="{r}" fill="url(#g)" filter="url(#blur)"/>'
            f'<g clip-path="url(#in)"><rect x="{x}" y="{y}" width="{W}" height="{H}" fill="url(#bg)"/>{inner}'
            + (f'<g class="sh"><rect x="{x - 220}" y="{y - 20}" width="150" height="{H + 40}" fill="url(#shine)" transform="skewX(-18)"/></g>' if sweep else "")
            + f'<g mask="url(#ring)"><rect class="spin" x="{w / 2 - D / 2:.0f}" y="{h / 2 - D / 2:.0f}" width="{D:.0f}" height="{D:.0f}" fill="url(#g)"/></g></g>')
    css = f"@keyframes sh{{0%,35%{{transform:translateX(0)}}85%,100%{{transform:translateX({W + 620}px)}}}}"
    return body, defs, css


def hero(name, w, h, phone):
    rnd = random.Random(7)
    cx = w / 2
    orbs = "".join(f'<circle class="orb" style="animation-delay:-{i * 3}s" cx="{x}" cy="{y}" r="{r}" fill="url(#o{i})"/>'
                   for i, (x, y, r) in enumerate([(w * .12, h * .15, h * .62), (w * .88, h * .2, h * .66), (w * .55, h * 1.05, h * .7)]))
    defs = "".join(f'<radialGradient id="o{i}"><stop stop-color="{c}" stop-opacity=".62"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for i, c in enumerate((BLUE, PINK, VIOLET)))
    defs += (f'<linearGradient id="name"><stop stop-color="#fff"/><stop offset=".22" stop-color="#7DEBFF"/><stop offset=".42" stop-color="#A9B1FF"/><stop offset=".58" stop-color="#fff"/><stop offset=".8" stop-color="#FF8FE0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
             f'<linearGradient id="bar" x1="0" x2="0" y1="1" y2="0"><stop stop-color="{BLUE}"/><stop offset=".6" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
             f'<filter id="glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>')
    n, step = (34, 15) if phone else (92, 13)
    bw = 8 if phone else 7
    base = h - 14; x0 = cx - n * step / 2
    bars = "".join(f'<rect class="eq" style="animation-delay:-{rnd.random() * 3:.2f}s;animation-duration:{.9 + rnd.random() * 1.1:.2f}s" x="{x0 + i * step:.1f}" y="{base - H:.0f}" width="{bw}" height="{H:.0f}" rx="{bw / 2}" fill="url(#bar)"/>'
                   for i in range(n) for H in [(.35 + .65 * abs(math.sin(i * .37) * math.cos(i * .11))) * 112])
    fs = 108; ny = 244
    t = f'x="{cx}" y="{ny}" text-anchor="middle" font-size="{fs}" letter-spacing="-1" class="d"'
    title = (f'<text {t} fill="url(#g)" filter="url(#glow)" opacity=".85">PADMANABHAN</text>'
             f'<clipPath id="nm"><text {t}>PADMANABHAN</text></clipPath><g clip-path="url(#nm)"><g class="slide"><rect x="{-w}" width="{w}" height="{h}" fill="url(#name)" transform="translate(0 0)"/><rect x="{-w}" width="{w}" height="{h}" fill="url(#name)" transform="translate({w - 2} 0)"/></g></g>')
    role = f'<text x="{cx}" y="112" text-anchor="middle" class="b role" font-size="24" letter-spacing="{1 if phone else 3}" fill="{SOFT}">AI/ML Engineer · Software Developer</text>'
    says = ["I build weird things.", "Wild problems. Hard engineering.", "I look far and wide.", "Build, rot, repeat."]
    ry = ny + 80
    lines = "".join(f'<text class="b say s{i}" style="animation-delay:{i * 3 - 12}s" x="{cx}" y="{ry}" text-anchor="middle" font-size="38" fill="#fff">{esc(s)}</text>' for i, s in enumerate(says))
    rays = "".join(f'<path transform="rotate({a} {cx} {ny - 36})" d="M{cx} {ny - 36}L{cx - 46} {ny - 940}H{cx + 46}Z" fill="url(#ray)"/>' for a in range(0, 360, 30))
    rings = "".join(f'<circle class="ring" style="animation-delay:-{i * 1.5}s" cx="{cx}" cy="{ny - 36}" r="560" fill="none" stroke="{c}" stroke-width="3"/>' for i, c in enumerate((CYAN, BLUE, VIOLET, PINK)))
    shots = "".join(f'<g transform="translate({x} {y}) rotate(24)"><rect class="shot" style="animation-delay:-{dl}s;animation-duration:{du}s" width="190" height="3.4" rx="1.7" fill="url(#tail)"/></g>' for x, y, dl, du in ((-120, 30, 0, 5), (250, -60, 2.2, 6.5), (620, -40, 4.1, 5.6), (-60, 190, 3.3, 7.4), (860, -30, 1.2, 6.1)))
    defs += (f'<linearGradient id="ray" x1="0" x2="0" y1="1" y2="0"><stop stop-color="{PINK}" stop-opacity=".34"/><stop offset=".55" stop-color="{BLUE}" stop-opacity=".1"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="tail"><stop stop-color="{CYAN}" stop-opacity="0"/><stop offset=".8" stop-color="#BFF4FF"/><stop offset="1" stop-color="#fff"/></linearGradient>')
    title = f'<text {t} class="d" fill="{CYAN}"><tspan class="x">PADMANABHAN</tspan></text>'.replace(' class="d" class="d"', ' class="d"').replace("<text", '<g class="gl ga"><text').replace("</text>", "</text></g>") + f'<g class="gl gb"><text {t} fill="{PINK}">PADMANABHAN</text></g>' + title
    inner = orbs + f'<g class="rays">{rays}</g>' + rings + shots + f'<g opacity=".95">{bars}</g>' + role + title + lines
    body, d, css = frame(w, h, inner, r=30, pad=14, bw=4)
    css += (f".rays{{animation:spin 60s linear infinite;transform-origin:{cx}px {ny - 36}px}}"
            f".ring{{animation:ring 6s linear infinite;transform-origin:{cx}px {ny - 36}px}}@keyframes ring{{from{{transform:scale(.1);opacity:.75}}to{{transform:scale(1.25);opacity:0}}}}"
            ".shot{opacity:0;animation:shot 6s linear infinite}@keyframes shot{0%{transform:translateX(0);opacity:0}4%{opacity:1}22%{opacity:1}28%,100%{transform:translateX(900px);opacity:0}}"
            ".gl{opacity:0;animation:gla 5s steps(1) infinite}.gb{animation-name:glb}@keyframes gla{0%,88%,100%{opacity:0}89%{opacity:.9;transform:translate(-9px,3px)}92%{opacity:.9;transform:translate(7px,-4px)}95%{opacity:.8;transform:translate(-5px,0)}97%{opacity:0}}@keyframes glb{0%,88%,100%{opacity:0}89%{opacity:.9;transform:translate(9px,-3px)}92%{opacity:.9;transform:translate(-8px,4px)}95%{opacity:.8;transform:translate(6px,1px)}97%{opacity:0}}"
            f".orb{{animation:orb 11s ease-in-out infinite alternate}}@keyframes orb{{to{{transform:translate({w * .06:.0f}px,{h * .1:.0f}px)}}}}"
            ".eq{animation:eq 1.4s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:bottom}@keyframes eq{from{transform:scaleY(.18)}to{transform:scaleY(1)}}"
            f".slide{{animation:slide 9s linear infinite}}@keyframes slide{{to{{transform:translateX({w}px)}}}}"
            ".say{opacity:0;animation:say 12s linear infinite}@keyframes say{0%{opacity:0;transform:translateY(12px)}3%,22%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-10px)}}"
            "@media(max-width:600px){.role{font-size:42px;letter-spacing:0}.say{font-size:62px}}@media(prefers-reduced-motion:reduce){.s0{opacity:1}}")
    svg(name, w, h, "Padmanabhan. AI/ML engineer and software developer. I build weird things.", body, defs + d, css)


def makes(name, part):
    """Two tiles, each a small moving picture of a kind of thing that gets built."""
    def voice(c):
        bars = "".join(f'<rect class="v" style="animation-delay:-{i * .17:.2f}s" x="{c - 52 + i * 12}" y="{72 - h / 2}" width="7" height="{h}" rx="3.5" fill="url(#g)"/>' for i, h in enumerate((22, 40, 60, 78, 86, 78, 60, 40, 22)))
        return f'<circle class="wv" cx="{c}" cy="72" r="60" fill="none" stroke="{CYAN}" stroke-width="2"/><circle class="wv" style="animation-delay:-1.5s" cx="{c}" cy="72" r="60" fill="none" stroke="{PINK}" stroke-width="2"/>{bars}'
    def agents(c):
        dots = "".join(f'<g class="orbit" style="transform-origin:{c}px 72px;animation-duration:{d}s;animation-delay:-{k}s"><path d="M{c} 72H{c + q}" stroke="{col}" stroke-width="2" stroke-dasharray="3 5"/><circle cx="{c + q}" cy="72" r="{z}" fill="{col}"/></g>' for q, d, k, z, col in ((48, 5, 0, 8, CYAN), (48, 5, 1.7, 8, PINK), (48, 5, 3.4, 8, "#fff"), (30, 3, .6, 5, VIOLET)))
        return f'<circle cx="{c}" cy="72" r="48" fill="none" stroke="#fff" stroke-opacity=".18"/>{dots}<circle class="pulse" cx="{c}" cy="72" r="20" fill="{VIOLET}" filter="url(#blur)"/><circle cx="{c}" cy="72" r="14" fill="url(#g)"/>'
    def games(c):
        art = ["..X.....X..", "...X...X...", "..XXXXXXX..", ".XX.XXX.XX.", "XXXXXXXXXXX", "X.XXXXXXX.X", "X.X.....X.X", "...XX.XX..."]
        px = "".join(f'M{c - 44 + x * 8} {32 + y * 8}h8.3v8.3h-8.3z' for y, row in enumerate(art) for x, v in enumerate(row) if v == "X")
        shots = "".join(f'<rect class="zap" style="animation-delay:-{d}s" x="{c + x}" y="118" width="4" height="13" rx="2" fill="{CYAN}"/>' for x, d in ((-30, 0), (4, .7), (32, 1.3)))
        return f'{shots}<path class="inv" fill="url(#g)" d="{px}"/>'
    def hardware(c):
        wires = "".join(f'<path class="wire" style="animation-delay:-{i * .4}s" d="{d}" fill="none" stroke="{col}" stroke-width="3" stroke-linecap="round"/>' for i, (d, col) in enumerate([(f"M{c - 26} {y}H{c - 46}L{c - 56} {y + k}H{c - 74}", q) for y, k, q in ((56, -12, CYAN), (72, 0, PINK), (88, 12, VIOLET))] + [(f"M{c + 26} {y}H{c + 46}L{c + 56} {y + k}H{c + 74}", q) for y, k, q in ((56, -12, PINK), (72, 0, CYAN), (88, 12, "#fff"))]))
        return f'{wires}<rect class="pulse" x="{c - 28}" y="44" width="56" height="56" rx="10" fill="url(#g)" filter="url(#blur)"/><rect x="{c - 26}" y="46" width="52" height="52" rx="9" fill="#120D33" stroke="url(#g)" stroke-width="3"/><rect class="pulse" x="{c - 11}" y="61" width="22" height="22" rx="4" fill="url(#g)"/>'
    data = [(voice, "Voice AI", "live, two-way talk"), (agents, "Agents", "they do the real work"), (games, "Games", "3D, arcade, odd"), (hardware, "Hardware", "motors, sensors, lights")][part * 2:part * 2 + 2]
    tw, th, gap = 201, 204, 8
    b, d, css = frame(tw, th, "", r=22, pad=11, bw=4)
    out = ""
    for i, (art, a, c) in enumerate(data):
        out += (f'<g transform="translate({i * (tw + gap)} 0)">{b}<g transform="translate(0 8)">{art(tw / 2)}</g>'
                f'<text x="{tw / 2}" y="157" text-anchor="middle" class="d" font-size="20" fill="#fff">{a}</text><text x="{tw / 2}" y="178" text-anchor="middle" class="b" font-size="13.5" fill="{SOFT}">{c}</text></g>')
    css += (".v{animation:v .9s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}@keyframes v{from{transform:scaleY(.25)}to{transform:scaleY(1)}}"
            ".wv{animation:wv 3s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes wv{from{transform:scale(.5);opacity:.8}to{transform:scale(1.15);opacity:0}}"
            ".orbit{animation:spin 5s linear infinite;transform-box:view-box}.inv{animation:inv 1.6s steps(4) infinite alternate}@keyframes inv{from{transform:translateX(-14px)}to{transform:translateX(14px)}}"
            ".zap{animation:zap 1.9s linear infinite}@keyframes zap{from{transform:none;opacity:1}to{transform:translateY(-96px);opacity:0}}"
            ".wire{stroke-dasharray:14 10;animation:wire 1.2s linear infinite}@keyframes wire{to{stroke-dashoffset:-48}}")
    svg(name, 410, th, ". ".join(f"{a}, {c}" for _, a, c in data), out, d, css)


def sign(name, text):
    w, h = 420, 76
    t = f'x="{w / 2}" y="42" text-anchor="middle" class="d" font-size="{26 if len(text) < 16 else 23}"'
    body = (f'<rect class="ln" x="0" y="66" width="{w}" height="3" rx="1.5" fill="url(#fade)"/>'
            f'<rect x="40" y="6" width="{w - 80}" height="54" rx="27" fill="url(#bg)"/><rect x="40" y="6" width="{w - 80}" height="54" rx="27" fill="none" stroke="url(#g)" stroke-width="2.5"/>'
            f'<g class="pulse"><text {t} fill="url(#g)" filter="url(#tb)">{esc(text)}</text></g><text {t} fill="#fff">{esc(text)}</text>')
    svg(name, w, h, text, body, f'<linearGradient id="fade"><stop stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient><filter id="tb" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>')


def card(slug, title, lines, chip):
    rnd = random.Random(slug)
    w, h = 410, 354
    img = base64.b64encode((SRC / f"pictures/{slug}.jpg").read_bytes()).decode()
    cw = len(chip) * 7.9 + 28
    inner = (f'<g class="kb" style="animation-delay:-{rnd.randrange(14)}s"><image href="data:image/jpeg;base64,{img}" x="12" y="12" width="386" height="174" preserveAspectRatio="xMidYMid slice"/></g><rect x="10" y="186" width="390" height="160" fill="url(#bg)"/><rect x="12" y="140" width="386" height="47" fill="url(#down)"/>'
             f'<text x="32" y="218" class="d" font-size="25" fill="#fff">{esc(title)}</text>'
             + "".join(f'<text x="32" y="{244 + i * 21}" class="b" font-size="15.5" fill="{SOFT}">{esc(l)}</text>' for i, l in enumerate(lines))
             + f'<rect x="32" y="288" width="{cw:.0f}" height="30" rx="15" fill="#0D0B26" fill-opacity=".92" stroke="{CYAN}" stroke-width="1.6"/>'
             + f'<text x="46" y="308" class="b" font-size="14" fill="{CYAN}">{esc(chip)}</text>')
    inner += "".join(f'<circle class="em" style="animation-delay:-{rnd.uniform(0, 7):.1f}s;animation-duration:{rnd.uniform(4, 8):.1f}s" cx="{rnd.uniform(20, 390):.0f}" cy="346" r="{rnd.uniform(1.4, 3.4):.1f}" fill="{rnd.choice([CYAN, PINK, VIOLET, "#fff"])}"/>' for _ in range(16))
    b, d, css = frame(w, h, inner, bw=4)
    css += ".kb{animation:kb 14s ease-in-out infinite alternate;transform-origin:12px 12px}@keyframes kb{to{transform:scale(1.13)}}.em{opacity:0;animation:em 6s linear infinite}@keyframes em{0%{opacity:0;transform:none}12%{opacity:.95}100%{opacity:0;transform:translate(14px,-210px)}}"
    svg(f"build-{slug}", w, h, f"{title}. {' '.join(lines)} {chip}.", b, d + '<linearGradient id="down" x1="0" x2="0" y2="1"><stop stop-color="#150E38" stop-opacity="0"/><stop offset="1" stop-color="#150E38"/></linearGradient>', css)


def button(name, text, fill, w=262):
    h = 66
    body, d, css = frame(w, h, f'<rect width="{w}" height="{h}" fill="{fill}"/><text x="{w / 2}" y="40" text-anchor="middle" class="d" font-size="18" fill="#fff">{esc(text)}</text>', r=14, pad=8, bw=2)
    svg(name, w, h, text, body, d, css)


def wall(name, part):
    logos = list(STACK.items())[part::2]
    w, h, tw = 410, 262, 116
    def row(items, y, cls):
        one = ""
        for i, (f, n) in enumerate(items):
            s = (SRC / f"logos/{f}.svg").read_text()
            s = re.sub(r"<title>.*?</title>", "", s); s = re.sub(r"<svg ", f'<svg x="{i * tw + 38}" y="{y + 14}" width="40" height="40" ', re.sub(r'\s(width|height)="[^"]*"', "", s.split(">", 1)[0]) + ">", count=1) + s.split(">", 1)[1]
            one += f'<rect x="{i * tw + 24}" y="{y}" width="68" height="68" rx="18" fill="#fff"/>{s}<text x="{i * tw + 58}" y="{y + 90}" text-anchor="middle" class="b" font-size="14.5" fill="{SOFT}">{n}</text>'
        L = len(items) * tw
        return f'<g class="{cls}"><g id="{cls}">{one}</g><use href="#{cls}" x="{L}"/><use href="#{cls}" x="{L * 2}"/></g>'
    b, d, css = frame(w, h, row(logos[::2], 32, "ra") + row(logos[1::2], 142, "rb"), sweep=False)
    half = (len(logos) + 1) // 2, len(logos) // 2
    css += "".join(f".{c}{{animation:{c} {n * k}s linear infinite{d}}}@keyframes {c}{{to{{transform:translateX(-{n * tw}px)}}}}" for c, n, k, d in (("ra", half[0], 4, ""), ("rb", half[1], 5, " reverse")))
    svg(name, w, h, "My favorite stack: " + ", ".join(n for _, n in logos), b, d, css)


def strip(name, rows):
    """Two lines of pills sliding past each other: how wide the work goes."""
    w, h = 410, 132
    def line(words, y, cls):
        x, one = 0, ""
        for i, t in enumerate(words):
            pw = len(t) * 10.2 + 40; c = (CYAN, PINK, VIOLET, "#8FA0FF")[i % 4]
            one += f'<rect x="{x:.0f}" y="{y}" width="{pw:.0f}" height="40" rx="20" fill="{c}" fill-opacity=".13" stroke="{c}" stroke-width="2"/><text x="{x + pw / 2:.0f}" y="{y + 26}" text-anchor="middle" class="b" font-size="18" fill="#fff">{esc(t)}</text>'
            x += pw + 14
        return x, f'<g class="{cls}"><g id="{cls}">{one}</g><use href="#{cls}" x="{x:.0f}"/></g>'
    (la, a), (lb, b) = line(rows[0], 22, "pa"), line(rows[1], 72, "pb")
    defs = '<linearGradient id="ends"><stop stop-color="#000"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="soft"><rect width="410" height="132" fill="url(#ends)"/></mask>'
    bd, d, css = frame(w, h, f'<g mask="url(#soft)">{a}{b}</g>', sweep=False)
    css += f".pa{{animation:pa 24s linear infinite}}.pb{{animation:pb 28s linear infinite reverse}}@keyframes pa{{to{{transform:translateX(-{la:.0f}px)}}}}@keyframes pb{{to{{transform:translateX(-{lb:.0f}px)}}}}"
    svg(name, w, h, "How wide it goes: " + ", ".join(rows[0] + rows[1]), bd, defs + d, css)


WIDE = [[["Brain simulation", "Voice AI", "Accessibility", "Phone calls"], ["Robotics", "3D games", "Offline AI", "Hardware"]],
        [["Sounds of history", "Pixel arcades", "Developer tools", "Android"], ["AI agents", "Music", "Raspberry Pi", "Stories for kids"]]]


if __name__ == "__main__":
    hero("banner", 1200, 520, False)
    strip("wide-1", WIDE[0]); strip("wide-2", WIDE[1])
    button("button-more", "…and many more builds", "#5B3DF5", 340)
    button("button-linkedin", "Say hi on LinkedIn", "#D93DB0")
    for n, t in (("sign-builds", "Highlights"), ("sign-do", "What I do"), ("sign-stack", "My favorite stack")): sign(n, t)
    card("spikecast", "Spikecast", ["138,639 simulated neurons, wired like a", "real fly's brain, let loose on a road."], "Watch it think")
    card("camera", "Camera Holder", ["A robot camera for keyhole surgery", "training. It freezes when it's unsure."], "See how it works")
    card("boss", "Boss Fight", ["Whatever drives you mad comes alive", "on your desk. Now fight it."], "Start the fight")
    card("timbul", "Timbul", ["A textbook picture becomes raised dots", "a blind student can feel and ask about."], "Feel the page")
    card("chrono", "Chronoscapes", ["Digs through old newspapers and stories", "and brings back how history sounded."], "Listen back")
    card("hold", "On Hold", ["Calls customer care, fights the robot", "menu, and rings you when a person answers."], "Skip the queue")
    card("zero", "ZeroBars AI", ["An assistant that runs on the phone", "itself, for when there's no signal."], "Go off the grid")
    card("rhythm", "Rhythm Kingdom", ["You move the monkey. The beat does", "everything else, ready or not."], "Catch the beat")
    makes("do-1", 0); makes("do-2", 1)
    wall("stack-1", 0); wall("stack-2", 1)
