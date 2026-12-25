"""Dynamic theme-aware social media renderer (images, carousels, and H.264 videos)."""

import math
import os
from typing import Callable, Dict, List, Optional, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()

SERIF_BOLD = [
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/System/Library/Fonts/Supplemental/Didot.ttc",
    "/System/Library/Fonts/Supplemental/Baskerville.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]
SERIF_ITALIC = [
    "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
    "/System/Library/Fonts/Supplemental/Bodoni 72.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
]
SANS = [
    "/System/Library/Fonts/Supplemental/Futura.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(candidates: List[str], size: int):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def fit_cover(im: Image.Image, w: int, h: int, centering=(0.5, 0.36)) -> Image.Image:
    return ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS, centering=centering)


def make_vignette_bg(w: int, h: int, base: Tuple[int, int, int], glow: Tuple[int, int, int]) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w * 0.5, h * 0.34
    dist = np.sqrt(((xx - cx) / (w * 0.68)) ** 2 + ((yy - cy) / (h * 0.68)) ** 2)
    t = np.clip(1.0 - dist, 0.0, 1.0) ** 1.5
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for c in range(3):
        arr[:, :, c] = np.clip(base[c] + (glow[c] - base[c]) * t, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def draw_tracked_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill, tracking: int = 4):
    if not text:
        return
    if tracking == 0:
        draw.text((cx, y), text, font=font, fill=fill, anchor="mm")
        return
    widths = [draw.textbbox((0, 0), ch, font=font)[2] for ch in text]
    total_w = sum(widths) + tracking * (len(text) - 1)
    x = cx - total_w / 2
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill, anchor="lm")
        x += cw + tracking


def draw_ornament_line(draw: ImageDraw.ImageDraw, cx: float, y: float, half_len: int, color):
    draw.line([(cx - half_len, y), (cx - 12, y)], fill=color, width=2)
    draw.line([(cx + 12, y), (cx + half_len, y)], fill=color, width=2)
    d = 5
    draw.polygon([(cx, y - d), (cx + d, y), (cx, y + d), (cx - d, y)], fill=color)


def paste_framed(canvas: Image.Image, im: Image.Image, box, centering=(0.5, 0.36), border_w=2, border_color=(218, 178, 92)):
    x0, y0, x1, y1 = box
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    cropped = fit_cover(im, w, h, centering=centering)
    canvas.paste(cropped, (x0, y0))
    if border_w > 0:
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([x0, y0, x1 - 1, y1 - 1], outline=border_color, width=border_w)


def load_pil_images(image_paths: List[str], video_paths: List[str], max_load: int = 16) -> List[Image.Image]:
    """Load images cleanly, and extract poster frames from videos if needed."""
    loaded: List[Image.Image] = []
    # Evenly sample images for visual variety across the album
    selected = image_paths
    if len(image_paths) > max_load:
        step = len(image_paths) / max_load
        selected = [image_paths[int(i * step)] for i in range(max_load)]

    for p in selected:
        try:
            with Image.open(p) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
                loaded.append(im.copy())
        except Exception:
            continue

    # If user uploaded ONLY videos (or very few photos), pull crisp key frames from videos
    if len(loaded) < 6 and video_paths:
        for vp in video_paths:
            cap = cv2.VideoCapture(vp)
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if total <= 0:
                cap.release()
                continue
            for frac in [0.15, 0.35, 0.55, 0.75, 0.90]:
                if len(loaded) >= max_load:
                    break
                cap.set(cv2.CAP_PROP_POS_FRAMES, int(total * frac))
                ok, fr = cap.read()
                if ok:
                    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
                    im.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
                    loaded.append(im)
            cap.release()

    if not loaded:
        raise ValueError("No readable images or videos were found. Please upload valid media files.")
    return loaded


def pick(imgs: List[Image.Image], idx: int) -> Image.Image:
    return imgs[idx % len(imgs)]


# ── Image & Collage Generators ──────────────────────────────────────────────

