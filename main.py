#!/usr/bin/env python3
"""Today's News in One Image — Monday 7 December 2026.

Builds a 1024x1024 newspaper front page (PNG) summing up the world news
of Monday 7 December 2026 and writes it to /output/entry.png.

No network, no external images: every illustration is drawn with PIL shapes.
Only dependency: Pillow.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (18, 18, 18)
PAPER = (252, 250, 244)
RULE = (18, 18, 18)
MUTED = (90, 86, 78)
ACCENT = (150, 30, 25)
CARD_BG = (255, 255, 255)
CARD_LINE = (200, 196, 186)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real font metrics."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, xy, text, fnt, max_w, fill=INK, leading=1.28, max_lines=None):
    x, y = xy
    lh = int(fnt.size * leading)
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, w=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=w)


def draw_globe(draw, cx, cy, r, sea=(70, 120, 180), land=(60, 140, 90)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sea, outline=INK, width=2)
    draw.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.05, cy - r * 0.1],
                 fill=land)
    draw.ellipse([cx + r * 0.05, cy + r * 0.1, cx + r * 0.6, cy + r * 0.65],
                 fill=land)
    draw.arc([cx - r, cy - r, cx + r, cy + r], 20, 160, fill=(255, 255, 255), width=2)


def draw_oil(draw, x, y, w, h):
    # flame + tanker silhouette
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(30, 30, 30))
    draw.rectangle([x + w * 0.15, y + h * 0.3, x + w * 0.3, y + h * 0.55],
                   fill=(30, 30, 30))
    draw.rectangle([x + w * 0.6, y + h * 0.35, x + w * 0.75, y + h * 0.55],
                   fill=(30, 30, 30))
    for i, fx in enumerate([0.2, 0.45, 0.7]):
        fh = h * (0.35 - i * 0.05)
        draw.ellipse([x + w * fx, y + h * 0.3 - fh, x + w * (fx + 0.18),
                      y + h * 0.3 + fh * 0.4], fill=(230, 110, 20))
    draw.rectangle([x, y + h * 0.85, x + w, y + h], fill=(70, 120, 180))


def draw_mic(draw, x, y, w, h):
    draw.ellipse([x + w * 0.35, y, x + w * 0.65, y + h * 0.45], fill=(40, 40, 40))
    draw.rectangle([x + w * 0.46, y + h * 0.4, x + w * 0.54, y + h * 0.75],
                   fill=(40, 40, 40))
    draw.arc([x + w * 0.2, y + h * 0.25, x + w * 0.8, y + h * 0.8],
             0, 180, fill=(40, 40, 40), width=3)
    draw.rectangle([x + w * 0.3, y + h * 0.78, x + w * 0.7, y + h * 0.86],
                   fill=(40, 40, 40))


def draw_visa(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2, fill=(235, 240, 250))
    draw.line([(x + 8, y + h * 0.35), (x + w - 8, y + h * 0.35)], fill=INK, width=2)
    draw.text((x + 8, y + 4), "VISA", font=font(SANS_B, 15), fill=ACCENT)
    draw.text((x + 8, y + h * 0.5), "H-1B  •  PERM", font=font(SANS_B, 12), fill=INK)
    draw.text((x + 8, y + h * 0.72), "AUDIT", font=font(SANS_B, 12), fill=ACCENT)


def draw_ball(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
                 outline=INK, width=2)
    draw.polygon([(cx, cy - r * 0.45), (cx + r * 0.45, cy - r * 0.1),
                  (cx + r * 0.3, cy + r * 0.45), (cx - r * 0.3, cy + r * 0.45),
                  (cx - r * 0.45, cy - r * 0.1)], fill=INK)
    draw.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=INK, width=2)


def draw_rate(draw, x, y, w, h):
    # rising arrow chart
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2, fill=(240, 245, 235))
    pts = [(x + 8, y + h - 12), (x + w * 0.35, y + h * 0.55),
           (x + w * 0.6, y + h * 0.45), (x + w - 10, y + 10)]
    draw.line(pts, fill=ACCENT, width=4, joint="curve")
    draw.polygon([(x + w - 10, y + 10), (x + w - 22, y + 12), (x + w - 12, y + 24)],
                 fill=ACCENT)
    draw.text((x + 8, y + 4), "6.0%", font=font(SANS_B, 16), fill=ACCENT)


def draw_sun(draw, cx, cy, r):
    for a in range(0, 360, 45):
        import math
        x1 = cx + int((r + 4) * math.cos(math.radians(a)))
        y1 = cy + int((r + 4) * math.sin(math.radians(a)))
        x2 = cx + int((r + 14) * math.cos(math.radians(a)))
        y2 = cy + int((r + 14) * math.sin(math.radians(a)))
        draw.line([(x1, y1), (x2, y2)], fill=(230, 140, 20), width=4)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 180, 40),
                 outline=(200, 120, 10), width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36  # margin
    CW = W - 2 * M

    # ---------- Masthead ----------
    y = 22
    f_mast = font(SERIF_B, 58)
    title = "THE WORLD FRONT PAGE"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, y), title, font=f_mast, fill=INK)
    y += 70
    f_date = font(SANS_B, 20)
    dateline = "MONDAY, 7 DECEMBER 2026  •  WORLD NEWS IN ONE PAGE"
    tw = d.textlength(dateline, font=f_date)
    d.text(((W - tw) / 2, y), dateline, font=f_date, fill=ACCENT)
    y += 32
    rule(d, M, y, W - M, 4)
    y += 6
    rule(d, M, y, W - M, 1)
    y += 14

    # ---------- Lead story ----------
    lead_h = 270
    d.rectangle([M, y, W - M, y + lead_h], fill=CARD_BG, outline=CARD_LINE, width=1)
    lx, ly = M + 18, y + 14
    lw = 560
    f_kick = font(SANS_B, 15)
    d.text((lx, ly), "LEAD  •  MIDDLE EAST", font=f_kick, fill=ACCENT)
    ly += 26
    f_lead = font(SERIF_B, 38)
    ly = draw_wrapped(d, (lx, ly),
                      "Israel says it killed Hamas military chief in Gaza strike",
                      f_lead, lw, leading=1.12)
    ly += 8
    f_body = font(SANS, 18)
    ly = draw_wrapped(
        d, (lx, ly),
        "Prime Minister Benjamin Netanyahu and Defence Minister Israel Katz "
        "announced the killing in a joint statement after an air strike in "
        "Gaza City on Sunday.",
        f_body, lw, leading=1.3)
    ly += 6
    f_src = font(SANS_B, 14)
    d.text((lx, ly), "Source: WH News / wire reports  •  7 Dec 2026",
           font=f_src, fill=MUTED)
    # lead illustration: globe + skyline
    ix = M + 600
    draw_globe(d, ix + 130, y + 95, 70)
    d.rectangle([ix, y + 185, ix + 260, y + 193], fill=INK)
    d.text((ix, y + 202), "GAZA CITY — SUNDAY STRIKE",
           font=font(SANS_B, 13), fill=MUTED)
    d.text((ix, y + 224), "Netanyahu + Katz:\njoint statement",
           font=font(SANS, 14), fill=INK)
    y += lead_h + 12

    # ---------- Small stories grid: 2 cols x 3 rows ----------
    stories = [
        ("UKRAINE WAR", "MI6 chief: over 600,000 Russian troops killed",
         "Blaise Metreweli, head of Britain's MI6, gave the figure at the "
         "Doha Forum and warned of the dangers of AI.",
         "Source: MI6 / Doha Forum  •  5 Dec 2026", "mic"),
        ("ENERGY", "Five oil tankers ablaze in Strait of Hormuz",
         "Tankers burned amid tensions around Iran; a US F-16 fighter jet "
         "crashed nearby on Friday and its pilot was rescued.",
         "Source: wire reports  •  7 Dec 2026", "oil"),
        ("UNITED STATES", "US launches audit of H-1B visa and PERM programmes",
         "Washington opened a review of the skilled-worker visa and "
         "labour-certification programmes.",
         "Source: US government  •  7 Dec 2026", "visa"),
        ("ASIA", "Sri Lanka arrests 120 in Chinese-backed scam crackdown",
         "Police arrested 120 people in a crackdown on scam centres "
         "backed from China.",
         "Source: wire reports  •  7 Dec 2026", "globe"),
        ("ECONOMY", "RBI raises repo rate to 6%",
         "The Reserve Bank of India raised its key rate by 50 basis "
         "points to 6%. The OECD lifted its global growth outlook to 3.2%.",
         "Source: RBI / OECD  •  7 Dec 2026", "rate"),
        ("SPORT & CLIMATE", "Canada win CONCACAF title; record El Niño looms",
         "Canada beat Jamaica 3-1 for a third CONCACAF women's title. "
         "The WMO warns a record El Niño may peak near December.",
         "Source: CONCACAF / WMO  •  7 Dec 2026", "ball"),
    ]
    gap = 10
    col_w = (CW - gap) // 2
    row_h = 156
    f_k = font(SANS_B, 13)
    f_h = font(SERIF_B, 20)
    f_b = font(SANS, 15)
    f_s = font(SANS_B, 12)
    for i, (kick, head, body, src, art) in enumerate(stories):
        r, c = divmod(i, 2)
        x0 = M + c * (col_w + gap)
        y0 = y + r * (row_h + gap)
        d.rectangle([x0, y0, x0 + col_w, y0 + row_h], fill=CARD_BG,
                    outline=CARD_LINE, width=1)
        tx = x0 + 12
        ty = y0 + 10
        tw_ = col_w - 130
        d.text((tx, ty), kick, font=f_k, fill=ACCENT)
        ty += 20
        ty = draw_wrapped(d, (tx, ty), head, f_h, tw_, leading=1.1, max_lines=2)
        ty += 4
        ty = draw_wrapped(d, (tx, ty), body, f_b, tw_, leading=1.2, max_lines=3)
        d.text((tx, y0 + row_h - 20), src, font=f_s, fill=MUTED)
        ax, ay = x0 + col_w - 112, y0 + 34
        if art == "mic":
            draw_mic(d, ax, ay, 96, 84)
        elif art == "oil":
            draw_oil(d, ax, ay, 100, 84)
        elif art == "visa":
            draw_visa(d, ax, ay, 100, 84)
        elif art == "globe":
            draw_globe(d, ax + 50, ay + 40, 38)
        elif art == "rate":
            draw_rate(d, ax, ay, 100, 84)
        elif art == "ball":
            draw_ball(d, ax + 50, ay + 40, 38)
    y += 3 * row_h + 2 * gap + 12

    # ---------- Background strip ----------
    d.rectangle([M, y, W - M, y + 44], fill=(238, 234, 224), outline=CARD_LINE)
    f_bg = font(SANS_B, 14)
    d.text((M + 14, y + 5), "BACKGROUND (older story, clearly labelled):",
           font=f_bg, fill=ACCENT)
    d.text((M + 14, y + 23),
           "Estonia shuts Russia border for six months  •  30 Nov 2026",
           font=font(SANS, 14), fill=INK)
    y += 44 + 10

    # ---------- Footer ----------
    rule(d, M, y, W - M, 1)
    y += 8
    f_f = font(SANS, 13)
    foot = ("All stories dated Monday 7 December 2026 (UTC) unless labelled "
            "background. Sources named on each card.")
    tw = d.textlength(foot, font=f_f)
    d.text(((W - tw) / 2, y), foot, font=f_f, fill=MUTED)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
