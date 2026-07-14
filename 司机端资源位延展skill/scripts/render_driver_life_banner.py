import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


W, H = 1065, 300
PAD_L = 55
TITLE_TOP = 55
GAP_TS = 25
GAP_SB = 31
BTN_H = 55

CIRCLE_DIAM = 230
CIRCLE_CX = 825
CIRCLE_CY = 150

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path("/Users/coco/Desktop/DIDI资源位/fonts")
OUT_DIR = Path("/Users/coco/Desktop/DIDI资源位/outputs")


def text_width(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font, anchor="lt")
    return bb[2] - bb[0]


def fit_font(path, size, text, max_width, draw):
    font = ImageFont.truetype(str(path), size)
    while text_width(draw, text, font) > max_width and size > 1:
        size -= 1
        font = ImageFont.truetype(str(path), size)
    return font, size


def crop_square(img, y_ratio=0.5):
    side = min(img.width, img.height)
    left = (img.width - side) // 2
    if img.height > img.width:
        top = round((img.height - side) * y_ratio)
    else:
        top = (img.height - side) // 2
    top = max(0, min(top, img.height - side))
    return img.crop((left, top, left + side, top + side))


def paste_circle(canvas, art, y_ratio):
    art_sq = crop_square(art, y_ratio).resize((CIRCLE_DIAM, CIRCLE_DIAM), Image.LANCZOS)

    scale = 4
    mask_hi = Image.new("L", (CIRCLE_DIAM * scale, CIRCLE_DIAM * scale), 0)
    ImageDraw.Draw(mask_hi).ellipse(
        (0, 0, CIRCLE_DIAM * scale - 1, CIRCLE_DIAM * scale - 1),
        fill=255,
    )
    mask = mask_hi.resize((CIRCLE_DIAM, CIRCLE_DIAM), Image.LANCZOS)

    x = CIRCLE_CX - CIRCLE_DIAM // 2
    y = CIRCLE_CY - CIRCLE_DIAM // 2
    canvas.paste(art_sq, (x, y), mask)


def draw_button(draw, font, top, button):
    bb = draw.textbbox((0, 0), button, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    btn_w = tw + 48
    draw.rounded_rectangle(
        [PAD_L, top, PAD_L + btn_w, top + BTN_H],
        radius=BTN_H // 2,
        fill="#FF6400",
    )
    tx = PAD_L + (btn_w - tw) // 2 - bb[0]
    ty = top + (BTN_H - th) // 2 - bb[1]
    draw.text((tx, ty), button, font=font, fill="#FFFFFF")


def save_under_limit(img, path, limit_kb=300):
    path.parent.mkdir(parents=True, exist_ok=True)
    for quality in range(92, 59, -3):
        img.save(path, "JPEG", quality=quality, optimize=True, progressive=True)
        if path.stat().st_size <= limit_kb * 1024:
            return quality
    return quality


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", default="滴滴夏日好服务")
    parser.add_argument("--subtitle", default="百万红包感谢司机好服务")
    parser.add_argument("--button", default="点击查看")
    parser.add_argument("--art", default=str(ROOT / "03.png"))
    parser.add_argument(
        "--output",
        default=str(OUT_DIR / "driver_life_banner_1065x300_summer-service.jpg"),
    )
    parser.add_argument(
        "--crop-y-ratio",
        type=float,
        default=0.62,
        help="Vertical crop position for portrait source images, 0=top, 1=bottom.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    title = args.title
    subtitle = args.subtitle
    button = args.button
    out_path = Path(args.output)

    if len(title) > 8:
        raise ValueError("主标题超过 8 字符")
    if len(subtitle) > 12:
        raise ValueError("副标题超过 12 字符")
    if len(button) != 4:
        raise ValueError("生活页 Hero 按钮应为固定 4 字符")

    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    art = Image.open(args.art).convert("RGB")
    paste_circle(canvas, art, args.crop_y_ratio)

    draw = ImageDraw.Draw(canvas)
    font_title_path = FONT_DIR / "HYQiHei-70S.otf"
    font_sub_path = FONT_DIR / "HYQiHei-50S.otf"
    font_btn_path = FONT_DIR / "HYQiHei-55S.otf"

    font_t, title_size = fit_font(font_title_path, 67, title, 530, draw)
    font_s, sub_size = fit_font(font_sub_path, 36, subtitle, 530, draw)
    font_b = ImageFont.truetype(str(font_btn_path), 27)

    draw.text((PAD_L, TITLE_TOP), title, font=font_t, fill="#000000", anchor="lt")
    tb = draw.textbbox((PAD_L, TITLE_TOP), title, font=font_t, anchor="lt")

    sub_y = tb[3] + GAP_TS
    draw.text((PAD_L, sub_y), subtitle, font=font_s, fill="#737373", anchor="lt")
    sb = draw.textbbox((PAD_L, sub_y), subtitle, font=font_s, anchor="lt")

    btn_y = sb[3] + GAP_SB
    draw_button(draw, font_b, btn_y, button)

    quality = save_under_limit(canvas, out_path)
    print(f"saved={out_path}")
    print(f"size={canvas.size[0]}x{canvas.size[1]}")
    print(f"bytes={out_path.stat().st_size}")
    print(f"quality={quality}")
    print(f"title_font_size={title_size}")
    print(f"subtitle_font_size={sub_size}")
    print(f"title_bbox={tb}")
    print(f"subtitle_bbox={sb}")
    print(f"button_top={btn_y}")


if __name__ == "__main__":
    main()
