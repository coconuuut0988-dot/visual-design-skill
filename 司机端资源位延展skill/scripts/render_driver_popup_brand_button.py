import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


W, H = 534, 712
SAFE_X = 8
IMAGE_W, IMAGE_H = 518, 435
IMAGE_Y = 8
CARD_H = 676
RADIUS = 0

TITLE = "百万红包感谢司机好服务"
BUTTON = "点击查看"

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "fonts"
LOGO_PATH = ROOT / "logos" / "弹窗底部logo.png"
OUT_DIR = Path("/Users/coco/Desktop/DIDI资源位/outputs")


def cover_crop(img, target_w, target_h, y_ratio=0.27):
    src_ratio = img.width / img.height
    target_ratio = target_w / target_h
    if src_ratio > target_ratio:
        crop_h = img.height
        crop_w = round(crop_h * target_ratio)
        left = (img.width - crop_w) // 2
        top = 0
    else:
        crop_w = img.width
        crop_h = round(crop_w / target_ratio)
        left = 0
        top = round((img.height - crop_h) * y_ratio)
    top = max(0, min(top, img.height - crop_h))
    left = max(0, min(left, img.width - crop_w))
    return img.crop((left, top, left + crop_w, top + crop_h)).resize(
        (target_w, target_h), Image.LANCZOS
    )


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    if radius <= 0:
        draw.rectangle((0, 0, size[0] - 1, size[1] - 1), fill=255)
    else:
        draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def text_size(draw, text, font):
    bb = draw.textbbox((0, 0), text, font=font)
    return bb[2] - bb[0], bb[3] - bb[1], bb


def fit_font(path, size, text, max_width, draw):
    font = ImageFont.truetype(str(path), size)
    while text_size(draw, text, font)[0] > max_width and size > 1:
        size -= 1
        font = ImageFont.truetype(str(path), size)
    return font, size


def paste_scaled_logo(canvas, logo_path):
    logo = Image.open(logo_path).convert("RGBA")
    target_w = 120
    target_h = round(logo.height * target_w / logo.width)
    logo = logo.resize((target_w, target_h), Image.LANCZOS)
    x = (W - target_w) // 2
    y = 637
    canvas.alpha_composite(logo, (x, y))


def save_under_limit(img, path, limit_kb=300):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True)
    if path.stat().st_size <= limit_kb * 1024:
        return "PNG"

    jpg_path = path.with_suffix(".jpg")
    rgb = Image.new("RGB", img.size, "#FFFFFF")
    rgb.paste(img.convert("RGB"), mask=img.getchannel("A"))
    for quality in range(92, 59, -3):
        rgb.save(jpg_path, "JPEG", quality=quality, optimize=True, progressive=True)
        if jpg_path.stat().st_size <= limit_kb * 1024:
            path.unlink(missing_ok=True)
            return "JPG"
    path.unlink(missing_ok=True)
    return "JPG"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", default=TITLE)
    parser.add_argument("--button", default=BUTTON)
    parser.add_argument("--art", required=True)
    parser.add_argument(
        "--output",
        default=str(OUT_DIR / "driver_popup_brand_button_reward_534x712_v01.png"),
    )
    parser.add_argument("--crop-y-ratio", type=float, default=0.27)
    return parser.parse_args()


def main():
    args = parse_args()
    if len(args.title) > 12:
        raise ValueError("主标题超过 12 字符")
    if len(args.button) > 5:
        raise ValueError("按钮文案超过 5 字符")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    card = Image.new("RGBA", (W, CARD_H), "#FFFFFF")

    art = Image.open(args.art).convert("RGB")
    image_area = cover_crop(art, IMAGE_W, IMAGE_H, args.crop_y_ratio).convert("RGBA")
    card.alpha_composite(image_area, (SAFE_X, IMAGE_Y))

    draw = ImageDraw.Draw(card)
    title_font_path = FONT_DIR / "HYQiHei-70S.otf"
    btn_font_path = FONT_DIR / "HYQiHei-55S.otf"
    title_font, title_size = fit_font(title_font_path, 40, args.title, 486, draw)
    btn_font = ImageFont.truetype(str(btn_font_path), 27)

    tw, th, tbb = text_size(draw, args.title, title_font)
    title_x = (W - tw) // 2 - tbb[0]
    title_y = 477 - tbb[1]
    draw.text((title_x, title_y), args.title, font=title_font, fill="#222222")

    btn_w, btn_h = 218, 54
    btn_x = (W - btn_w) // 2
    btn_y = 548
    draw.rounded_rectangle(
        (btn_x, btn_y, btn_x + btn_w, btn_y + btn_h),
        radius=btn_h // 2,
        fill="#FFFFFF",
        outline="#FF6400",
        width=2,
    )
    bw, bh, bbb = text_size(draw, args.button, btn_font)
    draw.text(
        (btn_x + (btn_w - bw) // 2 - bbb[0], btn_y + (btn_h - bh) // 2 - bbb[1]),
        args.button,
        font=btn_font,
        fill="#FF6400",
    )

    divider_y = 626
    draw.line((SAFE_X, divider_y, W - SAFE_X, divider_y), fill="#EBEBEB", width=1)
    paste_scaled_logo(card, LOGO_PATH)

    card_mask = rounded_mask((W, CARD_H), RADIUS)
    card.putalpha(card_mask)
    canvas.alpha_composite(card, (0, 0))

    close_draw = ImageDraw.Draw(canvas)
    cx, cy = W // 2, 696
    close_draw.line((cx - 8, cy - 8, cx + 8, cy + 8), fill="#B8B8B8", width=3)
    close_draw.line((cx + 8, cy - 8, cx - 8, cy + 8), fill="#B8B8B8", width=3)

    output = Path(args.output)
    fmt = save_under_limit(canvas, output)
    final_path = output if fmt == "PNG" else output.with_suffix(".jpg")
    print(f"saved={final_path}")
    print(f"format={fmt}")
    print(f"size={W}x{H}")
    print(f"bytes={final_path.stat().st_size}")
    print(f"title_font_size={title_size}")
    print("image_area=518x435")
    print("image_margin=8px")
    print("card_radius=0")
    print("divider=#EBEBEB")
    print("close_button=centered_below_card")


if __name__ == "__main__":
    main()
