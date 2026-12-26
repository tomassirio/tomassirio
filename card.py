"""Draws trainer-card.svg. Edit the text below, then (needs Pillow):

curl -LO https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/PressStart2P-Regular.ttf
curl -LO https://raw.githubusercontent.com/tomassirio/PPPPv2/HEAD/docs/screenshots/game/intro.png
python3 card.py PressStart2P-Regular.ttf intro.png
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

SOFT = "#734a29"   # descriptions
NAME = "TOMAS SIRIO"
INFO = [("FROM", "Argentina"), ("HOME", "Gouda"), ("JOB", "Backend, BUX"), ("LIKES", "Walking")]
GAMES = [("PPPP", "One shared save", [("RED", "#d62828")]),
         ("PPPPv2", "A Game Boy each", [("GOLD", "#b07d10"), ("SILVER", "#77808a"), ("CRYSTAL", "#1f93a8")]),
         ("PPPPv3", "Magma vs Aqua", [("RUBY", "#c2213a"), ("SAPPHIRE", "#2b59c3"), ("EMERALD", "#1a8a4a")])]
OTHERS = [("WANDERER", "Tracks walks"), ("TURING PI", "Home cluster"), ("CHIP8-KT", "Tiny emulator")]

FONT = ImageFont.truetype(sys.argv[1], 8)
shot = Image.open(sys.argv[2]).convert("RGB").resize((160, 144), 0)   # back to native Game Boy pixels
WHITE = shot.getpixel((2, 2)); CLEAR = (255, 0, 255)
top = shot.crop((0, 0, 160, 92))
sprite = top.crop(ImageChops.difference(top, Image.new("RGB", top.size, WHITE)).getbbox())
W, H = 240, 248
im = Image.new("RGB", (W, H), WHITE)

def text(x, y, s, c="#000000"):
    m = Image.new("1", (8*len(s), 10)); ImageDraw.Draw(m).text((0, 0), s, fill=1, font=FONT)
    assert x + m.width <= W - 12, f"text runs off the card: {s}"
    im.paste(c, (x, y), m)

def box(y, h):
    t = lambda x, yy: shot.crop((x, yy, x+8, yy+8))
    for x in range(8, W-8, 8): im.paste(t(72, 96), (x, y)); im.paste(t(72, 136), (x, y+h-8))
    for yy in range(y+8, y+h-8, 8): im.paste(t(0, 112), (0, yy)); im.paste(t(152, 112), (W-8, yy))
    for x, sx in ((0, 0), (W-8, 152)): im.paste(t(sx, 96), (x, y)); im.paste(t(sx, 136), (x, y+h-8))

def runs(img):
    paths = {}
    for y in range(img.height):
        x = 0
        while x < img.width:
            c, s = img.getpixel((x, y)), x
            while x < img.width and img.getpixel((x, y)) == c: x += 1
            if c != CLEAR: paths.setdefault(c, []).append(f"M{s} {y}h{x-s}v1h{s-x}z")
    return "".join(f'<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(d)}"/>' for (r, g, b), d in paths.items())

box(0, 88); box(88, 96); box(184, 64)
for p in [(0, 0), (W-1, 0), (0, 88), (W-1, 88), (0, 184), (W-1, 184), (0, H-1), (W-1, H-1)]:
    if im.getpixel(p) == WHITE: ImageDraw.floodfill(im, p, CLEAR)   # only outside the frames
assert im.getpixel((20, 12)) == WHITE, "flood fill leaked into a box"
text(28, 14, NAME)
for i, (k, v) in enumerate(INFO): text(28, 30 + i*12, k); text(76, 30 + i*12, v, SOFT)
im.paste(sprite, (W - 18 - sprite.width, 44 - sprite.height//2))
for i, (n, d, vers) in enumerate(GAMES):
    y = 101 + i*25; text(28, y, n); text(92, y, d, SOFT); x = 28
    for v, c in vers: text(x, y + 11, v, c); x += 8*len(v) + 8
for i, (n, d) in enumerate(OTHERS): text(28, 197 + i*14, n); text(112, 197 + i*14, d, SOFT)

names = ". Projects: " + ", ".join(f"{n} ({d})" for n, d in [g[:2] for g in GAMES] + OTHERS)
open("trainer-card.svg", "w").write(
 f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W*3}" height="{H*3}" shape-rendering="crispEdges" role="img"><title>Trainer card. {NAME}. {". ".join(f"{k.capitalize()}: {v}" for k, v in INFO)}{names}</title>'
 '<style>.c{animation:c 4.5s step-end infinite}@keyframes c{33.33%{transform:translateY(25px)}66.66%{transform:translateY(50px)}}@media(prefers-reduced-motion:reduce){.c{animation:none}}</style>'
 + runs(im) + '<path class="c" d="M17 101h1v7h-1zM18 102h1v5h-1zM19 103h1v3h-1zM20 104h1v1h-1z"/></svg>')
