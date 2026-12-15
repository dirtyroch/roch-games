"""Shared helpers for the Roch Games cover + icon generators.
Text is converted to outlines with fontTools so every SVG renders the same everywhere."""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FD = "/usr/share/fonts/truetype/sand-box/google/Poppins/"

class Font:
    def __init__(self, path):
        self.f = TTFont(path)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]
    def _g(self, ch):
        return self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
    def width(self, text, size, track=0.0):
        sc = size / self.upm
        return sum(self.hmtx[self._g(c)][0] * sc + track for c in text) - track
    def path(self, text, x, y, size, track=0.0):
        sc = size / self.upm
        pen = SVGPathPen(self.gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        cx = x
        for c in text:
            g = self._g(c)
            tp = TransformPen(pen, (sc, 0, 0, -sc, cx, y))
            self.gs[g].draw(tp)
            cx += self.hmtx[g][0] * sc + track
        return pen.getCommands()

XB = Font(FD + "Poppins-ExtraBold.ttf")
BD = Font(FD + "Poppins-Bold.ttf")
SB = Font(FD + "Poppins-SemiBold.ttf")
CAP = 0.70  # Poppins cap height / em

def txt(font, text, x, y, size, fill, track=0.0):
    return '<path d="%s" fill="%s"/>' % (font.path(text, x, y, size, track), fill)

def txt_c(font, text, cx, cy, size, fill, track=0.0):
    w = font.width(text, size, track)
    return txt(font, text, cx - w / 2, cy + CAP * size / 2, size, fill, track)

def ell(cx, cy, rx, ry, fill, extra=""):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" %s/>' % (cx, cy, rx, ry, fill, extra)

def circ(cx, cy, r, fill, extra=""):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" %s/>' % (cx, cy, r, fill, extra)

def rect(x, y, w, h, r, fill, extra=""):
    return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" %s/>' % (x, y, w, h, r, fill, extra)

def poly(pts, fill, extra=""):
    return '<polygon points="%s" fill="%s" %s/>' % (" ".join("%s,%s" % p for p in pts), fill, extra)

def g(body, tf=""):
    return '<g transform="%s">%s</g>' % (tf, "".join(body) if isinstance(body, list) else body)

def line(x1, y1, x2, y2, stroke, w, extra=""):
    return '<path d="M%s %sL%s %s" stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none" %s/>' % (x1, y1, x2, y2, stroke, w, extra)

def stroke_path(d, stroke, w, extra=""):
    return '<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" fill="none" %s/>' % (d, stroke, w, extra)

def hexagon(cx, cy, r, fill, extra=""):
    pts = [(round(cx + r * math.cos(math.radians(60 * i - 30)), 1), round(cy + r * math.sin(math.radians(60 * i - 30)), 1)) for i in range(6)]
    return poly(pts, fill, extra)

def star(cx, cy, ro, ri, fill, n=5, rot=-90, extra=""):
    pts = []
    for i in range(n * 2):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)))
    return poly(pts, fill, extra)

def plus(cx, cy, s, fill):
    return '<path d="M%s %sh%sv%sh%sv%sh%sv%sh%sv%sh%sz" fill="%s"/>' % (
        cx - s / 6, cy - s / 2, s / 3, s / 3 + 0, s / 3 * 1, s / 3, -(s / 3) * 0 + s / 3 - s / 3 + s / 3 * 0 + s / 3, 0, 0, 0, 0, fill) if False else (
        rect(cx - s / 2, cy - s / 6, s, s / 3, s / 6, fill) + rect(cx - s / 6, cy - s / 2, s / 3, s, s / 6, fill))

def svg(w, h, body):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>' % (w, h, w, h, "".join(body))
