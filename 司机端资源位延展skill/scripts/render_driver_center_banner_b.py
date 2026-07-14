from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "B素材.png"
OUTPUT = Path("/Users/coco/Desktop/DIDI资源位/outputs/banner_司机中心_750x230_滴滴出租车夏日好服务_B素材.jpg")
FONT_DIR = Path("/Users/coco/Desktop/DIDI资源位/fonts")

WIDTH, HEIGHT = 750, 230
TITLE = "滴滴出租车夏日好服务"
SUBTITLE = "滴滴百万红包 感谢司机好服务"


def round_visual(source: Image.Image) -> tuple[Image.Image, Image.Image]:
    crop = source.crop((360, 560, 1048, 1248)).resize((180, 180), Image.Resampling.LANCZOS)
    supersample = 4
    mask_large = Image.new("L", (180 * supersample, 180 * supersample), 0)
    ImageDraw.Draw(mask_large).ellipse((0, 0, 180 * supersample - 1, 180 * supersample - 1), fill=255)
    return crop, mask_large.resize((180, 180), Image.Resampling.LANCZOS)


def main() -> None:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    visual, mask = round_visual(Image.open(SOURCE).convert("RGB"))
    canvas.paste(visual, (520, 25), mask)

    title_font = ImageFont.truetype(FONT_DIR / "HYQiHei-70S.otf", 36)
    subtitle_font = ImageFont.truetype(FONT_DIR / "HYQiHei-50S.otf", 27)
    draw.text((35, 80), TITLE, font=title_font, fill="#000000", anchor="lt")
    title_box = draw.textbbox((35, 80), TITLE, font=title_font, anchor="lt")
    draw.text((35, title_box[3] + 9), SUBTITLE, font=subtitle_font, fill="#737373", anchor="lt")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUTPUT, "JPEG", quality=92, optimize=True, progressive=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()
