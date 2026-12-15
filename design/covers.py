"""Roch Games cover system. One frame, one type system, one flat-vector style.
Run: python3 design/covers.py   (writes public/covers/*.svg and renders png/webp to design/out)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lib import *

W, H = 920, 430
WHITE = "#ffffff"

def frame(bg, disc, shadow, kicker, kcolor, lines, players, art, deco, pillbg):
    """Left: kicker, wordmark lockup, players pill. Right: key art on a soft disc."""
    out = [rect(0, 0, W, H, 0, bg)]
    out.append(circ(690, 215, 236, disc))
    for kind, x, y, s, c in deco:
        out.append(plus(x, y, s, c) if kind == "plus" else circ(x, y, s, c) if kind == "dot" else
                   '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="4"/>' % (x, y, s, c))
    out.append(art)
    # lockup
    maxw, X0 = 400, 56
    widths = [XB.width(t, 100 * r, -1) for t, r in lines]
    mult = min(maxw / max(widths), 1.45)
    sizes = [100 * r * mult for t, r in lines]
    lh = [CAP * s for s in sizes]
    gaps = [0.2 * s for s in sizes[1:]]
    lock_h = sum(lh) + sum(gaps)
    kh, pillh = 17, 36
    total = kh + 18 + lock_h + 24 + pillh
    y = (H - total) / 2
    out.append(txt(BD, kicker, X0 + 1, y + kh, 17.5, kcolor, 3.2))
    y += kh + 18
    cur = y
    word, shad = [], []
    for i, (t, r) in enumerate(lines):
        s = sizes[i]
        base = cur + CAP * s
        shad.append(txt(XB, t, X0 - 1, base + s * 0.055, s, shadow, -1))
        word.append(txt(XB, t, X0 - 1, base, s, WHITE, -1))
        cur = base + (gaps[i] if i < len(gaps) else 0)
    out += shad + word
    y += lock_h + 24
    pw = SB.width(players, 15.5, 1.6) + 40
    out.append(rect(X0, y, pw, pillh, pillh / 2, pillbg))
    out.append(txt(SB, players, X0 + 20, y + pillh / 2 + CAP * 15.5 / 2, 15.5, WHITE, 1.6))
    return svg(W, H, out)

# ---------- shared art bits ----------
def suit(name, cx, cy, s, fill):
    heart = '<circle cx="-.5" cy="-.5" r=".5"/><circle cx=".5" cy="-.5" r=".5"/><polygon points="-.96,-.25 0,1 .96,-.25 0,-.55"/><polygon points="-.6,-.3 .6,-.3 0,.6"/>'
    if name == "heart":
        return '<g fill="%s" transform="translate(%s %s) scale(%s)">%s</g>' % (fill, cx, cy, s, heart)
    return '<g fill="%s" transform="translate(%s %s) scale(%s)"><g transform="translate(0 -.1) scale(1 -1)">%s</g><polygon points="0,.35 -.38,1.2 .38,1.2"/></g>' % (fill, cx, cy, s, heart)

def card(cx, cy, rot, rank, sname, color, w=150, h=210):
    x, y = -w / 2, -h / 2
    b = [rect(x + 4, y + 7, w, h, 16, "#0a2e1b"), rect(x, y, w, h, 16, "#fff6e3")]
    b.append(txt_c(XB, rank, x + 28, y + 36, 40, color))
    b.append(suit(sname, x + 28, y + 70, 12, color))
    b.append(suit(sname, 6, 4, 46, color))
    b.append('<g transform="rotate(180)">' + txt_c(XB, rank, x + 28, y + 36, 40, color) + suit(sname, x + 28, y + 70, 12, color) + "</g>")
    return g(b, "translate(%s %s) rotate(%s)" % (cx, cy, rot))

def chip(cx, cy, rw, base, dark, edge):
    ry = rw * 0.38
    t = rw * 0.26
    b = [ell(cx, cy + t, rw, ry, dark), rect(cx - rw, cy, rw * 2, t, 0, dark), ell(cx, cy, rw, ry, base)]
    b.append(ell(cx, cy, rw * 0.62, ry * 0.62, base, 'stroke="%s" stroke-width="3" stroke-dasharray="7 6"' % edge))
    b.append(ell(cx, cy, rw * 0.3, ry * 0.3, dark))
    return "".join(b)

def chip_stack(cx, cy, n, rw, base, dark, edge):
    t = rw * 0.26
    return "".join(chip(cx, cy - i * t, rw, base, dark, edge) for i in range(n))

# ---------- Roch 'Em ----------
def art_poker():
    b = []
    b.append(card(620, 208, -13, "A", "spade", "#1b1b2f"))
    b.append(card(756, 214, 10, "A", "heart", "#d9363e"))
    # chip stacks
    b.append(ell(742, 392, 120, 12, "#093d23"))
    b.append(chip_stack(560, 372, 4, 44, "#d9363e", "#a8242c", "#fff6e3"))
    b.append(chip_stack(838, 372, 3, 44, "#f2b632", "#c18a12", "#fff6e3"))
    b.append(chip_stack(792, 394, 2, 40, "#2f6fd6", "#1f4fa3", "#fff6e3"))
    # bomb
    bomb = []
    bomb.append(circ(835, 96, 40, "#1d2433"))
    bomb.append(circ(822, 83, 11, "#3a4560"))
    bomb.append(rect(823, 48, 24, 14, 4, "#2b3447", 'transform="rotate(30 835 96) translate(-0 -2)"'))
    bomb.append(stroke_path("M851 56 C862 44 870 50 876 38", "#fff6e3", 5))
    bomb.append(star(878, 33, 15, 6, "#f2b632", 8, -90))
    bomb.append(star(878, 33, 8, 3, "#fff6e3", 8, -90))
    b.append(g(bomb, "translate(-22 16)"))
    return "".join(b)

# ---------- Truth or Cluck ----------
def art_cluck():
    b = []
    b.append(ell(715, 402, 120, 12, "#171a47"))
    # tail feathers
    for rot, col in ((-38, "#e2483a"), (-12, "#f2b632"), (14, "#ff7a3d")):
        b.append('<path d="M0 0 C-20 -70 -10 -130 0 -150 C22 -125 34 -65 0 0Z" fill="%s" transform="translate(790 300) rotate(%s)"/>' % (col, rot + 58))
    b.append(ell(715, 292, 106, 98, "#fff3dc"))
    b.append('<path d="M640 330 C650 250 760 240 800 300 C800 350 730 372 640 330Z" fill="#f0dcb4"/>')
    # legs
    for x in (690, 745):
        b.append(line(x, 380, x, 408, "#f2b632", 10))
        b.append(stroke_path("M%s 408 l-16 6 M%s 408 l0 8 M%s 408 l16 6" % (x, x, x), "#f2b632", 7))
    # head
    b.append(circ(640, 160, 62, "#fff3dc"))
    b.append(circ(612, 100, 24, "#e2483a")); b.append(circ(642, 90, 28, "#e2483a")); b.append(circ(672, 100, 24, "#e2483a"))
    b.append('<path d="M583 150 L520 172 L586 188Z" fill="#f2b632"/>')
    b.append('<path d="M583 150 L520 172 L586 168Z" fill="#ffd36b"/>')
    b.append('<path d="M586 188 C575 200 580 222 598 224 C612 224 612 204 604 192Z" fill="#e2483a"/>')
    b.append(circ(626, 144, 11, "#171a47")); b.append(circ(622, 140, 4, "#fff"))
    b.append('<path d="M608 124 Q626 114 646 126" stroke="#171a47" stroke-width="5" fill="none" stroke-linecap="round"/>')
    b.append(circ(668, 176, 13, "#ffb4a8"))
    # sheriff star
    b.append(star(690, 292, 40, 17, "#f2b632", 5)); 
    for i in range(5):
        a = math.radians(-90 + i * 72)
        b.append(circ(round(690 + 40 * math.cos(a), 1), round(292 + 40 * math.sin(a), 1), 6, "#c18a12"))
    b.append(circ(690, 292, 9, "#fff3dc"))
    # speech bubbles
    b.append('<path d="M0 0 h110 a22 22 0 0 1 22 22 v34 a22 22 0 0 1 -22 22 h-60 l-26 24 v-24 h-24 a22 22 0 0 1 -22 -22 v-34 a22 22 0 0 1 22 -22z" fill="#fff3dc" transform="translate(722 26)"/>')
    b.append(txt_c(XB, "?", 779, 65, 50, "#262a63"))
    b.append('<path d="M0 0 h50 a18 18 0 0 1 18 18 v22 a18 18 0 0 1 -18 18 h-20 l-18 18 v-18 h-12 a18 18 0 0 1 -18 -18 v-22 a18 18 0 0 1 18 -18z" fill="#f2b632" transform="translate(846 50)"/>')
    b.append(txt_c(XB, "!", 871, 80, 38, "#262a63"))
    return "".join(b)

# ---------- Roch Island ----------
def hex_tile(cx, cy, r, top, side, icon, token, tcol="#3b2a1a"):
    b = [hexagon(cx, cy + 8, r, side), hexagon(cx, cy, r, top)]
    b.append(hexagon(cx, cy, r - 8, top, 'stroke="rgba(255,255,255,.22)" stroke-width="2"'))
    b.append(icon(cx, cy - 6))
    if token:
        b.append(circ(cx, cy + 22, 19, "#fff3dc"))
        red = token in (6, 8)
        b.append(txt_c(XB, str(token), cx, cy + 22, 21, "#c8352b" if red else "#3b2a1a"))
    return "".join(b)

def ic_tree(x, y):
    return "".join(poly([(x, y - 32 + i * 14 - 0), (x - 20 + i * 2, y - 12 + i * 14), (x + 20 - i * 2, y - 12 + i * 14)], c) for i, c in enumerate(("#1f6b2e", "#1f6b2e"))) + rect(x - 4, y + 4, 8, 8, 1, "#6a3f1d")
def ic_brick(x, y):
    return rect(x - 22, y - 20, 20, 12, 2, "#f0b394") + rect(x + 1, y - 20, 20, 12, 2, "#f0b394") + rect(x - 12, y - 5, 20, 12, 2, "#f0b394") + rect(x - 34, y - 5, 18, 12, 2, "#f0b394") + rect(x + 12, y - 5, 18, 12, 2, "#f0b394")
def ic_sheep(x, y):
    b = circ(x - 10, y - 8, 11, "#fff") + circ(x + 8, y - 12, 13, "#fff") + circ(x + 18, y - 2, 10, "#fff") + circ(x - 2, y, 14, "#fff") + circ(x - 18, y + 0, 9, "#fff")
    return b + circ(x - 25, y - 4, 7, "#2b2b3a")
def ic_wheat(x, y):
    b = ""
    for dx in (-17, 0, 17):
        b += line(x + dx, y + 14, x + dx, y - 14, "#9a6a12", 3.5)
        for k in range(3):
            yy = y - 20 + k * 9
            b += ell(x + dx - 5, yy, 3.6, 7, "#b8821a", 'transform="rotate(-30 %s %s)"' % (x + dx - 5, yy))
            b += ell(x + dx + 5, yy, 3.6, 7, "#b8821a", 'transform="rotate(30 %s %s)"' % (x + dx + 5, yy))
        b += ell(x + dx, y - 28, 3.6, 7, "#b8821a")
    return b
def ic_ore(x, y):
    return poly([(x - 26, y + 10), (x - 8, y - 20), (x + 6, y + 10)], "#5d6b86") + poly([(x - 2, y + 10), (x + 14, y - 12), (x + 28, y + 10)], "#6f7e9b") + poly([(x - 8, y - 20), (x - 14, y - 8), (x - 2, y - 8)], "#fff")

def house(x, y, col):
    pts = [(x - 15, y + 13), (x - 15, y - 3), (x, y - 17), (x + 15, y - 3), (x + 15, y + 13)]
    return poly(pts, col, 'stroke="#fff3dc" stroke-width="6" stroke-linejoin="round"') + poly(pts, col) + rect(x - 4, y + 3, 8, 10, 1, "#fff3dc")

def art_island():
    b = []
    R = 72
    dx, dy = math.sqrt(3) * R, 1.5 * R
    cx0, cy0 = 690, 214
    tiles = [
        (0, 0, ("#6fb64a", "#4e8c32"), ic_sheep, 8),
        (-dx, 0, ("#3f9a52", "#2c7640"), ic_tree, 5),
        (dx, 0, ("#f2c230", "#c9992a"), ic_wheat, 6),
        (-dx / 2, -dy, ("#d96a44", "#aa4a2d"), ic_brick, 9),
        (dx / 2, -dy, ("#8896b3", "#65738f"), ic_ore, 4),
        (-dx / 2, dy, ("#3f9a52", "#2c7640"), ic_tree, 10),
        (dx / 2, dy, ("#6fb64a", "#4e8c32"), ic_sheep, 11),
    ]
    b.append(hexagon(cx0, cy0 + 12, 238 * 0.0 + 190, "#0c5a74", 'transform="rotate(0)"') if False else "")
    for ox, oy, (top, side), ic, tok in tiles:
        b.append(hex_tile(round(cx0 + ox, 1), round(cy0 + oy, 1), R - 2, top, side, ic, tok))
    # settlements + roads on the board
    def road(x1, y1, x2, y2, col):
        return line(x1, y1, x2, y2, "#fff3dc", 15) + line(x1, y1, x2, y2, col, 8)
    vx, vy = round(cx0 + dx / 2, 1), round(cy0 - R / 2, 1)
    b.append(road(vx, vy, round(cx0, 1), round(cy0 - R, 1), "#d9363e"))
    b.append(house(vx, vy, "#d9363e"))
    ux, uy = round(cx0 - dx / 2, 1), round(cy0 + R / 2, 1)
    b.append(road(ux, uy, round(cx0, 1), round(cy0 + R, 1), "#2f6fd6"))
    b.append(house(ux, uy, "#2f6fd6"))
    return "".join(b)

# ---------- Know Your Roch ----------
def person(cx, base, s, skin, hair, shirt, style, face="smile"):
    b = []
    hy = base - 118 * s
    r = 40 * s
    if style == "long":
        b.append(rect(cx - r * 1.12, hy - r * 0.2, r * 2.24, r * 2.3, r * 0.9, hair))
    if style == "bun":
        b.append(circ(cx, hy - r * 1.08, r * 0.42, hair))
    b.append(rect(cx - 62 * s, base - 78 * s, 124 * s, 140 * s, 50 * s, shirt))
    b.append(rect(cx - 12 * s, hy + r * 0.7, 24 * s, 34 * s, 8 * s, skin))
    b.append(circ(cx, hy, r, skin))
    if style in ("short", "long", "bun"):
        b.append('<path d="M%s %s A%s %s 0 0 1 %s %s C%s %s %s %s %s %s C%s %s %s %s %s %sZ" fill="%s"/>' % (
            cx - r, hy + 2 * s, r, r, cx + r, hy + 2 * s, cx + r * 0.5, hy - r * 0.35, cx - r * 0.2, hy - r * 0.5, cx - r * 0.9, hy + r * 0.25,
            cx - r * 0.95, hy + r * 0.2, cx - r, hy + r * 0.1, cx - r, hy + 2 * s, hair))
    if style == "curly":
        for k in range(7):
            a = math.radians(200 + k * 23)
            b.append(circ(round(cx + r * 0.95 * math.cos(a), 1), round(hy + r * 0.95 * math.sin(a), 1), r * 0.3, hair))
        b.append(circ(cx, hy - r * 0.3, r * 0.82, hair))
        b.append(circ(cx, hy + 3 * s, r * 0.98, skin))
        b.append('<path d="M%s %s A%s %s 0 0 1 %s %s Z" fill="%s"/>' % (cx - r * 0.95, hy - 8 * s, r * 0.95, r * 0.7, cx + r * 0.95, hy - 8 * s, hair))
    if style == "bald":
        pass
    b.append(circ(cx - 14 * s, hy + 4 * s, 4.6 * s, "#2a1b2e")); b.append(circ(cx + 14 * s, hy + 4 * s, 4.6 * s, "#2a1b2e"))
    if face == "smile":
        b.append(stroke_path("M%s %s Q%s %s %s %s" % (cx - 11 * s, hy + 18 * s, cx, hy + 30 * s, cx + 11 * s, hy + 18 * s), "#2a1b2e", 3.6 * s))
    else:
        b.append(ell(cx, hy + 22 * s, 7 * s, 8 * s, "#2a1b2e"))
    b.append(circ(cx - 24 * s, hy + 16 * s, 6 * s, "#ff8e7a", 'opacity=".55"'))
    b.append(circ(cx + 24 * s, hy + 16 * s, 6 * s, "#ff8e7a", 'opacity=".55"'))
    return "".join(b)

def bubble(cx, cy, w, h, fill, label, lcol, size, tailside="down"):
    x, y = cx - w / 2, cy - h / 2
    tail = poly([(cx - 10, y + h - 2), (cx + 10, y + h - 2), (cx, y + h + 16)], fill)
    return rect(x, y, w, h, h / 2.6, fill) + tail + txt_c(XB, label, cx, cy, size, lcol)

def art_family():
    b = []
    b.append(poly([(715, 20), (775, 20), (860, 430), (630, 430)], "#ff8450", 'opacity=".55"'))
    b.append(person(530, 452, 1.0, "#c98b5e", "#2a1b2e", "#2cb1a1", "long"))
    b.append(person(872, 452, 1.0, "#ffd8b8", "#8a4b25", "#ffc933", "short"))
    b.append(person(628, 478, 0.9, "#8d5a3b", "#1c1424", "#fff3dc", "curly", "smile"))
    b.append(person(748, 476, 1.3, "#f5c9a0", "#d6742f", "#23305e", "bun"))
    b.append(bubble(748, 104, 96, 72, "#ffc933", "?", "#23305e", 52))
    b.append(bubble(530, 236, 66, 52, "#fff3dc", "7", "#23305e", 34))
    b.append(bubble(872, 236, 66, 52, "#fff3dc", "5", "#23305e", 34))
    return "".join(b)

# ---------- Roch-a-Doodle ----------
def art_doodle():
    b = []
    b.append(ell(700, 402, 150, 11, "#9c1f52"))
    # sticky prompt (left-top)
    sticky = [rect(-6, 6, 124, 110, 8, "#9c1f52"), rect(-12, 0, 124, 110, 8, "#ffd23f")]
    for i, wd in enumerate((84, 64, 76)):
        sticky.append(rect(8, 24 + i * 24, wd, 10, 5, "#c18a12"))
    b.append(g(sticky, "translate(500 52) rotate(-9 50 55)"))
    # drawing card
    card = [rect(4, 8, 214, 262, 16, "#9c1f52"), rect(0, 0, 214, 262, 16, "#fff6e3")]
    card.append(rect(14, 14, 186, 186, 10, "#ffffff"))
    ink = "#2b2a6b"
    card.append(stroke_path("M62 140 C52 108 66 78 107 76 C148 78 160 108 150 140 C140 168 76 168 62 140Z", ink, 7))
    card.append(stroke_path("M66 100 L60 64 L88 84 M148 100 L156 64 L128 84", ink, 7))
    card.append(circ(88, 112, 6, ink)); card.append(circ(128, 112, 6, ink))
    card.append(stroke_path("M100 130 L107 138 L114 130 Z", ink, 5))
    card.append(stroke_path("M107 138 Q98 150 88 146 M107 138 Q116 150 126 146", ink, 5))
    card.append(stroke_path("M60 128 L30 120 M60 140 L28 144 M154 128 L184 120 M154 140 L186 144", ink, 5))
    card.append(rect(14, 214, 120, 11, 5.5, "#d4c7a9")); card.append(rect(14, 236, 84, 11, 5.5, "#d4c7a9"))
    b.append(g(card, "translate(588 122) rotate(4 107 131)"))
    # guess bubble (right-top)
    gb = [rect(5, 6, 150, 96, 24, "#9c1f52"), rect(0, 0, 150, 96, 24, "#7ee0d0"), poly([(34, 90), (64, 90), (30, 124)], "#7ee0d0")]
    gb.append(txt_c(XB, "?", 75, 46, 56, "#1f2a6b"))
    b.append(g(gb, "translate(770 40) rotate(6 75 48)"))
    # arrows between steps
    b.append(stroke_path("M600 175 C606 200 600 222 590 242", "#fff6e3", 5, 'stroke-dasharray="2 12"'))
    b.append(stroke_path("M812 238 C826 210 826 190 818 168", "#fff6e3", 5, 'stroke-dasharray="2 12"'))
    # pencil
    pen = [poly([(0, 0), (22, 0), (22, 170), (11, 196), (0, 170)], "#ffd23f"), rect(0, 0, 22, 170, 0, "#ffd23f")]
    pen = [rect(0, 28, 22, 150, 0, "#ffd23f"), rect(11, 28, 11, 150, 0, "#f2b632"), rect(0, 0, 22, 34, 6, "#ff8fb0"), rect(0, 30, 22, 12, 0, "#c9c9d6"),
           poly([(0, 178), (22, 178), (11, 206)], "#f5d6a8"), poly([(6.5, 196), (15.5, 196), (11, 206)], "#2b2a6b")]
    b.append(g(pen, "translate(822 210) rotate(-38 11 100)"))
    return "".join(b)

# ---------- Rochasaurus Rex ----------
def art_rex():
    B, D, L, Y, K = "#6bd77a", "#3da95a", "#e2f6b0", "#ffd23f", "#0f3a30"
    b = []
    b.append(ell(705, 408, 190, 14, "#07392c"))
    # spikes first (behind everything)
    def spike(x, y, ang, s=1.0):
        return '<polygon points="-15,8 0,-30 15,8" fill="%s" transform="translate(%s %s) rotate(%s) scale(%s)"/>' % (Y, x, y, ang, s)
    for th in (118, 100, 82, 64, 46):
        t = math.radians(th)
        b.append(spike(round(700 + 108 * math.cos(t), 1), round(262 - 98 * math.sin(t), 1), 90 - th, 1.0 + (th == 82) * 0.1))
    for (x, y, a, s) in ((828, 250, 62, 0.85), (860, 285, 66, 0.75), (888, 322, 70, 0.65)):
        b.append(spike(x, y, a, s))
    # tail
    b.append('<path d="M780 225 C850 220 905 275 925 360 C880 330 835 335 770 338Z" fill="%s"/>' % B)
    b.append('<path d="M780 300 C840 300 880 315 912 340 C870 328 830 335 770 338Z" fill="%s"/>' % D)
    # far leg
    b.append('<path d="M742 300 C792 300 806 346 788 380 L816 392 C826 400 816 410 794 410 L738 410 C726 410 726 398 738 394 L748 380 C730 350 730 306 742 300Z" fill="%s"/>' % D)
    # body + neck
    b.append(ell(700, 268, 112, 100, B))
    b.append(ell(632, 205, 64, 78, B))
    b.append(ell(646, 296, 62, 78, L))
    # near leg
    b.append('<path d="M668 318 C722 312 742 360 722 388 L750 398 C762 406 752 414 730 414 L668 414 C654 414 654 402 668 398 L678 388 C654 362 650 322 668 318Z" fill="%s"/>' % B)
    b.append('<path d="M700 396 L704 410 M722 396 L728 410" stroke="%s" stroke-width="3.5" stroke-linecap="round"/>' % D)
    # head
    b.append('<path d="M472 172 C462 136 500 98 558 94 C622 90 664 126 658 178 C654 214 626 232 586 230 L500 218 C484 214 476 194 472 172Z" fill="%s"/>' % B)
    b.append('<path d="M482 194 C520 208 572 210 618 192 C628 210 614 228 586 230 L500 218 C490 214 484 206 482 194Z" fill="%s"/>' % L)
    for x in (506, 534, 562, 590):
        b.append(poly([(x, 197 + (x - 482) * 0.02 + 6), (x + 14, 202 + (x - 482) * 0.03), (x + 6, 217 + (x - 482) * 0.02 - 2)], "#ffffff") if False else poly([(x, 200 + (x - 506) * 0.01), (x + 15, 200 + (x - 506) * 0.01 + 2), (x + 7, 214)], "#ffffff"))
    b.append(stroke_path("M482 191 C520 206 572 208 618 190", K, 5))
    b.append(ell(498, 150, 6, 4.5, K))
    b.append(circ(588, 130, 22, "#ffffff")); b.append(circ(581, 133, 12, K)); b.append(circ(577, 128, 4.5, "#ffffff"))
    b.append(stroke_path("M562 104 Q590 92 616 108", K, 7))
    b.append(circ(626, 174, 12, "#ff8fa3"))
    # arm + mic
    b.append(line(612, 268, 584, 296, D, 20))
    b.append(line(552, 252, 586, 302, "#2d3a4a", 13))
    b.append(circ(548, 244, 21, "#3b4a5c"))
    b.append(stroke_path("M532 238 H564 M533 250 H563 M548 224 V264", "#56677d", 3))
    b.append(rect(532, 255, 32, 7, 3, Y, 'transform="rotate(35 548 258)"'))
    b.append(circ(584, 300, 13, D))
    # answer cards A / B
    b.append(bubble(766, 62, 72, 56, "#ffd23f", "A", "#0f3a30", 34))
    b.append(bubble(872, 62, 72, 56, "#ffffff", "B", "#0f3a30", 34))
    b.append(circ(819, 52, 21, "#ff5d8f")); b.append(txt_c(XB, "VS", 819, 52, 17, "#ffffff"))
    return g(b, "translate(34 25) scale(.94)")

GAMES = {
    "poker": dict(
        bg="#0e4a2c", disc="#15663c", shadow="#06311c", pill="#07311d", kicker="NO-LIMIT HOLD'EM", kc="#f2b632",
        lines=[("ROCH 'EM", 1.0)], players="2–10 PLAYERS", art=art_poker,
        deco=[("plus", 470, 52, 20, "#1c7c49"), ("dot", 890, 392, 7, "#1c7c49"), ("ring", 478, 392, 9, "#1c7c49"), ("plus", 900, 190, 16, "#1c7c49")]),
    "cluck": dict(
        bg="#262a63", disc="#343a85", shadow="#14173f", pill="#161a47", kicker="BLUFFING TRIVIA", kc="#f2b632",
        lines=[("TRUTH", 1.0), ("OR CLUCK", 1.0)], players="2–10 PLAYERS", art=art_cluck,
        deco=[("plus", 470, 392, 18, "#4a52a8"), ("dot", 892, 150, 7, "#4a52a8"), ("ring", 900, 330, 9, "#4a52a8"), ("plus", 590, 40, 14, "#4a52a8")]),
    "island": dict(
        bg="#0b6280", disc="#117797", shadow="#053f55", pill="#053f55", kicker="BUILD · TRADE · SETTLE", kc="#ffd36b",
        lines=[("ROCH", 1.0), ("ISLAND", 1.0)], players="3–4 PLAYERS", art=art_island,
        deco=[("plus", 470, 56, 18, "#2993b0"), ("dot", 890, 60, 7, "#2993b0"), ("ring", 480, 388, 9, "#2993b0"), ("plus", 892, 392, 16, "#2993b0")]),
    "family": dict(
        bg="#d9501f", disc="#ea6a34", shadow="#8c2e0d", pill="#8c2e0d", kicker="HOT-SEAT GUESSING", kc="#ffe08a",
        lines=[("KNOW YOUR", 0.5), ("ROCH", 1.0)], players="2–10 PLAYERS", art=art_family,
        deco=[("plus", 480, 60, 18, "#f58a5b"), ("dot", 890, 40, 7, "#f58a5b"), ("ring", 478, 330, 9, "#f58a5b"), ("plus", 896, 250, 14, "#f58a5b")]),
    "doodle": dict(
        bg="#c8326b", disc="#d94f84", shadow="#7a1440", pill="#7a1440", kicker="DRAW · PASS · GUESS", kc="#ffe08a",
        lines=[("ROCH-A-", 0.62), ("DOODLE", 1.0)], players="3–12 PLAYERS", art=art_doodle,
        deco=[("plus", 476, 392, 18, "#e87aa3"), ("dot", 892, 392, 7, "#e87aa3"), ("ring", 880, 212, 9, "#e87aa3"), ("plus", 490, 190, 14, "#e87aa3")]),
    "rex": dict(
        bg="#0f6b53", disc="#178568", shadow="#073d30", pill="#073d30", kicker="PARTY QUIP GAME", kc="#ffd23f",
        lines=[("ROCHASAURUS", 0.4), ("REX", 1.0)], players="3–10 PLAYERS", art=art_rex,
        deco=[("plus", 470, 392, 18, "#36a080"), ("dot", 492, 52, 7, "#36a080"), ("ring", 900, 230, 9, "#36a080"), ("plus", 905, 400, 14, "#36a080")]),
}

def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    for key, c in GAMES.items():
        s = frame(c["bg"], c["disc"], c["shadow"], c["kicker"], c["kc"], c["lines"], c["players"], c["art"](), c["deco"], c["pill"])
        open(os.path.join(outdir, key + ".svg"), "w").write(s)

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(__file__), "..")
    build(os.path.join(root, "public", "covers"))
    print("covers written")
