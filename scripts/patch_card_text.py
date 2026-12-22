#!/usr/bin/env python3
"""Ganti HANYA tulisan pada card.gif profil, desain asli dipertahankan.

Membaca card.gif asli dari git history, menghapus baris teks lama dengan
inpainting latar, lalu menggambar teks baru di posisi dan warna yang sama.
Nama, chip tech stack, Gojo, latar, bar pink, dan animasi tidak diubah.
Koordinat baris diukur dari piksel frame asli (960x542).
"""
from PIL import Image, ImageDraw, ImageFont

SRC = "/tmp/card-original.gif"
DST = "/home/hatch/workspace/profile-github/assets/card.gif"
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

# (kotak hapus, teks baru, font, ukuran, tracking, warna, x teks, y puncak huruf)
LINES = [
    ((55, 44, 215, 84), "Hi, I'm", FONT, 30, 0, (200, 216, 224), 62, 50),
    ((55, 261, 560, 306), "Software developer, into AI", FONT, 29, 0,
     (125, 205, 235), 60, 267),
    ((55, 325, 135, 347), "STUDYING", FONT_SEMI, 16, 2,
     (150, 166, 182), 61, 330),
    ((55, 349, 505, 380), "Informatics at Telkom University", FONT, 28, 0,
     (242, 245, 249), 62, 355),
    ((78, 480, 550, 518), "Open to work and projects. Just say hi.", FONT, 25, 0,
     (232, 234, 244), 88, 488),
]


def inpaint(img, box):
    """Hapus isi kotak dengan interpolasi horizontal dari tepi kiri dan kanan."""
    x0, y0, x1, y1 = box
    px = img.load()
    w, _ = img.size
    lx = max(x0 - 2, 0)
    rx = min(x1 + 2, w - 1)
    for y in range(y0, y1):
        lc = px[lx, y]
        rc = px[rx, y]
        # tepi yang terlalu terang (bintang, lengan Gojo) diganti sisi gelapnya
        if sum(rc) > 300:
            rc = lc
        if sum(lc) > 300:
            lc = rc
        span = max(rx - lx, 1)
        for x in range(x0, x1):
            t = (x - lx) / span
            px[x, y] = tuple(int(lc[i] + (rc[i] - lc[i]) * t) for i in range(3))


def fit_font(draw, text, font_path, size, max_width, tracking):
    while size > 10:
        font = ImageFont.truetype(font_path, size)
        width = draw.textlength(text, font=font) + tracking * max(len(text) - 1, 0)
        if width <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(font_path, size)


def patch_frame(frame):
    img = frame.convert("RGB")
    draw = ImageDraw.Draw(img)
    for box, text, font_path, size, tracking, color, tx, cap_top in LINES:
        inpaint(img, box)
        font = fit_font(draw, text, font_path, size, box[2] - tx, tracking)
        bbox = draw.textbbox((0, 0), text, font=font)
        ty = cap_top - bbox[1]
        if tracking:
            x = tx
            for ch in text:
                draw.text((x, ty), ch, font=font, fill=color)
                x += draw.textlength(ch, font=font) + tracking
        else:
            draw.text((tx, ty), text, font=font, fill=color)
    return img


def main():
    src = Image.open(SRC)
    frames = []
    try:
        while True:
            frames.append(src.convert("RGB").copy())
            src.seek(src.tell() + 1)
    except EOFError:
        pass
    duration = src.info.get("duration", 90)
    print(f"frame asli: {len(frames)}, durasi: {duration}ms, ukuran: {src.size}")

    patched = [patch_frame(f) for f in frames]
    patched[0].save("/tmp/card-patched-frame0.png")

    gif_frames = [f.quantize(colors=256, method=Image.MEDIANCUT) for f in patched]
    gif_frames[0].save(
        DST,
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
    )
    import os
    print(f"tersimpan: {DST} ({os.path.getsize(DST)} byte)")


if __name__ == "__main__":
    main()
