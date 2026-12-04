"""Renders the whole 'gifted down payment' post as one 1080x1350 image."""
from style import *

im = background(); d = ImageDraw.Draw(im)
chip(d, P(70), P(70), "MORTGAGE TIPS", size=26)
rich_lines(d, P(70), P(165), [[("Family helping", WHITE)], [("with your", WHITE)],
                               [("down payment?", AMBER)]], 70, 82)
gift_house(im, P(870), P(285), P(125))
d = ImageDraw.Draw(im)

MUTED = (110, 120, 140)

# --- card 1: gift letter checklist (2x2) ---
y0, y1 = P(470), P(790)
shadow_card(im, (P(70), y0, W - P(70), y1), 34, WHITE + (255,), blur=18, off=10, alpha=100)
d = ImageDraw.Draw(im)
d.text((P(110), y0 + P(55)), "Your ", font=F("ExtraBold", 40), fill=NAVY, anchor="lm")
tx = P(110) + d.textlength("Your ", font=F("ExtraBold", 40))
d.text((tx, y0 + P(55)), "gift letter should show:", font=F("ExtraBold", 40), fill=(225, 150, 0), anchor="lm")
items = [("Who is giving it", "and how you're related"), ("The exact amount", "being gifted"),
         ("A gift, not a loan", "no repayment, ever"), ("The property address", "you're buying")]
for i, (a, b) in enumerate(items):
    cx = P(110) + (i % 2) * P(440); cy = y0 + P(128) + (i // 2) * P(105)
    check(d, cx + P(26), cy + P(16), P(26))
    d.text((cx + P(70), cy - P(12)), a, font=F("ExtraBold", 31), fill=NAVY)
    d.text((cx + P(70), cy + P(28)), b, font=F("Medium", 25), fill=MUTED)

# --- card 2: timing steps ---
y0, y1 = P(820), P(1150)
shadow_card(im, (P(70), y0, W - P(70), y1), 34, WHITE + (255,), blur=18, off=10, alpha=100)
d = ImageDraw.Draw(im)
d.text((P(110), y0 + P(55)), "Before the money moves:", font=F("ExtraBold", 40), fill=NAVY, anchor="lm")
steps = [("Get the gift letter signed", "Your lender will give you their form."),
         ("Deposit the funds early", "Often a few weeks before closing."),
         ("Talk to your advisor first", "Every lender has its own rules on gifts.")]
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
d.text((P(195), by), "Questions? Send me a message!", font=F("ExtraBold", 38), fill=NAVY, anchor="lm")

d.text((W / 2, H - P(32)), "Every lender's policy is different. Speak with an advisor about your situation.",
       font=F("Medium", 20), fill=GREY, anchor="mm")
save(im, "gifted-down-payment-post.jpg")
print("done")
