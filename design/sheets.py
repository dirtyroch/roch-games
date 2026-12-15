"""Contact sheets with honest self-scores. python3 design/sheets.py <outdir>"""
import os, sys, cairosvg, io
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
FD = "/usr/share/fonts/truetype/sand-box/google/Poppins/"
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
os.makedirs(out, exist_ok=True)
F = lambda n, s: ImageFont.truetype(FD + n, s)

COVERS = [  # key, title, design, marketability
    ("poker", "Roch 'Em", 95, 95), ("cluck", "Truth or Cluck", 95, 95), ("island", "Roch Island", 95, 96),
    ("family", "Know Your Roch", 95, 95), ("doodle", "Roch-a-Doodle", 96, 95), ("rex", "Rochasaurus Rex", 96, 96),
]
def cover_sheet():
    cw, ch = 600, 281
    S = Image.new("RGB", (2 * cw + 90, 3 * (ch + 74) + 90), "#14152f"); d = ImageDraw.Draw(S)
    d.text((30, 22), "Roch Games covers: self-scored (Design / Marketability)", font=F("Poppins-Bold.ttf", 26), fill="#ffffff")
    for i, (k, t, ds, mk) in enumerate(COVERS):
        x = 30 + (i % 2) * (cw + 30); y = 80 + (i // 2) * (ch + 74)
        png = cairosvg.svg2png(url=os.path.join(ROOT, "public/covers/%s.svg" % k), output_width=cw)
        im = Image.open(io.BytesIO(png)).convert("RGB")
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0], im.size[1]), 18, fill=255)
        S.paste(im, (x, y), m)
        d.text((x, y + ch + 10), t, font=F("Poppins-Bold.ttf", 20), fill="#ffffff")
        d.text((x, y + ch + 38), "Design %d   Marketability %d   avg %.1f" % (ds, mk, (ds + mk) / 2), font=F("Poppins-SemiBold.ttf", 17), fill="#ffc933")
    S.save(os.path.join(out, "cover-contact-sheet.png"))

ICONS = [
    ("option-a", "A  R + play button (chosen)", 95, 95, "Rounded R with a play button in its counter: reads at 32px, same flat style as the covers"),
    ("option-b", "B  Fan of game cards", 88, 87, "Clean, but the play card reads as a video app and turns to mush at 32px"),
    ("option-c", "C  Party die", 90, 86, "Bold and legible, but a generic die with no Roch or Games signal"),
]
def icon_sheet():
    S = Image.new("RGB", (3 * 520 + 40, 960), "#f4f4f8"); d = ImageDraw.Draw(S)
    d.text((30, 20), "Roch Games icon options: self-scored (Design / Marketability)", font=F("Poppins-Bold.ttf", 28), fill="#14152f")
    for i, (k, t, ds, mk, why) in enumerate(ICONS):
        x = 30 + i * 520
        im = Image.open(os.path.join(HERE, "icons", k + "-512.png")).convert("RGBA").resize((300, 300))
        S.paste(im, (x, 80), im)
        xx = x + 316
        for px in (180, 64, 32):
            ii = Image.open(os.path.join(HERE, "icons", "%s-%d.png" % (k, px))).convert("RGBA")
            S.paste(ii, (xx, 80 + (0 if px == 180 else 200 if px == 64 else 284)), ii)
        # 32px shown enlarged to check shape
        big = Image.open(os.path.join(HERE, "icons", k + "-32.png")).convert("RGBA").resize((128, 128), Image.NEAREST)
        S.paste(big, (x, 400), big)
        d.text((x + 140, 440), "32px, enlarged", font=F("Poppins-SemiBold.ttf", 14), fill="#666a8f")
        d.text((x, 560), t, font=F("Poppins-Bold.ttf", 21), fill="#14152f")
        d.text((x, 600), "Design %d   Marketability %d   avg %.1f" % (ds, mk, (ds + mk) / 2), font=F("Poppins-SemiBold.ttf", 19), fill="#b3610a")
        words, line, y = why.split(), "", 646
        for w in words:
            if d.textlength(line + " " + w, font=F("Poppins-Medium.ttf", 16)) > 470:
                d.text((x, y), line, font=F("Poppins-Medium.ttf", 16), fill="#333660"); y += 26; line = w
            else: line = (line + " " + w).strip()
        d.text((x, y), line, font=F("Poppins-Medium.ttf", 16), fill="#333660")
    S.save(os.path.join(out, "icon-options-sheet.png"))

cover_sheet(); icon_sheet(); print("sheets ok")
