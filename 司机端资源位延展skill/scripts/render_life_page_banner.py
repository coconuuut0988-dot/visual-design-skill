import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1065, 300
LEFT_X = 55
VISUAL_X = 640
VISUAL_W = 370
TITLE = "滴滴夏日好服务"
SUBTITLE = "百万红包感谢司机好服务"
CTA = "点击查看"
ORANGE = "#FF5A00"


def fit_text(draw: ImageDraw.ImageDraw, text: str, font_path: Path, target_size: int, max_width: int) -> ImageFont.FreeTypeFont:
    size = target_size
    while size >= 20:
        font = ImageFont.truetype(str(font_path), size)
        box = draw.textbbox((0, 0), text, font=font, anchor="lt")
        if box[2] - box[0] <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(str(font_path), size)


def rounded_rect_mask(size: tuple[int, int], radius: int) -> Image.Image:
    scale = 4
    mask = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0] * scale - 1, size[1] * scale - 1), radius=radius * scale, fill=255)
    return mask.resize(size, Image.Resampling.LANCZOS)


def make_background(source: Image.Image) -> Image.Image:
    sample = source.crop((0, 0, source.width // 2, source.height)).resize((1, 1), Image.Resampling.BOX)
    r, g, b, _ = sample.getpixel((0, 0))
    left = (255, 247, 236)
    mid = (255, max(232, g + 16), max(205, b + 8))
    right = (min(255, r + 16), min(242, g + 8), min(210, b + 4))

    bg = Image.new("RGB", (WIDTH, HEIGHT), left)
    px = bg.load()
    for x in range(WIDTH):
        t = x / (WIDTH - 1)
        if t < 0.62:
            u = t / 0.62
            c0, c1 = left, mid
        else:
            u = (t - 0.62) / 0.38
            c0, c1 = mid, right
        for y in range(HEIGHT):
            v = 0.92 + 0.08 * (y / (HEIGHT - 1))
            px[x, y] = tuple(round((c0[i] + (c1[i] - c0[i]) * u) * v + 255 * (1 - v)) for i in range(3))

    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((520, -120, 1160, 420), fill=(255, 175, 86, 56))
    glow = glow.filter(ImageFilter.GaussianBlur(42))
    return Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB")


def place_visual(canvas: Image.Image, source: Image.Image) -> None:
    if source.mode == "RGBA" and source.getchannel("A").getextrema()[0] < 255:
        max_w, max_h = 360, 285
        scale = min(max_w / source.width, max_h / source.height)
        visual = source.resize(
            (round(source.width * scale), round(source.height * scale)),
            Image.Resampling.LANCZOS,
        )
        x = VISUAL_X + (VISUAL_W - visual.width) // 2
        y = (HEIGHT - visual.height) // 2
        canvas.paste(visual, (x, y), visual)
        return

    if source.height > source.width * 1.25:
        target_ratio = VISUAL_W / HEIGHT
        crop_h = round(source.width / target_ratio)
        crop_h = min(crop_h, source.height)
        crop_y = round(source.height * 0.34)
        crop_y = max(0, min(crop_y, source.height - crop_h))
        crop = source.crop((0, crop_y, source.width, crop_y + crop_h))
        visual = crop.resize((VISUAL_W, HEIGHT), Image.Resampling.LANCZOS)
        canvas.paste(visual.convert("RGB"), (VISUAL_X, 0))
        return

    target_ratio = VISUAL_W / HEIGHT
    source_ratio = source.width / source.height
    if source_ratio < target_ratio:
        crop_h = round(source.width / target_ratio)
        crop_y = round((source.height - crop_h) * 0.58)
        crop = source.crop((0, crop_y, source.width, crop_y + crop_h))
    else:
        crop_w = round(source.height * target_ratio)
        crop_x = round((source.width - crop_w) * 0.52)
        crop = source.crop((crop_x, 0, crop_x + crop_w, source.height))
    visual = crop.resize((VISUAL_W, HEIGHT), Image.Resampling.LANCZOS)
    canvas.paste(visual.convert("RGB"), (VISUAL_X, 0))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="03.png")
    parser.add_argument("--title", default=TITLE)
    parser.add_argument("--subtitle", default=SUBTITLE)
    parser.add_argument("--cta", default=CTA)
    parser.add_argument("--output", default=str(ROOT / "outputs" / "driver_life_banner_1065x300_summer_service_v01.jpg"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_path = Path(args.source)
    if not source_path.is_absolute():
        source_path = ROOT / source_path
    source = Image.open(source_path).convert("RGBA")

    canvas = make_background(source)
    place_visual(canvas, source)
    draw = ImageDraw.Draw(canvas)

    title_font = fit_text(draw, args.title, ROOT / "fonts" / "HYQiHei-70S.otf", 67, 530)
    subtitle_font = fit_text(draw, args.subtitle, ROOT / "fonts" / "HYQiHei-50S.otf", 36, 530)
    cta_font = fit_text(draw, args.cta, ROOT / "fonts" / "HYQiHei-55S.otf", 28, 120)

    title_y = 47
    draw.text((LEFT_X, title_y), args.title, font=title_font, fill="#242424", anchor="lt")
    title_box = draw.textbbox((LEFT_X, title_y), args.title, font=title_font, anchor="lt")
    subtitle_y = title_box[3] + 22
    draw.text((LEFT_X, subtitle_y), args.subtitle, font=subtitle_font, fill="#5F4632", anchor="lt")

    button_w, button_h = 180, 55
    button_y = 210
    draw.rounded_rectangle((LEFT_X, button_y, LEFT_X + button_w, button_y + button_h), radius=28, fill=ORANGE)
    cta_box = draw.textbbox((0, 0), args.cta, font=cta_font, anchor="lt")
    cta_x = LEFT_X + (button_w - (cta_box[2] - cta_box[0])) // 2
    cta_y = button_y + (button_h - (cta_box[3] - cta_box[1])) // 2 - cta_box[1] - 1
    draw.text((cta_x, cta_y), args.cta, font=cta_font, fill="#FFFFFF", anchor="lt")

    mask = rounded_rect_mask((WIDTH, HEIGHT), 20)
    rounded = Image.new("RGB", (WIDTH, HEIGHT), "#FFFFFF")
    rounded.paste(canvas, (0, 0), mask)

    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / "outputs" / output
    output.parent.mkdir(parents=True, exist_ok=True)
    rounded.save(output, "JPEG", quality=90, optimize=True, progressive=True)
    print(output)


if __name__ == "__main__":
    main()
