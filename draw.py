#!/usr/bin/env python3
"""6 December 2026 world news as a newspaper front page (1024x1024 PNG).

Deterministic Pillow drawing: no network, no randomness, no photos.

    python3 draw.py            -> entry.png
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(ROOT, "fonts")
OUT = os.path.join(ROOT, "entry.png")

PAPER = (244, 238, 224)
PANEL = (233, 225, 207)
INK = (24, 22, 20)
INK2 = (92, 86, 78)
INK3 = (140, 132, 120)
RED = (176, 30, 30)

M = 40                      # page margin
CW = W - 2 * M              # content width = 944


def font(size, bold=False):
    name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def caps(d, x, y, s, f, fill, track=1.4, anchor="l"):
    """Letter-spaced uppercase text; returns its width."""
    widths = [d.textlength(ch, font=f) for ch in s]
    w = sum(widths) + track * (len(s) - 1)
    if anchor == "m":
        x -= w / 2
    elif anchor == "r":
        x -= w
    for ch, cw in zip(s, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += cw + track
    return w


def wrap(d, s, f, maxw):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def star_pts(cx, cy, r):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


# ------------------------------------------------------------------ icons --
def icon_tunnel(d, x, y, s):
    d.arc([x, y, x + s, y + s], 180, 360, fill=INK, width=5)
    d.line([(x + 2, y + s / 2), (x + 2, y + s)], fill=INK, width=5)
    d.line([(x + s - 2, y + s / 2), (x + s - 2, y + s)], fill=INK, width=5)
    d.line([(x - 8, y + s), (x + s + 8, y + s)], fill=INK, width=5)
    a, b = x + s * 0.24, x + s * 0.76
    d.arc([a, y + s * 0.26, b, y + s * 0.78], 180, 360, fill=INK, width=3)
    d.line([(a + 1, y + s * 0.52), (a + 1, y + s)], fill=INK, width=3)
    d.line([(b - 1, y + s * 0.52), (b - 1, y + s)], fill=INK, width=3)
    cx, by = x + s / 2, y + s - 3
    d.polygon([(cx, by - s * 0.36), (cx + s * 0.14, by), (cx - s * 0.14, by)], fill=RED)
    d.polygon([(cx, by - s * 0.20), (cx + s * 0.07, by), (cx - s * 0.07, by)], fill=PAPER)


def icon_mine(d, x, y, s):
    pts = [(x, y + s), (x + s * 0.5, y + s * 0.04), (x + s, y + s)]
    d.line(pts + [pts[0]], fill=INK, width=5, joint="curve")
    d.rectangle([x + s * 0.34, y + s * 0.60, x + s * 0.66, y + s], fill=INK)
    d.rectangle([x + s * 0.41, y + s * 0.70, x + s * 0.59, y + s], fill=PAPER)
    for ox, oy, r in ((0.50, 0.34, 7), (0.30, 0.52, 5), (0.71, 0.52, 5)):
        cx, cy = x + s * ox, y + s * oy
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=RED)


def icon_tree(d, x, y, s):
    cx = x + s * 0.40
    for base, half in ((0.34, 0.24), (0.54, 0.32), (0.74, 0.40)):
        d.polygon([(cx, y + s * (base - 0.26)), (cx + s * half, y + s * base),
                   (cx - s * half, y + s * base)], fill=INK)
    d.rectangle([cx - s * 0.05, y + s * 0.74, cx + s * 0.05, y + s * 0.92], fill=INK)
    dx, dy = x + s * 0.82, y + s * 0.18
    d.polygon([(dx, dy - 9), (dx + 9, dy), (dx, dy + 9), (dx - 9, dy)], fill=RED)
    d.line([(dx - 17, dy - 13), (dx + 17, dy - 13)], fill=RED, width=3)
    d.line([(dx, dy - 13), (dx, dy - 9)], fill=RED, width=3)
    d.line([(dx - 5, dy + 13), (dx - 10, dy + 22)], fill=RED, width=2)
    d.line([(dx + 5, dy + 13), (dx + 10, dy + 22)], fill=RED, width=2)


def icon_chart(d, x, y, s):
    d.line([(x, y + s), (x + s, y + s)], fill=INK, width=4)
    pts = [(x + 2, y + s * 0.08), (x + s * 0.26, y + s * 0.30), (x + s * 0.46, y + s * 0.22),
           (x + s * 0.70, y + s * 0.56), (x + s * 0.90, y + s * 0.82)]
    d.line(pts, fill=RED, width=6, joint="curve")
    for px, py in pts[:-1]:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED)
    ex, ey = pts[-1]
    d.polygon([(ex + 8, ey + 5), (ex - 11, ey + 4), (ex - 2, ey - 12)], fill=RED)


def icon_plane(d, x, y, s):
    cy = y + s * 0.46
    d.polygon([(x + s, cy), (x + s * 0.72, cy - s * 0.07), (x + s * 0.10, cy - s * 0.07),
               (x, cy), (x + s * 0.10, cy + s * 0.07), (x + s * 0.72, cy + s * 0.07)], fill=INK)
    for sign in (-1, 1):
        d.polygon([(x + s * 0.62, cy), (x + s * 0.32, cy + sign * s * 0.40),
                   (x + s * 0.20, cy + sign * s * 0.40), (x + s * 0.30, cy)], fill=INK)
        d.polygon([(x + s * 0.24, cy), (x + s * 0.11, cy + sign * s * 0.17),
                   (x + s * 0.04, cy + sign * s * 0.17), (x + s * 0.10, cy)], fill=INK)
    for row in range(2):
        yy = y + s * (0.92 + row * 0.10)
        for k in range(4):
            x0 = x + k * s * 0.25
            d.arc([x0, yy, x0 + s * 0.25, yy + s * 0.10], 180, 360, fill=RED, width=3)


# ------------------------------------------------------------------ story --
def story(d, x, y, w, h, place, big, unit1, unit2, head, sub, src, icon,
          big_size=76, sub_w=None, icon_size=70, extra=None):
    """One news item: place tag, big number, icon, headline, one small line, source."""
    d.rectangle([x, y, x + w, y + 4], fill=INK)
    caps(d, x, y + 12, place, font(12, True), RED, 1.6)

    f_big = font(big_size, True)
    bw = d.textlength(big, font=f_big)
    d.text((x - 3, y + 26 + (76 - big_size) // 2), big, font=f_big, fill=INK)
    f_unit = font(13, True)
    caps(d, x + bw + 8, y + 52, unit1, f_unit, INK, 1.2)
    caps(d, x + bw + 8, y + 70, unit2, f_unit, INK, 1.2)

    icon(d, x + w - icon_size - 8, y + 26, icon_size)

    f_head = font(20, True)
    lines = wrap(d, head, f_head, w)[:3]
    hy = y + 116
    for line in lines:
        d.text((x, hy), line, font=f_head, fill=INK)
        hy += 23

    f_sub = font(13)
    sy = hy + 8
    limit = y + h - 36
    for line in wrap(d, sub, f_sub, sub_w or w):
        if sy > limit:
            break
        d.text((x, sy), line, font=f_sub, fill=INK2)
        sy += 17

    d.line([(x, y + h - 30), (x + w, y + h - 30)], fill=INK3, width=1)
    d.text((x, y + h - 22), src, font=font(11), fill=INK2)
    if extra:
        extra(d, x, y, w, h)


def extra_nvda(d, x, y, w, h):
    """Second market fact: Nvidia's 7.8% slide."""
    yy = y + h - 80
    d.line([(x, yy - 8), (x + 400, yy - 8)], fill=INK3, width=1)
    f = font(30, True)
    d.text((x - 2, yy), "-7.8%", font=f, fill=RED)
    tw = d.textlength("-7.8%", font=f)
    caps(d, x + tw + 10, yy + 3, "NVIDIA, FRIDAY CLOSE", font(12, True), INK, 1.4)
    caps(d, x + tw + 10, yy + 21, "DELAYED REPORT / CONTROL FLAW", font(11, True), INK2, 1.2)


