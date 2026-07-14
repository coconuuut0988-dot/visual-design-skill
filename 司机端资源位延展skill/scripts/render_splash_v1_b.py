from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = Path("/Users/coco/Desktop/DIDI资源位/outputs")
CANVAS_SIZE = (1080, 1920)
IMAGE_AREA_BOTTOM = 1660
TITLE = "滴滴出租车  夏日好服务"


def cover(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    scale = max(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (round(source.width * scale), round(source.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def main() -> None:
    canvas = Image.new("RGB", CANVAS_SIZE, "#FFFFFF")
    source = Image.open(ROOT / "02素材.png").convert("RGB")
    canvas.paste(cover(source, (CANVAS_SIZE[0], IMAGE_AREA_BOTTOM)), (0, 0))

    top_logo = Image.open(ROOT / "logos" / "矢量智能对象.png").convert("RGBA")
    top_logo = top_logo.resize(
        (round(top_logo.width * 70 / top_logo.height), 70),
        Image.Resampling.LANCZOS,
    )
    canvas.paste(top_logo, ((CANVAS_SIZE[0] - top_logo.width) // 2, 180), top_logo)

    font = ImageFont.truetype("/Users/coco/Desktop/DIDI资源位/fonts/HYQiHei-75W.otf", 90)
    draw = ImageDraw.Draw(canvas)
    bbox = draw.textbbox((0, 0), TITLE, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (CANVAS_SIZE[0] - text_width) // 2 - bbox[0]
    y = 320 + (205 - text_height) // 2 - bbox[1]
    draw.text((x, y), TITLE, font=font, fill="#000000")

    bottom_logo = Image.open(ROOT / "images" / "板式一 常规尺寸B -底部logo.jpg").convert("RGB")
    canvas.paste(bottom_logo, (0, IMAGE_AREA_BOTTOM))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUTPUT_DIR / "splash_v1_B_1080x1920.jpg"
    canvas.save(output, "JPEG", quality=84, optimize=True, progressive=True)
    print(output)


if __name__ == "__main__":
    main()
