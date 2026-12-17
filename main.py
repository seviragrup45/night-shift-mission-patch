#!/usr/bin/env python3
"""Night Shift Operator: retro-futuristic mission patch.

Deterministic, stdlib + PIL only, no network. Draws one 1024x1024
high-contrast circular mission patch: a faceless screen-headed robot
operator (blank dark screen, only a crescent-moon reflection), retro
concentric sun stripes, crescent moon, satellite orbit, stitched cream
rim, and bold curved lettering NIGHT SHIFT / OPERATOR with a chest
console reading 03:00.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 3                 # supersample factor, downscaled at the end
W = 1024 * SS
CX = CY = 512 * SS

NAVY = (16, 23, 54)
DEEP = (10, 14, 36)
SCENE = (22, 32, 74)
CREAM = (244, 233, 212)
ORANGE = (255, 122, 26)
RED = (230, 59, 46)
TEAL = (31, 182, 166)
YELLOW = (255, 197, 61)


def s(v):
    return int(round(v * SS))


def font(size):
    size = s(size)
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        pass
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def disc(d, cx, cy, r, fill, outline=None, width=1):
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)],
              fill=fill, outline=outline, width=s(width))


def sparkle(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((s(cx + rad * math.cos(ang)), s(cy + rad * math.sin(ang))))
    d.polygon(pts, fill=fill)


def crescent(img, cx, cy, r, fill, bite_dx, bite_dy, bite_r):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)], fill=255)
    md.ellipse([s(cx + bite_dx - bite_r), s(cy + bite_dy - bite_r),
                s(cx + bite_dx + bite_r), s(cy + bite_dy + bite_r)], fill=0)
    img.paste(Image.new("RGB", img.size, fill), (0, 0), mask)


def curved_text(img, text, radius, center_deg, size, fill, flip=False,
                tracking=1.12):
    f = font(size)
    stroke = max(2, s(size) // 22)
    widths = []
    for ch in text:
        bbox = ImageDraw.Draw(Image.new("RGB", (8, 8))).textbbox(
            (0, 0), ch, font=f, stroke_width=stroke)
        widths.append((bbox[2] - bbox[0]) * tracking)
    total_arc = sum(widths) / s(radius)
    ang = math.radians(center_deg) + (total_arc / 2 if flip else -total_arc / 2)
    for ch, wpx in zip(text, widths):
        step = wpx / s(radius)
        a = ang + (-step / 2 if flip else step / 2)
        tile = s(size * 2)
        t = Image.new("RGBA", (tile, tile), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        td.text((tile / 2, tile / 2), ch, font=f, fill=fill + (255,),
                anchor="mm", stroke_width=stroke, stroke_fill=fill + (255,))
        deg = math.degrees(a)
        rot = (90 - deg) if flip else -(deg + 90)
        t = t.rotate(rot, resample=Image.BICUBIC, center=(tile / 2, tile / 2))
        x = CX + s(radius) * math.cos(a)
        y = CY + s(radius) * math.sin(a)
        img.paste(t, (int(x - tile / 2), int(y - tile / 2)), t)
        ang += -step if flip else step


def main():
    img = Image.new("RGB", (W, W), DEEP)
    d = ImageDraw.Draw(img, "RGBA")

    # faint stars in the corners outside the patch
    for x, y, r in [(60, 70, 7), (950, 60, 9), (80, 950, 8), (960, 940, 7),
                    (150, 40, 5), (880, 985, 5)]:
        sparkle(d, x, y, r, (120, 130, 180))

    # patch body: cream rim, navy lettering band, orange ring, scene disc
    disc(d, 512, 512, 498, CREAM)
    disc(d, 512, 512, 482, NAVY)
    disc(d, 512, 512, 408, ORANGE)
    disc(d, 512, 512, 396, SCENE)

    # ---- scene, clipped to the inner disc ----
    scene = Image.new("RGB", (W, W), SCENE)
    sd = ImageDraw.Draw(scene, "RGBA")
    # retro concentric sun stripes behind the operator
    for r, col in [(352, RED), (330, SCENE), (312, ORANGE), (290, SCENE),
                   (272, YELLOW), (250, SCENE), (232, CREAM)]:
        disc(sd, 512, 585, r, col)
    # ground
    sd.rectangle([0, s(782), W, W], fill=DEEP)
    sd.line([0, s(782), W, s(782)], fill=ORANGE, width=s(6))
    for gx in range(180, 880, 70):
        for gy, gr in [(820, 4), (862, 5), (910, 6)]:
            disc(sd, gx + (gy % 3) * 8, gy, gr, (70, 85, 140))
    # stars
    for x, y, r, col in [(250, 215, 13, CREAM), (770, 200, 11, YELLOW),
                         (845, 320, 9, CREAM), (185, 420, 9, CREAM),
                         (700, 150, 8, CREAM), (330, 150, 8, YELLOW)]:
        sparkle(sd, x, y, r, col)
    # big crescent moon, upper left
    crescent(scene, 292, 318, 82, YELLOW, 38, -22, 72)
    sd = ImageDraw.Draw(scene, "RGBA")
    # satellite orbit (behind operator), tilted ellipse
    orbit = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([s(512 - 398), s(580 - 132), s(512 + 398), s(580 + 132)],
               outline=TEAL + (255,), width=s(7))
    orbit = orbit.rotate(13, resample=Image.BICUBIC, center=(CX, s(580)))
    scene.paste(Image.alpha_composite(scene.convert("RGBA"), orbit).convert("RGB"), (0, 0))
    sd = ImageDraw.Draw(scene, "RGBA")

    # ---- operator (faceless: blank screen head) ----
    # arms
    for x0, x1 in [(352, 298), (672, 726)]:
        sd.line([s(x0), s(600), s(x1), s(752)], fill=TEAL, width=s(66))
        disc(sd, x1, 752, 33, TEAL)
        disc(sd, x1, 766, 40, CREAM, outline=NAVY, width=7)
    # body suit
    sd.polygon([(s(332), s(548)), (s(692), s(548)), (s(642), s(838)),
                (s(382), s(838))], fill=TEAL, outline=NAVY, width=s(9))
    # shoulder pads
    disc(sd, 352, 566, 52, ORANGE, outline=NAVY, width=8)
    disc(sd, 672, 566, 52, ORANGE, outline=NAVY, width=8)
    # chest console with the shift clock
    sd.rounded_rectangle([s(392), s(592), s(632), s(740)], radius=s(34),
                         fill=NAVY, outline=CREAM, width=s(7))
    f_clock = font(78)
    sd.text((CX, s(660)), "03:00", font=f_clock, fill=CREAM, anchor="mm",
            stroke_width=max(2, s(78) // 22), stroke_fill=CREAM)
    for i, col in enumerate([RED, YELLOW, TEAL]):
        disc(sd, 462 + i * 50, 772, 16, col, outline=CREAM, width=5)
    # belt
    sd.rectangle([s(398), s(806), s(626), s(838)], fill=ORANGE)
    # neck collar
    sd.polygon([(s(452), s(512)), (s(572), s(512)), (s(596), s(556)),
                (s(428), s(556))], fill=ORANGE, outline=NAVY, width=s(7))
    # head dome (cream shell)
    sd.pieslice([s(512 - 168), s(408 - 168), s(512 + 168), s(408 + 168)],
                start=180, end=360, fill=CREAM, outline=NAVY, width=s(9))
    sd.rectangle([s(344), s(408), s(680), s(516)], fill=CREAM)
    sd.line([s(344), s(408), s(344), s(516)], fill=NAVY, width=s(9))
    sd.line([s(680), s(408), s(680), s(516)], fill=NAVY, width=s(9))
    sd.line([s(344), s(516), s(680), s(516)], fill=NAVY, width=s(9))
    # antenna with orange beacon (no ear-like parts)
    sd.line([CX, s(248), CX, s(188)], fill=CREAM, width=s(13))
    disc(sd, 512, 172, 24, ORANGE, outline=NAVY, width=7)
    disc(sd, 503, 163, 7, CREAM)
    sd.polygon([(CX, s(252)), (s(534), s(274)), (CX, s(296)), (s(490), s(274))],
               fill=TEAL, outline=NAVY, width=s(5))
    # blank screen: empty dark glass, moon reflection only, no face
    sd.rounded_rectangle([s(390), s(298), s(634), s(482)], radius=s(64),
                         fill=DEEP, outline=TEAL, width=s(7))
    crescent(scene, 458, 368, 34, YELLOW, 16, -9, 30)
    sd = ImageDraw.Draw(scene, "RGBA")
    sparkle(sd, 568, 338, 15, CREAM)
    sd.polygon([(s(430), s(482)), (s(540), s(298)), (s(600), s(298)),
                (s(490), s(482))], fill=(255, 255, 255, 34))
    # satellite on the orbit, right side
    sd.line([s(748), s(492), s(862), s(492)], fill=CREAM, width=s(10))
    sd.rectangle([s(742), s(468), s(788), s(516)], fill=TEAL, outline=NAVY, width=s(5))
    sd.rectangle([s(824), s(468), s(868), s(516)], fill=TEAL, outline=NAVY, width=s(5))
    sd.rounded_rectangle([s(788), s(464), s(824), s(520)], radius=s(10),
                         fill=CREAM, outline=NAVY, width=s(6))
    disc(sd, 806, 492, 10, ORANGE)

    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(
        [s(512 - 396), s(512 - 396), s(512 + 396), s(512 + 396)], fill=255)
    img.paste(scene, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(512 - 396), s(512 - 396), s(512 + 396), s(512 + 396)],
              outline=ORANGE, width=s(9))

    # ---- curved lettering on the band ----
    curved_text(img, "NIGHT SHIFT", 444, -90, 64, CREAM)
    curved_text(img, "OPERATOR", 444, 90, 64, CREAM, flip=True)
    d = ImageDraw.Draw(img, "RGBA")
    for deg in range(0, 360, 6):
        d.arc([s(512 - 490), s(512 - 490), s(512 + 490), s(512 + 490)],
              start=deg, end=deg + 3, fill=NAVY, width=s(5))
    sparkle(d, 68, 512, 24, ORANGE)
    sparkle(d, 956, 512, 24, ORANGE)

    out = img.resize((1024, 1024), Image.LANCZOS)
    path = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        path = "entry.png"
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
