#!/usr/bin/env python3
"""Build assets/card.gif, the profile hero card.

Dark purple starry background, Gojo cutout floating on the right,
simple English words on the left. Stars twinkle over 12 frames.
Run from the repo root: python3 scripts/build_card.py
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 960, 542
SS = 2  # supersample factor, downscaled at the end for crisp text

NOTO = "/usr/share/fonts/truetype/noto"
FONTS = {
    "xbold": f"{NOTO}/NotoSans-ExtraBold.ttf",
    "bold": f"{NOTO}/NotoSans-Bold.ttf",
    "semi": f"{NOTO}/NotoSans-SemiBold.ttf",
    "med": f"{NOTO}/NotoSans-Medium.ttf",
    "reg": f"{NOTO}/NotoSans-Regular.ttf",
}


def font(name, size):
    return ImageFont.truetype(FONTS[name], int(size * SS))


def fit_font(draw, name, text, size, max_width):
    """Shrink font size until text fits max_width (final pixels)."""
    while size > 10:
        f = font(name, size)
        if draw.textlength(text, font=f) / SS <= max_width:
            return f, size
        size -= 1
    return font(name, size), size


def background():
    """Diagonal gradient, deep navy to purple, with soft glows."""
    small_w, small_h = 240, 136
    img = Image.new("RGB", (small_w, small_h))
    px = img.load()
    top = (10, 6, 32)      # #0a0620
    mid = (30, 10, 64)
    bottom = (58, 16, 96)  # purple glow at bottom left in the old card
    for y in range(small_h):
        for x in range(small_w):
            t = (x / small_w) * 0.35 + (y / small_h) * 0.65
            if t < 0.5:
                a, b, u = top, mid, t * 2
            else:
                a, b, u = mid, bottom, (t - 0.5) * 2
            px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
    img = img.resize((W * SS, H * SS), Image.BICUBIC).convert("RGBA")

    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    # cyan glow behind Gojo, magenta glow low left
    gd.ellipse([560 * SS, -160 * SS, 1120 * SS, 400 * SS], fill=(14, 116, 144, 90))
    gd.ellipse([-220 * SS, 300 * SS, 420 * SS, 700 * SS], fill=(134, 25, 143, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * SS))
    img.alpha_composite(glow)
    return img


def draw_gojo(img):
    d = ImageDraw.Draw(img, "RGBA")
    # rings behind Gojo, cyan inside, magenta outside
    cx, cy = 772 * SS, 238 * SS
    for r, color, width in [
        (196, (56, 189, 248, 190), 3),
        (216, (217, 70, 239, 110), 2),
    ]:
        d.ellipse([cx - r * SS, cy - r * SS, cx + r * SS, cy + r * SS],
                  outline=color, width=width * SS)

    cut = Image.open(ROOT / "scripts" / "gojo-cutout.png").convert("RGBA")
    gh = 540 * SS
    gw = int(cut.width * gh / cut.height)
    cut = cut.resize((gw, gh), Image.LANCZOS)
    # fade the bottom edge into the background like the old card
    alpha = cut.getchannel("A")
    fade = Image.new("L", (1, gh), 255)
    for y in range(gh):
        edge = gh - 70 * SS
        if y > edge:
            fade.putpixel((0, y), int(255 * (gh - y) / (70 * SS)))
    alpha = Image.composite(alpha, Image.new("L", cut.size, 0),
                            fade.resize(cut.size))
    cut.putalpha(alpha)
    img.alpha_composite(cut, (W * SS - gw + 34 * SS, 8 * SS))


def draw_text(img):
    d = ImageDraw.Draw(img, "RGBA")
    x = 56 * SS
    white = (248, 250, 252, 255)
    soft = (203, 213, 225, 255)
    cyan = (125, 211, 252, 255)
    gray = (148, 163, 184, 255)

    d.text((x, 40 * SS), "Hi, I'm", font=font("reg", 30), fill=soft)
    d.text((x, 82 * SS), "Bintang", font=font("xbold", 94), fill=white)
    d.text((x, 180 * SS), "Yudhistira", font=font("xbold", 94), fill=white)

    role = "Software developer, into AI"
    f, _ = fit_font(d, "med", role, 35, 540)
    d.text((x, 292 * SS), role, font=f, fill=cyan)
    # pink underline bar
    d.rounded_rectangle([x, 342 * SS, x + 210 * SS, 348 * SS],
                        radius=2 * SS, fill=(232, 121, 249, 255))

    study = "Informatics student at Telkom University"
    f, _ = fit_font(d, "reg", study, 30, 482)
    d.text((x, 366 * SS), study, font=f, fill=white)

    d.text((x, 420 * SS), "T E C H   S T A C K", font=font("semi", 15), fill=gray)
    chips = ["Next.js", "TypeScript", "Flutter", "Laravel", "Python"]
    chip_font, size = fit_font(d, "med", " ".join(chips), 21, 352)
    pad, gap, chip_h = 15, 11, 40
    cx = x
    for chip in chips:
        tw = d.textlength(chip, font=chip_font) / SS
        w = tw + pad * 2
        d.rounded_rectangle(
            [cx, 448 * SS, cx + w * SS, (448 + chip_h) * SS],
            radius=10 * SS, fill=(15, 10, 40, 200),
            outline=(148, 163, 184, 220), width=2 * SS)
        d.text((cx + pad * SS, (448 + chip_h / 2) * SS), chip,
               font=chip_font, fill=white, anchor="lm")
        cx += (w + gap) * SS

    open_line = "Open to work and projects. Just say hi."
    f, _ = fit_font(d, "reg", open_line, 25, 488)
    d.ellipse([x, 510 * SS, x + 11 * SS, 521 * SS], fill=(56, 189, 248, 255))
    d.text((x + 24 * SS, 504 * SS), open_line, font=f, fill=white)


def stars_layer(frame_index, total_frames, stars):
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for sx, sy, r, color, phase in stars:
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(
            phase + 2 * math.pi * frame_index / total_frames))
        a = int(230 * tw)
        d.ellipse([(sx - r) * SS, (sy - r) * SS, (sx + r) * SS, (sy + r) * SS],
                  fill=color + (a,))
    return layer


def main():
    base = background()
    draw_gojo(base)
    draw_text(base)

    rng = random.Random(20261222)
    palette = [(255, 255, 255), (125, 211, 252), (240, 171, 252), (196, 181, 253)]
    stars = [
        (rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.6),
         rng.choice(palette), rng.uniform(0, 2 * math.pi))
        for _ in range(110)
    ]

    total = 10
    frames = []
    for i in range(total):
        frame = base.copy()
        frame.alpha_composite(stars_layer(i, total, stars))
        frames.append(frame.resize((W, H), Image.LANCZOS).convert("RGB"))

    # one shared palette keeps the file small and stops color flicker
    master = frames[0].quantize(colors=160, method=Image.MEDIANCUT,
                                 dither=Image.NONE)
    quantized = [master] + [
        f.quantize(palette=master, dither=Image.NONE)
        for f in frames[1:]
    ]
    out = ROOT / "assets" / "card.gif"
    quantized[0].save(out, save_all=True, append_images=quantized[1:],
                      duration=160, loop=0, optimize=True)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
