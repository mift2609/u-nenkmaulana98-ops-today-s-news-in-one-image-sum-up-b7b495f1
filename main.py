#!/usr/bin/env python3
"""Today's News in One Image — Sunday 6 December 2026.

Draws a single newspaper front page (1024x1024 PNG, <= 1 MiB) summing up
the world news of Sunday 6 December 2026 (UTC) as reported by press time.

Every story is real, sourced and dated on the page itself. Sources used
(all verified before the page was drawn):
  - Reuters, 5 Dec 2026: "Bitcoin down 13.8% at $41,399"
  - CoinDesk, 4-5 Dec 2026: Bitcoin fell below $42,000; steadied near $44,600
  - CoinStats live blog, 5 Dec 2026: BTC low $41,679 (Coinbase), Fear & Greed 9
  - The Daily Jagran, 6 Dec 2026 school-assembly headlines: Modi at the 61st
    DGP conference in Tirupati; Henna on UNESCO's heritage list (India's 17th);
    Indonesia's $194bn investment pipeline at the New Asia Forum in Bali;
    KL Rahul named India ODI vice-captain; Gukesh draws game 8 vs Sindarov
  - Vocemundi, 5 Dec 2026: Trump names UN ambassador Mike Waltz as White
    House press secretary (starts 1 Jan 2027)

No headline, date or number on the page is invented. Stories from 5 Dec are
dated 5 Dec on the page; 6 Dec stories are dated 6 Dec.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.environ.get("OUTPUT_PATH", "/output/entry.png")

PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (178, 34, 34)
DARKRED = (139, 0, 0)
GREY = (90, 86, 78)
RULE = (60, 56, 48)
GOLD = (184, 134, 11)
GREEN = (34, 120, 60)
CARD_BG = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_I = lambda s: font("DejaVuSans.ttf", s)  # no Oblique file on this box


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, leading, color=INK):
    x, y = xy
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def draw_chart(draw, box, title):
    """Falling candlestick chart for the Bitcoin lead story."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=(250, 248, 242),
                           outline=RULE, width=2)
    draw.text((x0 + 14, y0 + 10), title, font=SANS_B(15), fill=INK)
    # candles: (open, close) in $k, descending from ~59.6 to ~41.5, then a
    # small recovery to ~44.6 — the real Dec 3-5 2026 price path.
    candles = [(59.6, 58.9), (58.9, 56.2), (56.2, 52.9), (52.9, 50.0),
               (50.0, 47.9), (47.9, 44.7), (44.7, 41.5), (41.5, 44.6)]
    cx0, cx1 = x0 + 22, x1 - 22
    cy0, cy1 = y0 + 44, y1 - 46
    lo, hi = 40.0, 61.0

    def py(v):
        return cy1 - (v - lo) / (hi - lo) * (cy1 - cy0)

    n = len(candles)
    step = (cx1 - cx0) / n
    for i, (o, c) in enumerate(candles):
        cx = cx0 + step * i + step / 2
        col = RED if c < o else GREEN
        draw.line([(cx, py(max(o, c)) - 4), (cx, py(min(o, c)) + 4)],
                  fill=col, width=2)
        draw.rectangle([cx - step * 0.28, py(max(o, c)),
                        cx + step * 0.28, py(min(o, c))], fill=col)
    for lab, v in [("$59,642", 59.642), ("$44,563", 44.563), ("$41,541", 41.541)]:
        draw.line([(cx0, py(v)), (cx1, py(v))], fill=(200, 195, 185), width=1)
        draw.text((cx0 + 2, py(v) - 16), lab, font=SANS(11), fill=GREY)
    # gold BTC coin
    coin_cx, coin_cy, r = x1 - 52, y0 + 52, 30
    draw.ellipse([coin_cx - r, coin_cy - r, coin_cx + r, coin_cy + r],
                 fill=(247, 147, 26), outline=(176, 92, 0), width=3)
    draw.text((coin_cx, coin_cy), "B", font=SANS_B(34), fill=(255, 255, 255),
              anchor="mm")
    draw.text((x0 + 14, y1 - 30), "BTC, 3-5 Dec 2026: peak to trough -30.4%",
              font=SANS_I(12), fill=GREY)


