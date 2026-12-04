"""Shared drawing helpers for the gifted down payment post (navy/amber brand style)."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
SS = 2                       # supersample factor
W, H = 1080 * SS, 1350 * SS
FONT = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FONT + f"Inter-{w}.otf", int(s * SS))
def P(v): return int(v * SS)

NAVY = (11, 37, 69); NAVY2 = (20, 58, 104); AMBER = (255, 183, 3); GREEN = (46, 196, 140)
WHITE = (255, 255, 255); CORAL = (255, 107, 107); GREY = (160, 170, 185); INK = (30, 40, 60)

def background():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):  # vertical gradient
        t = y / H
        c = tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    g.ellipse([P(620), P(-180), P(1320), P(520)], fill=(70, 130, 220, 70))
    g.ellipse([P(-300), P(950), P(400), P(1650)], fill=GREEN + (32,))
    glow = glow.filter(ImageFilter.GaussianBlur(P(60)))
    im = im.convert("RGBA"); im.alpha_composite(glow)
    return im

def shadow_card(base, box, r, fill, blur=24, off=14, alpha=110):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + P(off), x1, y1 + P(off)], P(r), fill=(0, 0, 0, alpha))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(blur))))
    ImageDraw.Draw(base).rounded_rectangle(box, P(r), fill=fill)

def chip(d, x, y, text, fg=AMBER, size=30):
    f = F("ExtraBold", size); tw = d.textlength(text, font=f)
    h = P(size * 1.9); pad = P(28)
    d.rounded_rectangle([x, y, x + tw + 2 * pad, y + h], h // 2, outline=fg, width=P(4))
    d.text((x + pad, y + h / 2), text, font=f, fill=fg, anchor="lm")

def check(d, cx, cy, r, bg=GREEN):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=WHITE, width=max(4, int(r // 4)), joint="curve")

def rich_lines(d, x, y, lines, size, lh, center=False, weight="ExtraBold"):
    """lines: list of [(text, colour), ...]."""
    f = F(weight, size)
    for i, segs in enumerate(lines):
        total = sum(d.textlength(t, font=f) for t, _ in segs)
        cx = (W - total) / 2 if center else x
        for t, c in segs:
            d.text((cx, y + i * P(lh)), t, font=f, fill=c)
            cx += d.textlength(t, font=f)

def footer(d, page):
    f = F("Bold", 26)
    d.text((P(80), H - P(70)), "Mortgage Tips", font=f, fill=GREY, anchor="lm")
    for i in range(3):
        cx = W - P(170) + i * P(40)
        d.ellipse([cx - P(9), H - P(79), cx + P(9), H - P(61)], fill=AMBER if i == page else (90, 110, 140))

def sparkle(d, cx, cy, s, col):
    d.polygon([(cx, cy - s), (cx + s * .25, cy - s * .25), (cx + s, cy), (cx + s * .25, cy + s * .25),
               (cx, cy + s), (cx - s * .25, cy + s * .25), (cx - s, cy), (cx - s * .25, cy - s * .25)], fill=col)

def gift_house(im, cx, cy, s):
    """House wrapped like a present, with a bow on the roof."""
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - s * 1.15, cy + s * .95, cx + s * 1.15, cy + s * 1.15], fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(14))))
    d = ImageDraw.Draw(im)
    bx0, bx1, by0, by1 = cx - s * .82, cx + s * .82, cy - s * .1, cy + s * 1.05
    d.rounded_rectangle([bx0, by0, bx1, by1], P(16), fill=WHITE)                     # walls
    d.polygon([(cx, cy - s * .95), (cx - s * 1.05, cy + s * .02), (cx + s * 1.05, cy + s * .02)], fill=AMBER)  # roof
    d.rectangle([cx + s * .45, cy - s * .78, cx + s * .65, cy - s * .35], fill=AMBER)  # chimney
    # windows + door
    for wx in (cx - s * .58, cx + s * .26):
        d.rounded_rectangle([wx, cy + s * .12, wx + s * .32, cy + s * .42], P(6), fill=(190, 220, 245))
    d.rounded_rectangle([cx - s * .17, cy + s * .55, cx + s * .17, by1], P(10), fill=NAVY)
    d.ellipse([cx + s * .07, cy + s * .8, cx + s * .12, cy + s * .85], fill=AMBER)
    # ribbon
    rw = s * .13
    d.rectangle([bx0, cy + s * .44, bx1, cy + s * .44 + rw], fill=CORAL)
    d.polygon([(cx - rw / 2, cy - s * .95 + rw), (cx + rw / 2, cy - s * .95 + rw), (cx + rw / 2, by0), (cx - rw / 2, by0)], fill=CORAL)
    # bow
    top = cy - s * .95
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * s * .05 - (s * .42 if sgn < 0 else 0), top - s * .32,
                   cx + sgn * s * .05 + (s * .42 if sgn > 0 else 0), top + s * .05], fill=CORAL)
        d.ellipse([cx + sgn * s * .14 - (s * .22 if sgn < 0 else 0), top - s * .22,
                   cx + sgn * s * .14 + (s * .22 if sgn > 0 else 0), top - s * .05], fill=(230, 80, 85))
        d.polygon([(cx, top), (cx + sgn * s * .25, top + s * .38), (cx + sgn * s * .1, top + s * .36)], fill=CORAL)
    d.ellipse([cx - s * .1, top - s * .18, cx + s * .1, top + s * .02], fill=(230, 80, 85))
    # heart tag
    hx, hy, hs = cx - s * 1.05, cy + s * .55, s * .2
    d.ellipse([hx - hs, hy - hs * .7, hx, hy + hs * .3], fill=CORAL)
    d.ellipse([hx, hy - hs * .7, hx + hs, hy + hs * .3], fill=CORAL)
    d.polygon([(hx - hs * .97, hy - hs * .05), (hx + hs * .97, hy - hs * .05), (hx, hy + hs * 1.05)], fill=CORAL)
    for sx, sy, ss, c in ((cx + s * 1.25, cy - s * .7, s * .14, AMBER), (cx - s * 1.3, cy - s * .45, s * .1, WHITE),
                          (cx + s * 1.15, cy + s * .35, s * .08, GREEN)):
        sparkle(d, sx, sy, ss, c)

def save(im, name):
    im.convert("RGB").resize((W // SS, H // SS), Image.LANCZOS).save(os.path.join(OUT, name), quality=95)

