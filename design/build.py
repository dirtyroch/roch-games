"""Build every site asset from the design sources.
python3 design/build.py  -> public/covers/*.svg + *.webp, public/icons/*, public/fonts/*"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import cairosvg
from PIL import Image
import covers, icons

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PUB = os.path.join(ROOT, "public")

def build_covers():
    d = os.path.join(PUB, "covers"); covers.build(d)
    for k in covers.GAMES:
        svg = open(os.path.join(d, k + ".svg")).read().encode()
        cairosvg.svg2png(bytestring=svg, write_to="/tmp/c.png", output_width=920)
        Image.open("/tmp/c.png").convert("RGB").save(os.path.join(d, k + ".webp"), "WEBP", quality=88, method=6)
    # social share image: the featured cover on the brand indigo
    cairosvg.svg2png(bytestring=open(os.path.join(d, "rex.svg")).read().encode(), write_to="/tmp/c2.png", output_width=1200)
    og = Image.new("RGB", (1200, 630), "#2b2f86"); c = Image.open("/tmp/c2.png").convert("RGB")
    og.paste(c, (0, (630 - c.height) // 2)); og.save(os.path.join(d, "og.png"), optimize=True)

def build_icons():
    d = os.path.join(PUB, "icons")
    full = icons.opt_a(rounded=False).encode()      # full-bleed: Apple + maskable
    rnd = icons.opt_a(rounded=True).encode()        # rounded: favicon, header, any
    small = icons.opt_a(rounded=True, disc=False).encode()
    open(os.path.join(d, "icon.svg"), "wb").write(full)
    open(os.path.join(d, "logo.svg"), "wb").write(rnd)
    open(os.path.join(d, "favicon.svg"), "wb").write(small)
    cairosvg.svg2png(bytestring=rnd, write_to=os.path.join(d, "icon-512.png"), output_width=512)
    cairosvg.svg2png(bytestring=rnd, write_to=os.path.join(d, "icon-192.png"), output_width=192)
    cairosvg.svg2png(bytestring=full, write_to=os.path.join(d, "icon-maskable-512.png"), output_width=512)
    cairosvg.svg2png(bytestring=full, write_to=os.path.join(d, "apple-touch-icon.png"), output_width=180)
    cairosvg.svg2png(bytestring=small, write_to=os.path.join(d, "favicon-32.png"), output_width=32)

def build_fonts():
    d = os.path.join(PUB, "fonts"); os.makedirs(d, exist_ok=True)
    G = "/usr/share/fonts/truetype/sand-box/google/"
    jobs = [(G + "Poppins/Poppins-ExtraBold.ttf", "poppins-800.woff2"),
            (G + "Poppins/Poppins-Bold.ttf", "poppins-700.woff2"),
            (G + "Plus Jakarta Sans/PlusJakartaSans-VariableFont_wght.ttf", "jakarta.woff2")]
    for src, out in jobs:
        subprocess.check_call(["pyftsubset", src, "--unicodes=U+0020-007E,U+00A0-00FF,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2026,U+2192,U+2190,U+00B7",
                               "--flavor=woff2", "--layout-features=kern,liga,calt", "--output-file=" + os.path.join(d, out)])

if __name__ == "__main__":
    build_covers(); build_icons()
    if "--fonts" in sys.argv: build_fonts()
    print("built")