# ------------------------------------------------------------------ page --
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([M, 24, W - M, 27], fill=INK)
    caps(d, W / 2, 36, "THE WORLD IN ONE DAY", font(52, True), INK, 2.0, "m")
    d.rectangle([M, 98, W - M, 134], fill=INK)
    caps(d, M + 12, 108, "WORLD EDITION", font(12, True), PAPER, 1.6)
    caps(d, W / 2, 103, "SUNDAY 6 DECEMBER 2026", font(22, True), PAPER, 3.0, "m")
    caps(d, W - M - 12, 108, "SIX STORIES / ONE PAGE", font(12, True), PAPER, 1.6, "r")
    d.rectangle([M, 138, W - M, 139], fill=INK)
    d.rectangle([M, 142, W - M, 145], fill=INK)

    # ---- hero: the Fort Hood execution
    hy = 154
    d.rectangle([M, hy, W - M, hy + 4], fill=INK)
    caps(d, M, hy + 14, "FORT HOOD, TEXAS / UNITED STATES", font(13, True), RED, 1.8)
    f_h = font(44, True)
    d.text((M, hy + 38), "FIRST U.S. MILITARY", font=f_h, fill=INK)
    d.text((M, hy + 86), "EXECUTION SINCE 1961", font=f_h, fill=INK)
    f_s = font(16)
    d.text((M, hy + 146), "Nidal Hasan, who shot dead 13 people at the base in", font=f_s, fill=INK2)
    d.text((M, hy + 168), "2009, was put to death by a firing squad.", font=f_s, fill=INK2)
    d.line([(M, hy + 204), (M + 600, hy + 204)], fill=INK3, width=1)
    d.text((M, hy + 214), "Source: AP / Reuters · 6 Dec 2026", font=font(12), fill=INK2)
    caps(d, M, hy + 240, "ALSO: THE FIRST FIRING SQUAD IN THE U.S. SINCE 1945",
         font(11, True), INK2, 1.2)

    # hero number plate
    px, py, pw, ph = 660, hy + 14, 324, 244
    d.rectangle([px, py, px + pw, py + ph], fill=PANEL, outline=INK, width=2)
    f_c = font(11, True)
    caps(d, px + pw / 2, py + 12, "YEARS SINCE THE LAST", f_c, INK2, 1.4, "m")
    caps(d, px + pw / 2, py + 27, "U.S. MILITARY EXECUTION", f_c, INK2, 1.4, "m")
    f_n = font(92, True)
    nw = d.textlength("1961", font=f_n)
    d.text((px + pw / 2 - nw / 2, py + 42), "1961", font=f_n, fill=RED)
    d.line([(px + 20, py + 158), (px + pw - 20, py + 158)], fill=INK, width=2)
    step = (pw - 56) / 13.0
    for i in range(13):
        cx = px + 28 + step * (i + 0.5)
        d.polygon(star_pts(cx, py + 180, 8.5), fill=INK)
    for i in range(3):
        yy = py + 196 + i * 9
        d.rectangle([px + 20, yy, px + pw - 20, yy + 5], fill=RED if i == 1 else INK)
    caps(d, px + pw / 2, py + 228, "13 KILLED AT FORT HOOD, 2009", f_c, INK, 1.4, "m")

    # ---- row of three
    r2, rh, cw3 = 430, 280, 304
    story(d, M, r2, cw3, rh, "FUJIAN, CHINA", "26", "DEAD IN", "TUNNEL FIRE",
          "26 DEAD IN FUJIAN TUNNEL FIRE, CHINA",
          "A freight truck caught fire in the Jikeng tunnel on the Shenhai "
          "expressway in Fujian province, killing 26 people.",
          "Source: Xinhua / state media · 6 Dec 2026", icon_tunnel)
    story(d, M + 320, r2, cw3, rh, "REKO DIQ, PAKISTAN", "8", "HOSTAGES", "DEAD",
          "8 HOSTAGES DEAD AT REKO DIQ MINE, PAKISTAN",
          "Seven attackers were killed and more than 950 people rescued or "
          "evacuated. The dead: 1 Australian, 2 South Africans, 5 Pakistanis.",
          "Source: Reuters / AP · 6 Dec 2026", icon_mine)
    story(d, M + 640, r2, cw3, rh, "KYIV / ZAPORIZHZHIA, UKRAINE", "12", "KILLED", "AT LEAST",
          "AT LEAST 12 KILLED IN RUSSIAN STRIKES ON UKRAINE",
          "Kyiv, the Kaniv dam and Zaporizhzhia were hit. A drone wounded five "
          "people, two of them children, beside a Christmas tree.",
          "Source: Kyiv Post / officials · 6 Dec 2026", icon_tree)

    # ---- row of two
    r3, r3h = 722, 268
    story(d, M, r3, 616, r3h, "MARKETS / FRIDAY CLOSE", "$41K", "BITCOIN,", "HALVED IN A MONTH",
          "BITCOIN BELOW $41K, HALVED IN A MONTH",
          "Bitcoin fell below $41,000, halving in a month on fears that AI can "
          "break encryption.",
          "Source: CNBC / Reuters · 6 Dec 2026", icon_chart, sub_w=420,
          extra=extra_nvda)
    story(d, M + 632, r3, 312, r3h, "STRAIT OF HORMUZ", "F-16", "DOWN,", "PILOT SAFE",
          "F-16 DOWN NEAR HORMUZ, PILOT RESCUED",
          "A U.S. jet crashed in the strait and the pilot was picked up by an "
          "unmanned boat. Iran calls it friendly fire and holds to its terms for "
          "reopening the waterway.",
          "Source: CENTCOM / Reuters · 6 Dec 2026", icon_plane,
          big_size=62, icon_size=60)

    # ---- footer
    d.rectangle([M, 996, W - M, 998], fill=INK)
    caps(d, W / 2, 1004, "SIX STORIES / 6 DECEMBER 2026 / AP · REUTERS · XINHUA · "
         "KYIV POST · CENTCOM · CNBC", font(10, True), INK2, 1.2, "m")

    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path, os.path.getsize(path))
