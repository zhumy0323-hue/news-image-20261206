#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 front page (1024x1024 PNG).

All text is rendered with PIL so every headline and caption is crisp
and readable at full size. Scenes are drawn with vector-style shapes,
all coordinates expressed in a 0..100 box space and scaled to the scene.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 28)
RED = (178, 34, 34)
GREY = (90, 88, 84)
BLUE = (28, 52, 96)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill=INK, leading=1.28):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    for i in range(y1 - y0):
        t = i / max(1, y1 - y0 - 1)
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


class Box:
    """Map 0..100 x 0..100 coordinates onto a pixel box."""

    def __init__(self, draw, box):
        self.d = draw
        self.x0, self.y0, self.x1, self.y1 = box
        self.sx = (self.x1 - self.x0) / 100.0
        self.sy = (self.y1 - self.y0) / 100.0

    def x(self, u):
        return self.x0 + u * self.sx

    def y(self, v):
        return self.y0 + v * self.sy

    def pt(self, u, v):
        return (self.x(u), self.y(v))

    def rect(self, u0, v0, u1, v1, **kw):
        self.d.rectangle([self.x(u0), self.y(v0), self.x(u1), self.y(v1)], **kw)

    def ell(self, cu, cv, ru, rv=None, **kw):
        rv = ru if rv is None else rv
        self.d.ellipse([self.x(cu - ru), self.y(cv - rv),
                        self.x(cu + ru), self.y(cv + rv)], **kw)

    def poly(self, points, **kw):
        self.d.polygon([self.pt(u, v) for u, v in points], **kw)

    def line(self, points, **kw):
        self.d.line([self.pt(u, v) for u, v in points], **kw)


def scene_fort_hood(draw, box):
    """Dusk at a US Army base: flag at half-mast, guard tower, fence."""
    b = Box(draw, box)
    vgrad(draw, box, (38, 48, 84), (214, 130, 74))
    b.ell(74, 62, 11, fill=(244, 196, 110))  # low sun
    b.rect(0, 82, 100, 100, fill=(32, 30, 34))  # ground
    # guard tower
    b.rect(8, 34, 20, 82, fill=(20, 19, 24))
    b.rect(5, 24, 23, 34, fill=(20, 19, 24))
    b.rect(5, 21, 23, 24, fill=(20, 19, 24))
    b.rect(10, 27, 18, 32, fill=(244, 196, 110))
    # flag pole and flag at half-mast
    b.rect(72, 4, 73.5, 82, fill=(18, 18, 20))
    b.ell(72.7, 4, 1.6, fill=(220, 180, 60))
    fx, fy, fw, fh = 74, 16, 24, 13
    for i in range(7):
        col = (178, 34, 34) if i % 2 == 0 else (245, 245, 240)
        b.rect(fx, fy + i * fh / 7, fx + fw, fy + (i + 1) * fh / 7, fill=col)
    b.rect(fx, fy, fx + 9, fy + fh * 4 / 7, fill=(28, 52, 96))
    for r in range(3):
        for c in range(4):
            b.ell(fx + 1.2 + c * 2.2, fy + 1 + r * 2.4, 0.55, fill=(255, 255, 255))
    # fence
    for u in range(0, 101, 6):
        b.line([(u, 74), (u, 82)], fill=(18, 18, 20), width=3)
    b.line([(0, 74), (100, 74)], fill=(18, 18, 20), width=3)


