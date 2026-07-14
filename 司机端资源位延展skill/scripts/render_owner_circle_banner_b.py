from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "B素材.png"
OUTPUT = Path("/Users/coco/Desktop/DIDI资源位/outputs/banner_车主圈_形式一_1065x300_滴滴夏日好服务.jpg")
FONT_DIR = Path("/Users/coco/Desktop/DIDI资源位/fonts")

TITLE = "滴滴夏日好服务"
SUBTITLE = "百万红包感谢好服务"


def make_circle(source: Image.Image) -> tuple[Image.Image, Image.Image]:
    diameter = 230
    crop = source.crop((360, 540, 1048, 1228)).resize((diameter, diameter), Image.Resampling.LANCZOS)
    supersample = 8
    mask_large = Image.new("L", (diameter * supersample, diameter * supersample), 0)
    ImageDraw.Draw(mask_large).ellipse(
        (0, 0, diameter * supersample - 1, diameter * supersample - 1), fill=255
    )
    return crop, mask_large.resize((diameter, diameter), Image.Resampling.LANCZOS)


def main() -> None:
    canvas = Image.new("RGB", (1065, 300), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    visual, mask = make_circle(Image.open(SOURCE).convert("RGB"))
    canvas.paste(visual, (765, 35), mask)

    title_font = ImageFont.truetype(FONT_DIR / "HYQiHei-70S.otf", 67)
    subtitle_font = ImageFont.truetype(FONT_DIR / "HYQiHei-50S.otf", 35)
    draw.text((55, 82), TITLE, font=title_font, fill="#000000", anchor="lt")
    title_box = draw.textbbox((55, 82), TITLE, font=title_font, anchor="lt")
    draw.text((55, title_box[3] + 30), SUBTITLE, font=subtitle_font, fill="#737373", anchor="lt")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUTPUT, "JPEG", quality=92, optimize=True, progressive=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()
