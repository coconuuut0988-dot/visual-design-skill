from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "B素材.png"
OUTPUT = Path("/Users/coco/Desktop/DIDI资源位/outputs/banner_部落_702x240_出租车夏日好服务.jpg")
FONT_DIR = Path("/Users/coco/Desktop/DIDI资源位/fonts")

WIDTH, HEIGHT = 702, 240
VISUAL_X = 502
TITLE = "出租车夏日好服务"
SUBTITLE = "百万红包感谢司机"


def crop_visual(source: Image.Image) -> Image.Image:
    # Keep the passenger's face, phone, and taxi as the right-side focal point.
    crop = source.crop((480, 600, 1018, 1246))
    return crop.resize((WIDTH - VISUAL_X, HEIGHT), Image.Resampling.LANCZOS)


def main() -> None:
    source = Image.open(SOURCE).convert("RGB")
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#EEF8FC")
    canvas.paste(crop_visual(source), (VISUAL_X, 0))
    draw = ImageDraw.Draw(canvas)

    title_font = ImageFont.truetype(FONT_DIR / "HYQiHei-70S.otf", 46)
    subtitle_font = ImageFont.truetype(FONT_DIR / "HYQiHei-50S.otf", 24)
    title_box = draw.textbbox((0, 0), TITLE, font=title_font)
    subtitle_box = draw.textbbox((0, 0), SUBTITLE, font=subtitle_font)
    group_height = (title_box[3] - title_box[1]) + 8 + (subtitle_box[3] - subtitle_box[1])
    title_y = (HEIGHT - group_height) // 2 - title_box[1]
    subtitle_y = title_y + (title_box[3] - title_box[1]) + 8 - subtitle_box[1]

    draw.text((40, title_y), TITLE, font=title_font, fill="#000000")
    draw.text((40, subtitle_y), SUBTITLE, font=subtitle_font, fill="#4D4D4D")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUTPUT, "JPEG", quality=92, optimize=True, progressive=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()