def scene_tunnel(draw, box):
    """Expressway tunnel mouth with fire and smoke."""
    b = Box(draw, box)
    vgrad(draw, box, (58, 62, 70), (150, 148, 140))
    b.poly([(0, 100), (18, 55), (48, 100)], fill=(74, 82, 70))
    b.poly([(100, 100), (82, 60), (56, 100)], fill=(66, 74, 64))
    # road
    b.poly([(6, 100), (38, 52), (62, 52), (94, 100)], fill=(52, 52, 56))
    b.poly([(47, 100), (49, 52), (51, 52), (53, 100)], fill=(240, 200, 60))
    # tunnel mouth (arch)
    cx, top, bot = 50, 30, 100
    draw = b.d
    draw.pieslice([b.x(cx - 26), b.y(top), b.x(cx + 26), b.y(top + 52)], 180, 360,
                  fill=(16, 16, 18))
    b.rect(cx - 26, top + 26, cx + 26, bot, fill=(16, 16, 18))
    # flames
    for (fu, fv, s, col) in [(42, 92, 16, (255, 120, 20)),
                             (54, 88, 20, (255, 90, 10)),
                             (48, 96, 12, (255, 190, 40)),
                             (62, 94, 10, (255, 150, 30))]:
        b.poly([(fu - s // 2, fv), (fu - s // 4, fv - s),
                (fu, fv - s * 7 // 5), (fu + s // 4, fv - s),
                (fu + s // 2, fv)], fill=col)
    # smoke
    for (su, sv, r) in [(34, 18, 9), (48, 10, 12), (64, 16, 10), (76, 26, 7)]:
        b.ell(su, sv, r, fill=(120, 118, 114))
    # truck silhouette in tunnel
    b.rect(38, 84, 48, 96, fill=(8, 8, 10))
    b.rect(48, 88, 53, 96, fill=(8, 8, 10))


def scene_riyadh(draw, box):
    """Desert dusk skyline with missile arcs and an interception burst."""
    b = Box(draw, box)
    vgrad(draw, box, (52, 44, 78), (232, 150, 84))
    b.ell(16, 20, 7, fill=(246, 200, 110))  # sun
    base = 82
    # skyline
    for (ox, hh) in [(2, 30), (16, 44), (32, 26), (52, 52), (70, 34), (86, 40)]:
        b.rect(ox, base - hh, ox + 12, base, fill=(26, 24, 32))
        for wy in range(base - hh + 6, base - 4, 9):
            b.rect(ox + 2, wy, ox + 5, wy + 3, fill=(246, 200, 110))
            b.rect(ox + 7, wy, ox + 10, wy + 3, fill=(246, 200, 110))
    # landmark tower with spire
    b.rect(40, base - 62, 48, base, fill=(26, 24, 32))
    b.poly([(40, base - 62), (48, base - 62), (44, base - 74)], fill=(26, 24, 32))
    b.rect(0, base, 100, 100, fill=(40, 32, 28))  # ground
    # missile arcs (dashed)
    for (cu, cv, rad) in [(22, base, 26), (80, base, 20)]:
        for a in range(200, 340, 10):
            t = math.radians(a)
            b.ell(cu + rad * math.cos(t), cv - rad * 0.6 * math.sin(t), 1.1,
                  fill=(255, 255, 255))
    # interception burst
    bx, by = 82, 22
    for ang in range(0, 360, 30):
        t = math.radians(ang)
        b.line([(bx, by), (bx + 7 * math.cos(t), by + 7 * math.sin(t))],
               fill=(255, 220, 120), width=3)
    b.ell(bx, by, 3.2, fill=(255, 240, 180))


def scene_mine(draw, box):
    """Open-pit copper-gold mine in arid mountains."""
    b = Box(draw, box)
    vgrad(draw, box, (122, 158, 196), (226, 214, 180))
    b.poly([(0, 46), (22, 10), (46, 46)], fill=(120, 104, 88))
    b.poly([(38, 46), (62, 14), (100, 46)], fill=(104, 90, 76))
    # pit benches: stepped terraces descending left to right
    cols = [(168, 132, 96), (148, 122, 88), (128, 112, 80), (108, 102, 72)]
    bench_top = 46
    for i, col in enumerate(cols):
        yt = bench_top + i * 12
        b.rect(0, yt, 100 - i * 18, yt + 12, fill=col)
    # haul trucks on the benches
    for (tx, ty) in [(18, 52), (58, 76)]:
        b.rect(tx, ty, tx + 14, ty + 5, fill=(30, 28, 26))
        b.rect(tx + 10, ty - 3, tx + 14, ty, fill=(30, 28, 26))
        b.ell(tx + 2, ty + 4, 1.8, fill=(12, 12, 12))
        b.ell(tx + 9, ty + 4, 1.8, fill=(12, 12, 12))
    # dust
    for (su, sv, r) in [(30, 62, 6), (72, 86, 7)]:
        b.ell(su, sv, r, rv=r * 0.5, fill=(214, 200, 164))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 34  # margin

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([18, 18, W - 19, H - 19], outline=INK, width=1)

    # ---- masthead ----
    y = 30
    d.text((M, y), "THE SUNDAY FRONT PAGE", font=font(SERIF_B, 46), fill=INK)
    y += 56
    d.text((M, y), "WORLD NEWS IN ONE PAGE  ·  SUNDAY 6 DECEMBER 2026",
           font=font(SANS_B, 21), fill=RED)
    y += 34
    d.line([(M, y), (W - M, y)], fill=INK, width=3)
    y += 10
    d.text((M, y), "As reported this morning — the day's biggest stories, sourced and dated.",
           font=font(SANS, 17), fill=GREY)
    y += 30

    # ---- lead story ----
    lead_top = y
    lead_h = 330
    d.rectangle([M, lead_top, W - M, lead_top + lead_h], outline=INK, width=2)
    lx = M + 18
    lw = 560
    ly = lead_top + 16
    d.text((lx, ly), "LEAD STORY", font=font(SANS_B, 18), fill=RED)
    ly += 28
    ly = para(d, (lx, ly),
              "US military carries out first firing-squad execution since 1961",
              font(SERIF_B, 33), lw, leading=1.12)
    ly += 8
    ly = para(d, (lx, ly),
              "Former US Army major Nidal Malik Hasan was executed by firing squad "
              "at Fort Hood, Texas, on Saturday — the same base where he shot dead "
              "13 people in 2009. The US Supreme Court refused a final bid to halt it.",
              font(SANS, 19), lw, leading=1.32)
    ly += 10
    d.text((lx, ly), "Source: BBC / Reuters  ·  6 December 2026",
           font=font(SANS, 16), fill=GREY)
    # lead scene, right side
    scene_fort_hood(d, (M + 596, lead_top + 14, W - M - 14, lead_top + lead_h - 14))
    d.rectangle([M + 596, lead_top + 14, W - M - 14, lead_top + lead_h - 14],
                outline=INK, width=1)
    y = lead_top + lead_h + 22

    # ---- three smaller cards ----
    card_w = (W - 2 * M - 2 * 16) // 3
    card_h = 380
    cards = [
        ("CHINA", "Tunnel blaze kills 26 on expressway",
         "A truck caught fire in the Jikeng tunnel on the Shenyang–Haikou "
         "expressway in Fujian late on Friday; 26 people trapped inside were killed, "
         "state media said.",
         "Source: Japan Today  ·  6 December 2026",
         scene_tunnel),
        ("MIDDLE EAST", "Saudi coalition answers Houthi threat to Riyadh",
         "The Saudi-led coalition said on Saturday it had launched a “decisive "
         "military response” after Houthi attacks on Saudi territory.",
         "Source: Japan Today  ·  6 December 2026",
         scene_riyadh),
        ("PAKISTAN", "Eight hostages die in attack on gold mine",
         "Militants attacked Barrick Mining's Reko Diq copper-gold mine in "
         "Balochistan; eight hostages were killed and all seven gunmen were "
         "shot dead, Pakistan said.",
         "Source: SCMP  ·  6 December 2026",
         scene_mine),
    ]
    for i, (kicker, head, body, src, scene) in enumerate(cards):
        cx = M + i * (card_w + 16)
        d.rectangle([cx, y, cx + card_w, y + card_h], outline=INK, width=2)
        scene(d, (cx + 10, y + 10, cx + card_w - 10, y + 150))
        d.rectangle([cx + 10, y + 10, cx + card_w - 10, y + 150], outline=INK, width=1)
        ty = y + 162
        d.text((cx + 14, ty), kicker, font=font(SANS_B, 15), fill=RED)
        ty += 24
        ty = para(d, (cx + 14, ty), head, font(SERIF_B, 21), card_w - 28, leading=1.15)
        ty += 6
        ty = para(d, (cx + 14, ty), body, font(SANS, 16), card_w - 28, leading=1.3)
        d.text((cx + 14, y + card_h - 30), src, font=font(SANS, 13), fill=GREY)

    y += card_h + 20
    d.line([(M, y), (W - M, y)], fill=INK, width=2)
    y += 10
    d.text((M, y), "All stories as reported on Sunday 6 December 2026. Timings inside each story are as stated by its source.",
           font=font(SANS, 15), fill=GREY)

    img.save("assets/frontpage.png", optimize=True)
    print("saved assets/frontpage.png", img.size)


if __name__ == "__main__":
    main()
