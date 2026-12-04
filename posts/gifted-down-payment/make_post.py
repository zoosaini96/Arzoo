"""Renders the 'gifted down payment' carousel (3 slides, 1080x1350)."""
from style import *

# ---------- slide 1: cover ----------
im = background(); d = ImageDraw.Draw(im)
chip(d, P(80), P(90), "MORTGAGE TIPS")
rich_lines(d, P(80), P(220), [[("Family helping", WHITE)], [("with your", WHITE)],
                               [("down payment?", AMBER)]], 96, 112)
gift_house(im, P(540), P(890), P(205))
d = ImageDraw.Draw(im)
f = F("ExtraBold", 38); txt = "What your lender needs to see"
tw = d.textlength(txt, font=f); bw = tw + P(150); x0 = (W - bw) / 2; y0 = P(1160)
d.rounded_rectangle([x0, y0, x0 + bw, y0 + P(84)], P(42), fill=WHITE)
d.text((x0 + P(45), y0 + P(42)), txt, font=f, fill=NAVY, anchor="lm")
ax = x0 + bw - P(65); ay = y0 + P(42)
d.line([(ax - P(18), ay), (ax + P(14), ay)], fill=AMBER, width=P(7))
d.polygon([(ax + P(24), ay), (ax + P(6), ay - P(16)), (ax + P(6), ay + P(16))], fill=AMBER)
footer(d, 0)
save(im, "slide-1-cover.jpg")

# ---------- slide 2: gift letter checklist ----------
im = background(); d = ImageDraw.Draw(im)
chip(d, P(80), P(90), "STEP 1  ·  THE PAPERWORK")
rich_lines(d, P(80), P(210), [[("Your ", WHITE), ("gift letter", AMBER)], [("should show:", WHITE)]], 84, 100)
card = (P(80), P(450), W - P(80), P(1140))
shadow_card(im, card, 40, WHITE + (255,)); d = ImageDraw.Draw(im)
items = [("Who is giving the gift", "and how you're related"), ("The exact amount", "being gifted"),
         ("That it's a gift, not a loan", "with no repayment, ever"), ("The property address", "you're buying")]
for i, (a, b) in enumerate(items):
    y = P(450) + P(95) + i * P(155)
    check(d, P(175), y + P(20), P(38))
    d.text((P(245), y - P(14)), a, font=F("ExtraBold", 46), fill=NAVY)
    d.text((P(245), y + P(46)), b, font=F("Medium", 34), fill=(110, 120, 140))
    if i < 3: d.line([(P(245), y + P(110)), (W - P(140), y + P(110))], fill=(230, 233, 240), width=P(3))
f = F("Bold", 32)
d.text((W / 2, P(1200)), "Most lenders want the gift from immediate family.", font=f, fill=GREY, anchor="mm")
footer(d, 1)
save(im, "slide-2-gift-letter.jpg")

# ---------- slide 3: before the money moves + CTA ----------
im = background(); d = ImageDraw.Draw(im)
chip(d, P(80), P(90), "STEP 2  ·  THE TIMING")
rich_lines(d, P(80), P(210), [[("Before the", WHITE)], [("money ", WHITE), ("moves...", AMBER)]], 84, 100)
tips = [("Get the gift letter signed", "Your lender will give you their form."),
        ("Deposit the funds early", "Lenders often need to see the money in your account for a few weeks before closing."),
        ("Talk to your advisor first", "Every lender has its own rules on gifts.")]
y = P(470)
for i, (a, b) in enumerate(tips):
    h = P(205) if i == 1 else P(170)
    shadow_card(im, (P(80), y, W - P(80), y + h), 32, WHITE + (255,), blur=16, off=8, alpha=90)
    d = ImageDraw.Draw(im)
    d.ellipse([P(120), y + P(38), P(200), y + P(118)], fill=AMBER)
    d.text((P(160), y + P(78)), str(i + 1), font=F("Black", 46), fill=NAVY, anchor="mm")
    d.text((P(235), y + P(40)), a, font=F("ExtraBold", 42), fill=NAVY)
    # wrap description
    f = F("Medium", 31); words = b.split(); line = ""; ly = y + P(98)
    for w_ in words:
        if d.textlength((line + " " + w_).strip(), font=f) > W - P(80) - P(235) - P(40):
            d.text((P(235), ly), line, font=f, fill=(110, 120, 140)); ly += P(42); line = w_
        else: line = (line + " " + w_).strip()
    d.text((P(235), ly), line, font=f, fill=(110, 120, 140))
    y += h + P(28)
# CTA
y0 = P(1105); d.rounded_rectangle([P(80), y0, W - P(80), y0 + P(120)], P(60), fill=AMBER)
bx, by = P(150), y0 + P(60)
d.rounded_rectangle([bx - P(34), by - P(26), bx + P(34), by + P(20)], P(14), fill=NAVY)
d.polygon([(bx - P(14), by + P(18)), (bx - P(26), by + P(36)), (bx + P(2), by + P(18))], fill=NAVY)
for k in (-1, 0, 1): d.ellipse([bx + k * P(17) - P(5), by - P(8), bx + k * P(17) + P(5), by + P(2)], fill=AMBER)
d.text((P(215), by), "Questions? Send me a message!", font=F("ExtraBold", 42), fill=NAVY, anchor="lm")
footer(d, 2)
save(im, "slide-3-timing-cta.jpg")
print("done")