def render_instagram_feed(imgs: List[Image.Image], meta: Dict, theme: Dict, out_path: str):
    W, H = 1080, 1350
    canvas = make_vignette_bg(W, H, theme["bg_dark"], theme["bg_glow"])
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([22, 22, W - 22, H - 22], outline=theme["accent_dim"], width=1)
    draw.rectangle([30, 30, W - 30, H - 30], outline=theme["accent"], width=2)

    eyebrow = (meta["organization"] or meta["eyebrow"]).upper()[:38]
    draw_tracked_text(draw, W // 2, 78, eyebrow, load_font(SANS, 21), theme["accent_light"], tracking=6)
    draw.text((W // 2, 130), meta["title"][:28], font=load_font(SERIF_BOLD, 54), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(draw, W // 2, 178, 175, theme["accent"])
    sub_line = "  •  ".join([s for s in [meta["eyebrow"].upper(), meta["date_text"].upper()] if s])[:46]
    draw_tracked_text(draw, W // 2, 206, sub_line or "HIGHLIGHT COLLAGE", load_font(SANS, 17), theme["text_muted"], tracking=4)

    m, g = 52, 14
    bc = theme["accent"]
    paste_framed(canvas, pick(imgs, 0), (m, 238, 650, 868), border_color=bc)
    paste_framed(canvas, pick(imgs, 1), (650 + g, 238, W - m, 546), border_color=bc)
    paste_framed(canvas, pick(imgs, 2), (650 + g, 546 + g, W - m, 868), border_color=bc)

    bw = (W - 2 * m - 2 * g) // 3
    by0, by1 = 868 + g, 1226
    paste_framed(canvas, pick(imgs, 3), (m, by0, m + bw, by1), border_color=bc)
    paste_framed(canvas, pick(imgs, 4), (m + bw + g, by0, m + 2 * bw + g, by1), border_color=bc)
    paste_framed(canvas, pick(imgs, 5), (m + 2 * (bw + g), by0, W - m, by1), border_color=bc)

    draw_ornament_line(draw, W // 2, 1262, 110, theme["accent_dim"])
    draw_tracked_text(draw, W // 2, 1292, meta["subtitle"].upper()[:52], load_font(SANS, 15), theme["accent_light"], tracking=3)
    canvas.save(out_path, quality=93)


def _make_polaroid(im: Image.Image, pw: int, ph: int, angle: float, caption: str, theme: Dict):
    pad_s, pad_t, pad_b = 18, 18, 66
    card = Image.new("RGBA", (pw + 2 * pad_s, ph + pad_t + pad_b), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    pbg = theme["polaroid_bg"] + (255,)
    draw.rectangle([0, 0, card.width - 1, card.height - 1], fill=pbg, outline=(215, 210, 198, 255), width=2)
    card.paste(fit_cover(im, pw, ph, centering=(0.5, 0.35)), (pad_s, pad_t))
    draw.text((card.width // 2, pad_t + ph + 33), caption, font=load_font(SERIF_ITALIC, 22), fill=theme["polaroid_text"] + (255,), anchor="mm")
    tape = Image.new("RGBA", (82, 22), theme["accent"] + (200,))
    card.alpha_composite(tape, ((card.width - 82) // 2, -2))
    rot = card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    sh = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), (0, 0), rot.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(13))
    return rot, sh


def render_snapchat_story(imgs: List[Image.Image], meta: Dict, theme: Dict, out_path: str):
    W, H = 1080, 1920
    canvas = make_vignette_bg(W, H, theme["bg_dark"], theme["bg_glow"]).convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([28, 28, W - 28, H - 28], outline=theme["accent_dim"], width=2)

    eyebrow = (meta["organization"] or meta["eyebrow"]).upper()[:32]
    draw_tracked_text(draw, W // 2, 108, eyebrow, load_font(SANS, 22), theme["accent_light"], tracking=6)
    draw.text((W // 2, 174), meta["title"][:22], font=load_font(SERIF_BOLD, 70), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(draw, W // 2, 234, 155, theme["accent"])
    draw_tracked_text(draw, W // 2, 268, meta["eyebrow"].upper()[:36], load_font(SANS, 19), theme["text_muted"], tracking=4)

    caps = meta["chapters"][:4] + ["unforgettable", "forever grateful"]
    layout = [
        (380, 290, -5, (60, 340)),
        (340, 320, 6, (590, 360)),
        (400, 340, 4, (510, 790)),
        (380, 285, -7, (55, 810)),
        (390, 410, -2, (140, 1210)),
        (360, 340, 5, (560, 1265)),
    ]
    for i, (pw, ph, ang, pos) in enumerate(layout):
        rot, sh = _make_polaroid(pick(imgs, i), pw, ph, ang, caps[i].lower(), theme)
        canvas.alpha_composite(sh, (pos[0] + 10, pos[1] + 14))
        canvas.alpha_composite(rot, pos)

    draw = ImageDraw.Draw(canvas)
    footer = (meta["date_text"] or meta["subtitle"]).upper()[:46]
    draw_tracked_text(draw, W // 2, 1815, footer, load_font(SANS, 18), theme["accent_light"], tracking=4)
    canvas.convert("RGB").save(out_path, quality=93)


def render_linkedin_banner(imgs: List[Image.Image], meta: Dict, theme: Dict, out_path: str):
    W, H = 1920, 1080
    canvas = make_vignette_bg(W, H, theme["bg_dark"], theme["bg_glow"])
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([28, 28, W - 28, H - 28], outline=theme["accent_dim"], width=1)
    draw.rectangle([38, 38, W - 38, H - 38], outline=theme["accent"], width=2)

    lx = 415
    eyebrow = (meta["organization"] or meta["eyebrow"]).upper()[:32]
    draw_tracked_text(draw, lx, 270, eyebrow, load_font(SANS, 25), theme["accent_light"], tracking=7)
    draw_ornament_line(draw, lx, 326, 135, theme["accent"])

    words = meta["title"].split()
    if len(words) >= 2:
        line1 = words[0]
        line2 = " ".join(words[1:])[:20]
        draw.text((lx, 418), line1, font=load_font(SERIF_BOLD, 88), fill=theme["accent"], anchor="mm")
        draw.text((lx, 506), line2, font=load_font(SERIF_BOLD, 74), fill=theme["text_primary"], anchor="mm")
    else:
        draw.text((lx, 462), meta["title"][:20], font=load_font(SERIF_BOLD, 80), fill=theme["text_primary"], anchor="mm")

    draw_tracked_text(draw, lx, 592, meta["eyebrow"].upper()[:28], load_font(SANS, 26), theme["accent_light"], tracking=8)
    draw.line([(lx - 90, 650), (lx + 90, 650)], fill=theme["accent_dim"], width=2)

    sub = meta["subtitle"]
    mid = len(sub) // 2
    if len(sub) > 28 and " " in sub[mid - 8 : mid + 8]:
        sp = sub.find(" ", mid - 8)
        draw.text((lx, 706), sub[:sp], font=load_font(SERIF_ITALIC, 28), fill=theme["text_muted"], anchor="mm")
        draw.text((lx, 748), sub[sp + 1 :], font=load_font(SERIF_ITALIC, 28), fill=theme["text_muted"], anchor="mm")
    else:
        draw.text((lx, 724), sub[:46], font=load_font(SERIF_ITALIC, 28), fill=theme["text_muted"], anchor="mm")

    if meta["person_name"] or meta["date_text"]:
        foot = "  •  ".join([x for x in [meta["person_name"].upper(), meta["date_text"].upper()] if x])
        draw_tracked_text(draw, lx, 840, foot[:40], load_font(SANS, 19), theme["accent_dim"], tracking=5)

    rx0, ry0, rx1, ry1 = 810, 82, W - 82, H - 82
    g = 16
    mid_x = rx0 + (rx1 - rx0) * 56 // 100
    mid_y = ry0 + (ry1 - ry0) // 2
    bc = theme["accent"]
    paste_framed(canvas, pick(imgs, 0), (rx0, ry0, mid_x - g // 2, mid_y - g // 2), border_color=bc)
    paste_framed(canvas, pick(imgs, 1), (mid_x + g // 2, ry0, rx1, mid_y + 110), border_color=bc)
    paste_framed(canvas, pick(imgs, 2), (rx0, mid_y + g // 2, mid_x - g // 2, ry1), border_color=bc)
    paste_framed(canvas, pick(imgs, 3), (mid_x + g // 2, mid_y + 110 + g, rx1, ry1), border_color=bc)
    canvas.save(out_path, quality=93)


def render_x_post(imgs: List[Image.Image], meta: Dict, theme: Dict, out_path: str):
    W, H = 1600, 900
    canvas = make_vignette_bg(W, H, theme["bg_dark"], theme["bg_glow"])
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([20, 20, W - 20, H - 20], outline=theme["accent"], width=2)

    draw_tracked_text(draw, W // 2, 74, (meta["organization"] or meta["eyebrow"]).upper()[:42], load_font(SANS, 20), theme["accent_light"], tracking=7)
    draw.text((W // 2, 130), meta["title"][:34], font=load_font(SERIF_BOLD, 62), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(draw, W // 2, 180, 180, theme["accent"])

    m, g = 58, 20
    cw = (W - 2 * m - 2 * g) // 3
    y0, y1 = 222, 768
    for i in range(3):
        x0 = m + i * (cw + g)
        paste_framed(canvas, pick(imgs, i), (x0, y0, x0 + cw, y1), border_color=theme["accent"])

    footer = "  •  ".join([x for x in [meta["eyebrow"].upper(), meta["date_text"].upper(), meta["subtitle"].upper()[:34]] if x])
    draw_tracked_text(draw, W // 2, 825, footer[:72], load_font(SANS, 17), theme["text_muted"], tracking=4)
    canvas.save(out_path, quality=93)


def render_facebook_mosaic(imgs: List[Image.Image], meta: Dict, theme: Dict, out_path: str):
    W, H = 1800, 2400
    canvas = Image.new("RGB", (W, H), theme["bg_dark"])
    draw = ImageDraw.Draw(canvas)

    header_h, footer_h = 220, 130
    m, g = 42, 14
    cols, rows = 3, 4
    cw = (W - 2 * m - (cols - 1) * g) // cols
    ch = (H - header_h - footer_h - (rows - 1) * g) // rows

    eyebrow = "  •  ".join([x for x in [(meta["organization"] or "").upper(), meta["date_text"].upper()] if x]) or meta["eyebrow"].upper()
    draw_tracked_text(draw, W // 2, 66, eyebrow[:50], load_font(SANS, 23), theme["accent_light"], tracking=7)
    draw.text((W // 2, 130), meta["title"][:32], font=load_font(SERIF_BOLD, 64), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(draw, W // 2, 188, 220, theme["accent"])

    for idx in range(cols * rows):
        r, c = divmod(idx, cols)
        x0 = m + c * (cw + g)
        y0 = header_h + r * (ch + g)
        paste_framed(canvas, pick(imgs, idx), (x0, y0, x0 + cw, y0 + ch), border_w=2, border_color=theme["accent_dim"])

    draw_ornament_line(draw, W // 2, H - 84, 140, theme["accent_dim"])
    draw_tracked_text(draw, W // 2, H - 44, meta["subtitle"].upper()[:56], load_font(SANS, 20), theme["accent_light"], tracking=5)
    canvas.save(out_path, quality=92)


def render_carousel(imgs: List[Image.Image], meta: Dict, theme: Dict, out_dir: str) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    W, H = 1080, 1350
    paths: List[str] = []
    chapters = meta["chapters"]

    def base_slide(num: int, eyebrow: str):
        c = make_vignette_bg(W, H, theme["bg_dark"], theme["bg_glow"])
        d = ImageDraw.Draw(c)
        d.rectangle([24, 24, W - 24, H - 24], outline=theme["accent_dim"], width=1)
        top = "  •  ".join([x for x in [(meta["organization"] or "").upper(), eyebrow.upper()] if x])[:48]
        draw_tracked_text(d, W // 2, 66, top, load_font(SANS, 16), theme["accent_light"], tracking=5)
        dot_y, spacing = H - 58, 24
        sx = W // 2 - 2 * spacing
        for i in range(1, 6):
            cx = sx + (i - 1) * spacing
            if i == num:
                d.ellipse([cx - 6, dot_y - 6, cx + 6, dot_y + 6], fill=theme["accent"])
            else:
                d.ellipse([cx - 4, dot_y - 4, cx + 4, dot_y + 4], outline=theme["accent_dim"], width=2)
        return c, d

    # Slide 1: Cover
    c1, d1 = base_slide(1, meta["eyebrow"])
    paste_framed(c1, pick(imgs, 0), (68, 108, W - 68, 978), border_w=3, border_color=theme["accent"])
    d1.text((W // 2, 1058), meta["title"][:24], font=load_font(SERIF_BOLD, 66), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(d1, W // 2, 1118, 150, theme["accent"])
    draw_tracked_text(d1, W // 2, 1160, (meta["date_text"] or meta["eyebrow"]).upper()[:38], load_font(SANS, 18), theme["accent_light"], tracking=4)
    draw_tracked_text(d1, W // 2, 1218, "SWIPE FOR HIGHLIGHTS  ›", load_font(SANS, 17), theme["text_muted"], tracking=5)
    p1 = os.path.join(out_dir, "slide_1_cover.jpg")
    c1.save(p1, quality=93)
    paths.append(p1)

    # Slide 2: Stacked 2 photos
    c2, d2 = base_slide(2, chapters[1] if len(chapters) > 1 else "HIGHLIGHTS")
    d2.text((W // 2, 134), (chapters[1] if len(chapters) > 1 else "Highlights").title(), font=load_font(SERIF_BOLD, 54), fill=theme["text_primary"], anchor="mm")
    d2.text((W // 2, 184), meta["subtitle"][:58], font=load_font(SERIF_ITALIC, 22), fill=theme["text_muted"], anchor="mm")
    paste_framed(c2, pick(imgs, 1), (58, 228, W - 58, 718), border_color=theme["accent"])
    paste_framed(c2, pick(imgs, 2), (58, 738, W - 58, 1185), border_color=theme["accent"])
    p2 = os.path.join(out_dir, "slide_2_highlights.jpg")
    c2.save(p2, quality=93)
    paths.append(p2)

    # Slide 3 & 4: 3-photo storytelling slides
    hw = (W - 2 * 58 - 16) // 2
    for s_idx, base_i, fname in [(3, 3, "slide_3_moments.jpg"), (4, 6, "slide_4_memories.jpg")]:
        ch_name = chapters[min(s_idx - 1, len(chapters) - 1)]
        cs, ds = base_slide(s_idx, ch_name)
        ds.text((W // 2, 134), ch_name.title(), font=load_font(SERIF_BOLD, 54), fill=theme["text_primary"], anchor="mm")
        paste_framed(cs, pick(imgs, base_i), (58, 206, W - 58, 716), border_color=theme["accent"])
        paste_framed(cs, pick(imgs, base_i + 1), (58, 734, 58 + hw, 1190), border_color=theme["accent"])
        paste_framed(cs, pick(imgs, base_i + 2), (58 + hw + 16, 734, W - 58, 1190), border_color=theme["accent"])
        ps = os.path.join(out_dir, fname)
        cs.save(ps, quality=93)
        paths.append(ps)

    # Slide 5: Finale
    c5, d5 = base_slide(5, "FOREVER GRATEFUL")
    paste_framed(c5, pick(imgs, 9), (96, 120, W - 96, 860), border_w=3, border_color=theme["accent"])
    draw_ornament_line(d5, W // 2, 922, 160, theme["accent"])
    d5.text((W // 2, 994), "Here's to", font=load_font(SERIF_ITALIC, 44), fill=theme["accent_light"], anchor="mm")
    d5.text((W // 2, 1068), "What's Next", font=load_font(SERIF_BOLD, 72), fill=theme["text_primary"], anchor="mm")
    draw_tracked_text(d5, W // 2, 1152, (meta["organization"] or meta["eyebrow"]).upper()[:40], load_font(SANS, 19), theme["text_muted"], tracking=5)
    draw_tracked_text(d5, W // 2, 1218, "THANK YOU FOR BEING PART OF THE JOURNEY", load_font(SANS, 15), theme["accent_light"], tracking=4)
    p5 = os.path.join(out_dir, "slide_5_finale.jpg")
    c5.save(p5, quality=93)
    paths.append(p5)
    return paths


# ── Video Engine (Fast Sequential Decode + H.264 avc1) ──────────────────────

def _compose_bgr(bgr: np.ndarray, cw: int, ch: int, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
    fh, fw = bgr.shape[:2]
    if max((cw / ch) / (fw / fh), (fw / fh) / (cw / ch)) <= 1.38:
        scale = max(cw / fw, ch / fh)
        nw, nh = int(round(fw * scale)), int(round(fh * scale))
        rs = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x0, y0 = (nw - cw) // 2, (nh - ch) // 2
        return rs[y0 : y0 + ch, x0 : x0 + cw]

    bg_s = cv2.resize(bgr, (max(8, cw // 8), max(8, ch // 8)), interpolation=cv2.INTER_AREA)
    bg_s = cv2.GaussianBlur(bg_s, (15, 15), 0)
    bg = (cv2.resize(bg_s, (cw, ch), interpolation=cv2.INTER_LINEAR).astype(np.float32) * 0.42).astype(np.uint8)
    fscale = min((cw * 0.94) / fw, (ch * 0.86) / fh)
    nw, nh = int(round(fw * fscale)), int(round(fh * fscale))
    fg = cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)
    px, py = (cw - nw) // 2, (ch - nh) // 2
    bg[py : py + nh, px : px + nw] = fg
    cv2.rectangle(bg, (px - 2, py - 2), (px + nw + 1, py + nh + 1), (accent_rgb[2], accent_rgb[1], accent_rgb[0]), 2)
    return bg


def _kb_frame(base_np: np.ndarray, cw: int, ch: int, progress: float, z0: float, z1: float) -> np.ndarray:
    t = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, progress)))
    z = z0 + (z1 - z0) * t
    crop_w, crop_h = cw / z, ch / z
    x0 = (cw - crop_w) * 0.5
    y0 = (ch - crop_h) * 0.5
    src = np.float32([[x0, y0], [x0 + crop_w, y0], [x0, y0 + crop_h]])
    dst = np.float32([[0, 0], [cw, 0], [0, ch]])
    return cv2.warpAffine(base_np, cv2.getAffineTransform(src, dst), (cw, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _title_card_bgr(cw: int, ch: int, eyebrow: str, title: str, subtitle: str, theme: Dict) -> np.ndarray:
    im = make_vignette_bg(cw, ch, theme["bg_dark"], theme["bg_glow"])
    d = ImageDraw.Draw(im)
    m = int(min(cw, ch) * 0.04)
    d.rectangle([m, m, cw - m, ch - m], outline=theme["accent_dim"], width=2)
    d.rectangle([m + 10, m + 10, cw - m - 10, ch - m - 10], outline=theme["accent"], width=2)
    sc = min(cw, ch) / 1080.0
    draw_tracked_text(d, cw // 2, int(ch * 0.36), eyebrow.upper()[:36], load_font(SANS, max(15, int(25 * sc))), theme["accent_light"], tracking=max(2, int(7 * sc)))
    d.text((cw // 2, int(ch * 0.47)), title[:26], font=load_font(SERIF_BOLD, max(32, int(82 * sc))), fill=theme["text_primary"], anchor="mm")
    draw_ornament_line(d, cw // 2, int(ch * 0.56), int(170 * sc), theme["accent"])
    draw_tracked_text(d, cw // 2, int(ch * 0.63), subtitle.upper()[:46], load_font(SANS, max(13, int(20 * sc))), theme["text_muted"], tracking=max(2, int(4 * sc)))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def _lower_third(cw: int, ch: int, text: str, theme: Dict):
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    sc = min(cw, ch) / 1080.0
    f = load_font(SANS, max(15, int(22 * sc)))
    y = int(ch * 0.88)
    bw = int(len(text) * 18 * sc + 72 * sc)
    bh = int(48 * sc)
    x0, y0 = (cw - bw) // 2, y - bh // 2
    bg_a = theme["bg_dark"] + (200,)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=bh // 2, fill=bg_a, outline=theme["accent"] + (220,), width=2)
    draw_tracked_text(d, cw // 2, y, text.upper(), f, theme["accent_light"] + (255,), tracking=max(2, int(4 * sc)))
    arr = np.asarray(ov, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def _read_video_segment(path: str, duration_sec: float, fps: int, cw: int, ch: int, accent: Tuple[int, int, int]) -> List[np.ndarray]:
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        cap.release()
        return []
    total_sec = total / src_fps
    start_sec = max(0.0, total_sec * 0.35 - duration_sec * 0.5) if total_sec > duration_sec + 2 else 0.0
    start_f = int(start_sec * src_fps)
    n_out = int(min(duration_sec, total_sec) * fps)
    targets = [min(total - 1, start_f + int(round((i / fps) * src_fps))) for i in range(n_out)]

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_f)
    cur_f = start_f
    out = []
    for tgt in targets:
        while cur_f < tgt:
            if not cap.grab():
                break
            cur_f += 1
        ok, fr = cap.read()
        if not ok:
            break
        cur_f += 1
        out.append(_compose_bgr(fr, cw, ch, accent))
    cap.release()
    return out


def render_highlight_video(
    imgs: List[Image.Image],
    video_paths: List[str],
    meta: Dict,
    theme: Dict,
    out_path: str,
    cw: int,
    ch: int,
    fps: int = 30,
    on_progress: Optional[Callable[[str], None]] = None,
):
    fourcc = cv2.VideoWriter_fourcc(*"avc1")
    writer = cv2.VideoWriter(out_path, fourcc, fps, (cw, ch))
    if not writer.isOpened():
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(out_path, fourcc, fps, (cw, ch))

    trans = int(0.4 * fps)
    tail: List[np.ndarray] = []

    def emit(frames: List[np.ndarray], label: Optional[str] = None):
        nonlocal tail
        if not frames:
            return
        ov_bgr, ov_a = _lower_third(cw, ch, label, theme) if label else (None, None)
        n = len(frames)
        proc = []
        for idx, fr in enumerate(frames):
            if ov_bgr is not None:
                op = min(1.0, idx / (0.35 * fps), (n - 1 - idx) / (0.35 * fps))
                a = ov_a * max(0.0, op)
                fr = (fr.astype(np.float32) * (1.0 - a) + ov_bgr * a).astype(np.uint8)
            proc.append(fr)

        if tail and len(proc) >= trans:
            k = min(len(tail), trans)
            for i in range(k):
                a = (i + 1) / (k + 1)
                writer.write(cv2.addWeighted(tail[-k + i], 1.0 - a, proc[i], a, 0.0))
            for fr in proc[k:-trans]:
                writer.write(fr)
            tail = proc[-trans:]
        else:
            for fr in proc[:-trans]:
                writer.write(fr)
            tail = proc[-trans:]

    chapters = meta["chapters"]
    # Intro
    intro = _title_card_bgr(cw, ch, meta["organization"] or meta["eyebrow"], meta["title"], f"{meta['eyebrow']}  •  HIGHLIGHTS", theme)
    ni = int(2.2 * fps)
    emit([_kb_frame(intro, cw, ch, i / max(1, ni - 1), 1.0, 1.04) for i in range(ni)])

    # Interleave photos & real video clips
    vid_used = 0
    max_photos = min(8, max(4, len(imgs)))
    for i in range(max_photos):
        bgr = _compose_bgr(cv2.cvtColor(np.asarray(pick(imgs, i)), cv2.COLOR_RGB2BGR), cw, ch, theme["accent"])
        nf = int(2.1 * fps)
        z0, z1 = (1.0, 1.07) if i % 2 == 0 else (1.07, 1.0)
        lbl = chapters[i // 2] if i % 2 == 0 and (i // 2) < len(chapters) else None
        emit([_kb_frame(bgr, cw, ch, k / max(1, nf - 1), z0, z1) for k in range(nf)], label=lbl)

        if vid_used < len(video_paths) and i in (2, 5):
            if on_progress:
                on_progress(f"Weaving in video clip {vid_used + 1}...")
            vframes = _read_video_segment(video_paths[vid_used], 4.0, fps, cw, ch, theme["accent"])
            emit(vframes, label="LIVE MOMENT")
            vid_used += 1

    # Outro
    outro = _title_card_bgr(cw, ch, meta["eyebrow"], "Forever Grateful", meta["date_text"] or meta["organization"] or meta["subtitle"], theme)
    no = int(2.5 * fps)
    emit([_kb_frame(outro, cw, ch, i / max(1, no - 1), 1.04, 1.0) for i in range(no)])

    for fr in tail:
        writer.write(fr)
    writer.release()