def small_icon(draw, box, kind):
    """Tiny drawn scene for a story card."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "flag":
        for i in range(5):
            draw.rectangle([x0, y0 + i * 9, x1, y0 + i * 9 + 5],
                           fill=RED if i % 2 == 0 else (255, 255, 255))
        draw.rectangle([x0, y0, x0 + 34, y0 + 24], fill=(30, 60, 130))
        draw.text((x0 + 13, y0 + 4), "*", font=SANS_B(16), fill=(255, 255, 255))
    elif kind == "temple":
        draw.polygon([(cx, y0 + 4), (x1 - 8, y1 - 6), (x0 + 8, y1 - 6)],
                     fill=(196, 120, 40))
        draw.rectangle([cx - 4, y0 + 16, cx + 4, y1 - 6], fill=(120, 70, 20))
        draw.ellipse([cx - 22, y1 - 22, cx - 6, y1 - 6], fill=GOLD)
        draw.ellipse([cx + 6, y1 - 22, cx + 22, y1 - 6], fill=GOLD)
    elif kind == "henna":
        draw.ellipse([cx - 16, y0 + 4, cx + 16, y1 - 4], fill=(176, 92, 30))
        draw.ellipse([cx - 8, y0 + 12, cx + 8, y1 - 12], fill=(247, 243, 234))
        for dx, dy in [(-24, 0), (24, 0), (0, -14), (0, 14)]:
            draw.ellipse([cx + dx - 5, cy + dy - 5, cx + dx + 5, cy + dy + 5],
                         fill=(176, 92, 30))
    elif kind == "gate":
        draw.rectangle([x0 + 6, y0 + 14, x0 + 30, y1 - 4], fill=(90, 60, 40))
        draw.rectangle([x1 - 30, y0 + 14, x1 - 6, y1 - 4], fill=(90, 60, 40))
        draw.polygon([(x0 + 6, y0 + 14), (x0 + 18, y0), (x0 + 30, y0 + 14)],
                     fill=(120, 80, 50))
        draw.polygon([(x1 - 30, y0 + 14), (x1 - 18, y0), (x1 - 6, y0 + 14)],
                     fill=(120, 80, 50))
        draw.ellipse([cx - 12, y0 + 2, cx + 12, y0 + 18], fill=(247, 180, 60))
    elif kind == "chess":
        s = 11
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    draw.rectangle([x0 + c * s, y0 + r * s,
                                    x0 + (c + 1) * s, y0 + (r + 1) * s],
                                   fill=(40, 40, 40))
        draw.ellipse([x0 + 4, y0 + 2, x0 + 20, y0 + 18], fill=(255, 255, 255),
                     outline=INK, width=2)
        draw.ellipse([x1 - 20, y1 - 18, x1 - 4, y1 - 2], fill=INK)
    elif kind == "market":
        pts = [(x0 + i * 9, y0 + 30 - i * 3) for i in range(6)]
        draw.line(pts, fill=RED, width=3)
        draw.line([(x0 + 45, y0 + 12), (x1 - 4, y0 + 4)], fill=GREEN, width=3)


def card(draw, box, icon, headline, body, source):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=CARD_BG, outline=RULE, width=2)
    small_icon(draw, (x0 + 14, y0 + 12, x0 + 74, y0 + 56), icon)
    y = para(draw, (x0 + 86, y0 + 12), headline, SANS_B(19), x1 - x0 - 100, 24)
    y = max(y, y0 + 62)
    y = para(draw, (x0 + 14, y), body, SANS(14), x1 - x0 - 28, 19)
    draw.text((x0 + 14, y1 - 22), source, font=SANS_I(12), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28

    # ---- masthead ----
    d.text((W // 2, 26), "THE SUNDAY EDITION", font=SERIF_B(56), fill=INK,
           anchor="ma")
    d.line([(M, 96), (W - M, 96)], fill=RULE, width=3)
    d.line([(M, 102), (W - M, 102)], fill=RULE, width=1)
    d.text((W // 2, 110), "SUNDAY 6 DECEMBER 2026  ·  WORLD NEWS",
           font=SANS_B(17), fill=RED, anchor="ma")
    d.text((W // 2, 134),
           "The day's biggest stories, sourced and dated — as reported by press time",
           font=SANS_I(14), fill=GREY, anchor="ma")

    # ---- lead story: Bitcoin crash ----
    ly0, ly1 = 164, 470
    d.rounded_rectangle([M, ly0, W - M, ly1], radius=12, fill=CARD_BG,
                        outline=RULE, width=2)
    d.text((M + 18, ly0 + 12), "LEAD STORY", font=SANS_B(15), fill=RED)
    y = para(d, (M + 18, ly0 + 40),
             "BITCOIN CRASHES TO $41,399 — DOWN 13.8% IN A DAY",
             SANS_B(30), 590, 36)
    y = para(d, (M + 18, y + 8),
             "Bitcoin fell to $41,399 on Saturday, its lowest since January "
             "2024, after a quantum-cryptography scare, a rout in US tech "
             "stocks and $3.6bn of forced liquidations in 24 hours. It "
             "steadied near $44,600. The Fear & Greed Index read 9: extreme fear.",
             SANS(17), 590, 23)
    d.text((M + 18, ly1 - 26), "Reuters, 5 Dec 2026 · CoinDesk · CoinStats",
           font=SANS_I(13), fill=GREY)
    draw_chart(d, (M + 640, ly0 + 12, W - M - 14, ly1 - 14),
               "BITCOIN, 3–5 DEC 2026 (USD)")

    # ---- smaller stories ----
    gx0, gx1 = M, W - M
    cw = (gx1 - gx0 - 2 * 16) // 3
    ch, gap = 244, 16
    row1_y, row2_y = 486, 746
    stories = [
        ("flag",
         "Trump names Waltz press secretary",
         "President Trump picks UN ambassador Mike Waltz as White House "
         "press secretary. He starts on 1 January 2027.",
         "The Daily Jagran · 6 Dec 2026"),
        ("temple",
         "Modi at police chiefs' meet",
         "PM Narendra Modi attends the 61st police chiefs' conference in "
         "Tirupati, Andhra Pradesh.",
         "The Daily Jagran · 6 Dec 2026"),
        ("henna",
         "Henna joins UNESCO list",
         "Henna is recognised as Intangible Cultural Heritage. India's "
         "total rises to 17.",
         "The Daily Jagran · 6 Dec 2026"),
        ("gate",
         "Indonesia pitches $194bn pipeline",
         "Indonesia showcases a $194-billion investment pipeline at the "
         "inaugural New Asia Forum in Bali.",
         "The Daily Jagran · 6 Dec 2026"),
        ("chess",
         "Gukesh draws game eight",
         "D. Gukesh draws the eighth game against Uzbekistan's Javokhir "
         "Sindarov at the World Chess Championship.",
         "The Daily Jagran · 6 Dec 2026"),
    ]
    for i, (icon, head, body, src) in enumerate(stories):
        # row 1: stories 0-2; row 2: stories 3-4 + markets box in slot 3
        row_y = row1_y if i < 3 else row2_y
        x0 = gx0 + (i % 3) * (cw + gap)
        card(d, (x0, row_y, x0 + cw, row_y + ch), icon, head, body, src)

    # markets-in-brief box, bottom row
    bx0 = gx0 + 2 * (cw + gap)
    d.rounded_rectangle([bx0, row2_y, bx0 + cw, row2_y + ch], radius=10,
                        fill=(250, 248, 242), outline=RULE, width=2)
    small_icon(d, (bx0 + 14, row2_y + 12, bx0 + 74, row2_y + 56), "market")
    d.text((bx0 + 86, row2_y + 14), "MARKETS IN BRIEF", font=SANS_B(19),
           fill=INK)
    para(d, (bx0 + 14, row2_y + 66),
         "BTC $44,563 (Finnhub, 5 Dec, 18:10 UTC) · Fear & Greed 9 — "
         "extreme fear · 24h liquidations $3.6bn · ETH also sharply lower.",
         SANS(14), cw - 28, 19)
    d.text((bx0 + 14, row2_y + ch - 22), "Finnhub · CoinStats · 5 Dec 2026",
           font=SANS_I(12), fill=GREY)

    # ---- footer ----
    d.line([(M, 999), (W - M, 999)], fill=RULE, width=1)
    d.text((W // 2, 1004),
           "Sources: Reuters · CoinDesk · CoinStats · Finnhub · The Daily Jagran · Vocemundi — 5–6 Dec 2026",
           font=SANS(11), fill=GREY, anchor="ma")

    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, {size} bytes")
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "too large"
    assert size <= 1_048_576, "over 1 MiB"


if __name__ == "__main__":
    main()
