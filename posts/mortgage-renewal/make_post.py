"""Renders the 'mortgage renewal' post as one 1080x1350 image."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gifted-down-payment"))
from style import *

HERE = os.path.dirname(os.path.abspath(__file__))
MUTED = (110, 120, 140)

def calendar_icon(im, cx, cy, s):
    """Calendar page with a house and a renewal circle-arrow."""
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([cx - s, cy - s * .8 + P(16), cx + s, cy + s + P(16)], P(28), fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(16))))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx - s, cy - s * .8, cx + s, cy + s], P(28), fill=WHITE)
    d.rounded_rectangle([cx - s, cy - s * .8, cx + s, cy - s * .3], P(28), fill=CORAL)
    d.rectangle([cx - s, cy - s * .5, cx + s, cy - s * .3], fill=CORAL)
    for rx in (cx - s * .5, cx + s * .5):  # rings
        d.rounded_rectangle([rx - s * .08, cy - s * .98, rx + s * .08, cy - s * .62], P(8), fill=NAVY)
    d.text((cx, cy - s * .5), "RENEWAL", font=F("Black", s / SS * .18), fill=WHITE, anchor="mm")
    # small house in the middle
    hs = s * .42; hy = cy + s * .3
    d.polygon([(cx, hy - hs), (cx - hs * 1.05, hy - hs * .05), (cx + hs * 1.05, hy - hs * .05)], fill=AMBER)
    d.rectangle([cx - hs * .75, hy - hs * .1, cx + hs * .75, hy + hs * .85], fill=NAVY)
    d.rectangle([cx - hs * .2, hy + hs * .35, cx + hs * .2, hy + hs * .85], fill=AMBER)
    # renewal arrow badge
    bx, by, br = cx + s * .95, cy + s * .85, s * .38
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=GREEN)
    ar = br * .55
    d.arc([bx - ar, by - ar, bx + ar, by + ar], 40, 320, fill=WHITE, width=max(4, int(br * .16)))
    ang = math.radians(40); ex, ey = bx + ar * math.cos(ang), by + ar * math.sin(ang)
    t = br * .28
    d.polygon([(ex + t, ey - t * .2), (ex - t * .7, ey - t * .5), (ex - t * .1, ey + t * .9)], fill=WHITE)
    for sx, sy, ss, c in ((cx - s * 1.35, cy - s * .55, s * .13, AMBER), (cx + s * 1.3, cy - s * .7, s * .1, WHITE),
                          (cx - s * 1.25, cy + s * .7, s * .09, GREEN)):
        sparkle(d, sx, sy, ss, c)

im = background(); d = ImageDraw.Draw(im)
chip(d, P(70), P(70), "MORTGAGE TIPS", size=26)
rich_lines(d, P(70), P(165), [[("Mortgage renewal", WHITE)], [("coming up?", WHITE)],
                               [("Don't just sign!", AMBER)]], 66, 80)
calendar_icon(im, P(880), P(280), P(115))
d = ImageDraw.Draw(im)

# --- card 1: what to check (2x2) ---
y0, y1 = P(470), P(790)
shadow_card(im, (P(70), y0, W - P(70), y1), 34, WHITE + (255,), blur=18, off=10, alpha=100)
d = ImageDraw.Draw(im)
d.text((P(110), y0 + P(55)), "Before you sign, ", font=F("ExtraBold", 40), fill=NAVY, anchor="lm")
tx = P(110) + d.textlength("Before you sign, ", font=F("ExtraBold", 40))
d.text((tx, y0 + P(55)), "review:", font=F("ExtraBold", 40), fill=(225, 150, 0), anchor="lm")
items = [("Your rate", "compare it with other lenders"), ("Your term", "fixed or variable, and how long"),
         ("Your payment", "and remaining amortization"), ("Your goals", "renos, debts or moving soon?")]
for i, (a, b) in enumerate(items):
    cx = P(110) + (i % 2) * P(440); cy = y0 + P(128) + (i // 2) * P(105)
    check(d, cx + P(26), cy + P(16), P(26))
    d.text((cx + P(70), cy - P(12)), a, font=F("ExtraBold", 31), fill=NAVY)
    d.text((cx + P(70), cy + P(28)), b, font=F("Medium", 24), fill=MUTED)

# --- card 2: timing steps ---
y0, y1 = P(820), P(1150)
shadow_card(im, (P(70), y0, W - P(70), y1), 34, WHITE + (255,), blur=18, off=10, alpha=100)
d = ImageDraw.Draw(im)
d.text((P(110), y0 + P(55)), "Smart renewal plan:", font=F("ExtraBold", 40), fill=NAVY, anchor="lm")
steps = [("Start about 4 months early", "Many lenders can hold a rate for up to 120 days."),
         ("Shop around", "Your lender's first offer isn't always the best."),
         ("Talk to an advisor", "Switching at renewal often costs little or nothing.")]
for i, (a, b) in enumerate(steps):
    cy = y0 + P(130) + i * P(78)
    d.ellipse([P(110), cy - P(26), P(162), cy + P(26)], fill=AMBER)
    d.text((P(136), cy), str(i + 1), font=F("Black", 30), fill=NAVY, anchor="mm")
    d.text((P(185), cy - P(4)), a, font=F("ExtraBold", 31), fill=NAVY, anchor="ls")
    d.text((P(185), cy + P(4)), b, font=F("Medium", 25), fill=MUTED, anchor="lt")

# --- CTA ---
y0 = P(1180); d.rounded_rectangle([P(70), y0, W - P(70), y0 + P(100)], P(50), fill=AMBER)
bx, by = P(140), y0 + P(50)
d.rounded_rectangle([bx - P(30), by - P(23), bx + P(30), by + P(17)], P(12), fill=NAVY)
d.polygon([(bx - P(12), by + P(15)), (bx - P(23), by + P(32)), (bx + P(2), by + P(15))], fill=NAVY)
for k in (-1, 0, 1): d.ellipse([bx + k * P(15) - P(4), by - P(7), bx + k * P(15) + P(4), by + P(1)], fill=AMBER)
d.text((P(195), by), "Renewing soon? Send me a message!", font=F("ExtraBold", 36), fill=NAVY, anchor="lm")

d.text((W / 2, H - P(32)), "Every lender's policy is different. Speak with an advisor about your situation.",
       font=F("Medium", 20), fill=GREY, anchor="mm")
im.convert("RGB").resize((W // SS, H // SS), Image.LANCZOS).save(os.path.join(HERE, "mortgage-renewal-post.jpg"), quality=95)
print("done")
