import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
TITLE = "滴滴夏日好服务"
SUBTITLE = "百万红包感谢司机好服务"
CTA = "点击查看"
ORANGE = "#FF6400"


def fit_text(draw: ImageDraw.ImageDraw, text: str, font_path: Path, target_size: int, max_width: int) -> ImageFont.FreeTypeFont:
    size = target_size
    while size >= 18:
        font = ImageFont.truetype(str(font_path), size)
        box = draw.textbbox((0, 0), text, font=font, anchor="lt")
        if box[2] - box[0] <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(str(font_path), size)


def circular_art(source: Image.Image, diameter: int, crop_y_ratio: float = 0.40) -> tuple[Image.Image, Image.Image]:
    img = source.convert("RGB")
    side = round(min(img.width, img.height) * 0.58)
    left = (img.width - side) // 2
    top = round((img.height - side) * crop_y_ratio)
    top = max(0, min(top, img.height - side))
    square = img.crop((left, top, left + side, top + side))
    art = square.resize((diameter, diameter), Image.Resampling.LANCZOS)

    scale = 4
    mask = Image.new("L", (diameter * scale, diameter * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, diameter * scale - 1, diameter * scale - 1), fill=255)
    return art, mask.resize((diameter, diameter), Image.Resampling.LANCZOS)


def draw_life_banner(source: Image.Image, output: Path, title: str, subtitle: str, cta: str) -> None:
    width, height = 1065, 300
    pad_left = 55
    canvas = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)

    art, mask = circular_art(source, 230, 0.42)
    canvas.paste(art, (825 - 115, 150 - 115), mask)

    title_font = fit_text(draw, title, ROOT / "fonts" / "HYQiHei-70S.otf", 67, 530)
    subtitle_font = fit_text(draw, subtitle, ROOT / "fonts" / "HYQiHei-50S.otf", 36, 530)
    cta_font = fit_text(draw, cta, ROOT / "fonts" / "HYQiHei-55S.otf", 27, 132)

    draw.text((pad_left, 55), title, font=title_font, fill="#000000", anchor="lt")
    title_box = draw.textbbox((pad_left, 55), title, font=title_font, anchor="lt")
    subtitle_y = title_box[3] + 25
    draw.text((pad_left, subtitle_y), subtitle, font=subtitle_font, fill="#737373", anchor="lt")
    subtitle_box = draw.textbbox((pad_left, subtitle_y), subtitle, font=subtitle_font, anchor="lt")

    button_h = 55
    button_y = subtitle_box[3] + 31
    cta_box = draw.textbbox((0, 0), cta, font=cta_font, anchor="lt")
    cta_w = cta_box[2] - cta_box[0]
    cta_h = cta_box[3] - cta_box[1]
    button_w = cta_w + 48
    draw.rounded_rectangle(
        (pad_left, button_y, pad_left + button_w, button_y + button_h),
        radius=button_h // 2,
        fill=ORANGE,
    )
    draw.text(
        (pad_left + (button_w - cta_w) // 2 - cta_box[0], button_y + (button_h - cta_h) // 2 - cta_box[1]),
        cta,
        font=cta_font,
        fill="#FFFFFF",
        anchor="lt",
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, "JPEG", quality=92, optimize=True, progressive=True)


def draw_personal_banner(source: Image.Image, output: Path, title: str, subtitle: str) -> None:
    width, height = 750, 230
    pad_left = 35
    canvas = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)

    art, mask = circular_art(source, 180, 0.42)
    canvas.paste(art, (610 - 90, 115 - 90), mask)

    title_font = fit_text(draw, title, ROOT / "fonts" / "HYQiHei-70S.otf", 36, 485)
    subtitle_font = fit_text(draw, subtitle, ROOT / "fonts" / "HYQiHei-50S.otf", 27, 485)

    draw.text((pad_left, 80), title, font=title_font, fill="#000000", anchor="lt")
    title_box = draw.textbbox((pad_left, 80), title, font=title_font, anchor="lt")
    draw.text((pad_left, title_box[3] + 9), subtitle, font=subtitle_font, fill="#737373", anchor="lt")

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, "JPEG", quality=92, optimize=True, progressive=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--title", default=TITLE)
    parser.add_argument("--subtitle", default=SUBTITLE)
    parser.add_argument("--cta", default=CTA)
    parser.add_argument("--life-output", default=str(ROOT / "outputs" / "driver_life_banner_1065x300_summer_service_08_v01.jpg"))
    parser.add_argument("--personal-output", default=str(ROOT / "outputs" / "driver_personal_banner_750x230_summer_service_08_v01.jpg"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source = Image.open(args.source).convert("RGBA")
    life_output = Path(args.life_output)
    personal_output = Path(args.personal_output)
    if not life_output.is_absolute():
        life_output = ROOT / "outputs" / life_output
    if not personal_output.is_absolute():
        personal_output = ROOT / "outputs" / personal_output

    draw_life_banner(source, life_output, args.title, args.subtitle, args.cta)
    draw_personal_banner(source, personal_output, args.title, args.subtitle)
    print(life_output)
    print(personal_output)


if __name__ == "__main__":
    main()
