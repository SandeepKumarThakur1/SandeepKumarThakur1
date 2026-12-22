"""Draws every graphic used in the profile README.

    pip install fonttools brotli
    python generate.py

Add or edit a project in PROJECTS, run this, then add the matching link in README.md.
live=False draws the name as an outline: still being built.
"""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
RED, INK, CANVAS, WHITE = "#E21E34", "#0B0B0C", "#E9EAED", "#FFFFFF"

PROJECTS = [  # file, name, place, live
    ("aser-ai", "ASER AI", "Malaysia", True),
    ("aster-clinic", "Aster Clinic", "UAE", True),
    ("hkw-wealth", "HKW Wealth", "Dubai", True),
    ("cb-south-india", "CB South India", "Bengaluru", True),
    ("padel-pro-india", "Padel Pro India", "Bengaluru", True),
    ("padel-pro-malaysia", "Padel Pro Malaysia", "Johor Bahru", True),
    ("chattels-design", "Chattels Design", "Bengaluru", True),
    ("zynq", "ZYNQ", "Bengaluru", False),
]


class Face:
    def __init__(self, file):
        self.font = TTFont(os.path.join(HERE, "fonts", file))
        self.gs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def layout(self, text, size, track=0.0):
        s, x = size / self.upm, 0
        for ch in text:
            name = self.cmap[ord(ch)]
            yield name, x, s
            x += self.gs[name].width * s + track * size
        self.end = x - track * size

    def width(self, text, size, track=0.0):
        list(self.layout(text, size, track))
        return self.end

    def path(self, text, x, y, size, track=0.0, anchor="start"):
        if anchor == "end":
            x -= self.width(text, size, track)
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for name, dx, s in self.layout(text, size, track):
            self.gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x + dx, y)))
        return pen.getCommands()

    def points(self, text, x, y, size, track=0.0):
        """The real anchors and control handles of the letterforms."""
        anchors, handles = [], []
        for name, dx, s in self.layout(text, size, track):
            rec = DecomposingRecordingPen(self.gs)
            self.gs[name].draw(TransformPen(rec, (s, 0, 0, -s, x + dx, y)))
            cur = None
            for op, a in rec.value:
                if op in ("moveTo", "lineTo"):
                    cur = a[0]; anchors.append(cur)
                elif op in ("qCurveTo", "curveTo") and a[-1] is not None:
                    handles += [(cur, a[0]), (a[-1], a[-2])]
                    cur = a[-1]; anchors.append(cur)
        return list(dict.fromkeys(anchors)), handles


BLACK, TEXT = Face("archivo-black-latin-400-normal.woff2"), Face("archivo-500.woff2")


def save(name, w, h, title, body):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">'
                f"<title>{title}</title>{body}</svg>\n")


def hero(animated):
    W, H, REST = 1200, 560, 640
    size = 1096 / BLACK.width("SKT", 1, -0.02)
    x, y, t = 48, 436, -0.02
    letters = BLACK.path("SKT", x, y, size, t)
    anchors, handles = BLACK.points("SKT", x, y, size, t)
    grid = "".join(f"M{i} 0V{H}" for i in range(40, W, 40)) + "".join(f"M0 {j}H{W}" for j in range(40, H, 40))
    lines = "".join(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" for a, b in handles)
    dots = "".join(f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="4.5"/>' for _, b in handles)
    squares = "".join(f'<rect x="{a[0]-6:.1f}" y="{a[1]-6:.1f}" width="12" height="12"/>' for a in anchors)
    label = lambda s, px, a, c: f'<path fill="{c}" d="{TEXT.path(s, px, 74, 36, 0, a)}"/>'

    stops = [REST, REST, 184, 184, 1060, 1060, REST]
    timing = ('dur="14s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.14;.34;.44;.72;.84;1" '
              'keySplines="' + ";".join([".65 0 .25 1"] * 6) + '"')
    grow = f'<animate attributeName="width" values="{";".join(map(str, stops))}" {timing}/>' if animated else ""
    move = (f'<animateTransform attributeName="transform" type="translate" '
            f'values="{";".join(f"{s} 0" for s in stops)}" {timing}/>') if animated else ""

    save("hero.svg" if animated else "hero-still.svg", W, H, "SKT: drawn on one side, built on the other", f'''
<defs><clipPath id="d"><rect width="{REST}" height="{H}">{grow}</rect></clipPath></defs>
<rect width="{W}" height="{H}" fill="{RED}"/>
<path fill="{WHITE}" d="{letters}"/>{label("Build", W-48, "end", WHITE)}
<g clip-path="url(#d)"><rect width="{W}" height="{H}" fill="{CANVAS}"/>
<path d="{grid}" stroke="#D7D9DE" fill="none"/>
<path d="{letters}" fill="#fff" fill-opacity=".55" stroke="{INK}" stroke-width="3"/>
<path d="{lines}" stroke="{RED}" stroke-width="2" fill="none"/><g fill="{RED}">{dots}</g>
<g fill="#fff" stroke="{RED}" stroke-width="2.5">{squares}</g>{label("Design", 48, "start", INK)}</g>
<g transform="translate({REST} 0)">{move}<path d="M0 0V{H}" stroke="{INK}" stroke-width="5"/>
<circle cy="500" r="32" fill="{INK}"/><path d="M-8 -10L-18 0L-8 10M8 -10L18 0L8 10" transform="translate(0 500)" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>''')


def rows():
    W, H = 1200, 116
    for theme, fg, dim, rule in (("light", INK, "#59636E", "#D1D9E0"), ("dark", "#F0F3F6", "#9198A1", "#3D444D")):
        for slug, name, place, live in PROJECTS:
            size, y = 62, 80
            d = BLACK.path(name, 0 if live else 3, y, size, -0.02)
            if live:
                mark = f'<path fill="{fg}" d="{d}"/>'
            else:
                mark = f'<path fill="none" stroke="{RED}" stroke-width="3" d="{d}"/>'
            where = place if live else place + ", in progress"
            arrow = f'<path d="M1158 78L1194 42M1166 42H1194V70" fill="none" stroke="{RED}" stroke-width="7"/>'
            save(f"work-{slug}-{theme}.svg", W, H, f"{name}, {where}",
                 mark + f'<path fill="{dim}" d="{TEXT.path(where, 1124, 76, 34, 0, "end")}"/>' + arrow +
                 f'<path d="M0 {H-1}H{W}" stroke="{rule}" stroke-width="2"/>')


def contact():
    W, H = 1200, 260
    text, t = "Got a project?", -0.03
    size = 1104 / BLACK.width(text, 1, t)
    d = BLACK.path(text, 48, 172, size, t)
    save("contact.svg", W, H, "Got a project? Email me", f'''<rect width="{W}" height="{H}" fill="{RED}"/>
<path fill="#fff" d="{d}"/>''')


hero(True); hero(False); rows(); contact()
