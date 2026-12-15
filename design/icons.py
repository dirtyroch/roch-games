"""Roch Games icon options (512 viewBox). Run: python3 design/icons.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen as RecordingPen

def glyph_parts(ch, font=XB):
    gname = font._g(ch)
    rp = RecordingPen(font.gs); font.gs[gname].draw(rp)
    contours, cur = [], []
    for op, args in rp.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            contours.append(cur); cur = []
    return contours

def contour_d(c, sc, ox, oy):
    pen = SVGPathPen(None, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    tp = TransformPen(pen, (sc, 0, 0, -sc, ox, oy))
    for op, args in c:
        getattr(tp, op)(*args)
    return pen.getCommands()

def contour_bbox(c, sc, ox, oy):
    bp = BoundsPen(None)
    for op, args in c:
        getattr(bp, op)(*args)
    x0, y0, x1, y1 = bp.bounds
    return ox + x0 * sc, oy - y1 * sc, ox + x1 * sc, oy - y0 * sc

def monogram(size_cap, cx, cy, fill, hole_fill, shadow=None, shadow_dy=0, hole_shape="tri"):
    font = XB
    parts = glyph_parts("R")
    sc = size_cap / (CAP * font.upm)
    adv = font.hmtx[font._g("R")][0] * sc
    # glyph bbox for centering
    bp = BoundsPen(font.gs); font.gs[font._g("R")].draw(bp)
    x0, y0, x1, y1 = bp.bounds
    ox = cx - (x0 + x1) / 2 * sc
    oy = cy + (y0 + y1) / 2 * sc
    outer = [c for c in parts]
    d = "".join(contour_d(c, sc, ox, oy) for c in parts)
    out = []
    if shadow:
        out.append('<path d="%s" fill="%s" fill-rule="evenodd" transform="translate(0 %s)"/>' % (d, shadow, shadow_dy))
    out.append('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (d, fill))
    # hole = smallest contour
    holes = sorted(parts, key=lambda c: (lambda b: (b[2] - b[0]) * (b[3] - b[1]))(contour_bbox(c, sc, ox, oy)))
    hb = contour_bbox(holes[0], sc, ox, oy)
    hx, hy = (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2
    hw = hb[2] - hb[0]
    out.append(hole_shape_svg(hole_shape, hx, hy, hw, hole_fill))
    return "".join(out)

def hole_shape_svg(kind, x, y, w, fill):
    r = w * 0.5
    if kind == "tri":
        s = w * 0.9
        return poly([(round(x - s * 0.33, 1), round(y - s * 0.5, 1)), (round(x - s * 0.33, 1), round(y + s * 0.5, 1)), (round(x + s * 0.5, 1), y)], fill, 'stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (fill, w * 0.08))
    return circ(x, y, r * 0.8, fill)

INDIGO, INDIGO_D, YEL = "#2b2f86", "#1a1d5c", "#ffc933"

R_D = "M170 376 V136 H264 C358 136 358 292 264 292 H170 M272 292 L340 376"

def r_mark(dx=0, dy=0, fill="#fff", sw=60, extra=""):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round" transform="translate(%s %s)" %s/>' % (R_D, fill, sw, dx, dy, extra)

def opt_a(rounded=False, disc=True):
    b = [rect(0, 0, 512, 512, 112 if rounded else 0, INDIGO)]
    if disc:
        b.append(circ(256, 256, 214, "#383da0"))
    b.append(r_mark(1, 0, "#ffffff"))
    b.append(poly([(226, 190), (226, 238), (278, 214)], YEL, 'stroke="%s" stroke-width="15" stroke-linejoin="round" transform="translate(1 0)"' % YEL))
    return svg(512, 512, b)

def tile(cx, cy, rot, fill, dark, size=170, r=40):
    s = size
    return g([rect(-s / 2 + 5, -s / 2 + 10, s, s, r, dark), rect(-s / 2, -s / 2, s, s, r, fill)], "translate(%s %s) rotate(%s)" % (cx, cy, rot))

def opt_b(rounded=False):
    b = [rect(0, 0, 512, 512, 112 if rounded else 0, INDIGO)]
    for f, d, a in (("#e0457b", "#8f1f4b", -24), ("#13a58e", "#0a6a5a", 24)):
        b.append(g([rect(-90 + 6, -130 + 12, 180, 260, 42, d), rect(-90, -130, 180, 260, 42, f)], "translate(256 420) rotate(%s) translate(0 -128)" % a))
    b.append(g([rect(-90 + 6, -130 + 12, 180, 260, 42, INDIGO_D), rect(-90, -130, 180, 260, 42, "#ffffff"),
                poly([(-30, -52), (-30, 52), (54, 0)], YEL, 'stroke="%s" stroke-width="16" stroke-linejoin="round"' % YEL)], "translate(256 292)"))
    return svg(512, 512, b)

def pip(x, y, r, fill):
    return circ(x, y, r, fill)

def opt_c(rounded=False):
    b = [rect(0, 0, 512, 512, 112 if rounded else 0, "#e0457b")]
    die = [rect(-150 + 0, -150 + 18, 300, 300, 66, "#8f1f4b"), rect(-150, -150, 300, 300, 66, "#ffffff")]
    for dx, dy in ((-74, -74), (74, -74), (-74, 74), (74, 74)):
        die.append(circ(dx, dy, 30, INDIGO))
    die.append(circ(0, 0, 40, YEL))
    b.append(g(die, "translate(256 248) rotate(-9)"))
    return svg(512, 512, b)

OPTS = {"a": opt_a, "b": opt_b, "c": opt_c}

if __name__ == "__main__":
    import cairosvg
    root = os.path.join(os.path.dirname(__file__), "icons"); os.makedirs(root, exist_ok=True)
    for k, f in OPTS.items():
        s = f(rounded=True)
        open(os.path.join(root, "option-%s.svg" % k), "w").write(s)
        for px in (512, 180, 64, 32):
            cairosvg.svg2png(bytestring=s.encode(), write_to=os.path.join(root, "option-%s-%d.png" % (k, px)), output_width=px)
    print("ok")
