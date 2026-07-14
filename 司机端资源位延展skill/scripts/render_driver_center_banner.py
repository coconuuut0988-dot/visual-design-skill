from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "01素材.png"
OUT_DIR = Path("/Users/coco/Desktop/DIDI资源位/outputs")
OUT = OUT_DIR / "banner_司机中心_750x230_滴滴出租车夏日好服务.jpg"
FONT_DIR = Path("/Users/coco/Desktop/DIDI资源位/fonts")

TITLE = "滴滴出租车夏日好服务"
SUBTITLE = "滴滴百万红包 感谢司机好服务"

W, H = 750, 230
PAD_L = 35
CIRCLE_DIAM = 180
CIRCLE_CX, CIRCLE_CY = 610, 115
TITLE_TOP = 80
GAP_TS = 9


def fit_text(draw, text, font_path, target_size, max_width):
    size = target_size
    while size >= 18:
        font = ImageFont.truetype(str(font_path), size)
        bbox = draw.textbbox((0, 0), text, font=font, anchor="lt")
        if bbox[2] - bbox[0] <= max_width:
            return font
        size -= 1
    return ImageFont.truetype(str(font_path), size)


def circular_crop(src):
    img = Image.open(src).convert("RGB")

    # Crop around the person, red packet, and taxi so the 180px circle keeps the
    # campaign subject visible after downscaling.
    crop = img.crop((420, 720, 1868, 2048))
    side = min(crop.size)
    left = (crop.width - side) // 2
    top = max(0, crop.height - side)
    square = crop.crop((left, top, left + side, top + side))
    art = square.resize((CIRCLE_DIAM, CIRCLE_DIAM), Image.Resampling.LANCZOS)

    sup = 4
    mask_large = Image.new("L", (CIRCLE_DIAM * sup, CIRCLE_DIAM * sup), 0)
    ImageDraw.Draw(mask_large).ellipse(
        (0, 0, CIRCLE_DIAM * sup - 1, CIRCLE_DIAM * sup - 1), fill=255
    )
    mask = mask_large.resize((CIRCLE_DIAM, CIRCLE_DIAM), Image.Resampling.LANCZOS)
    return art, mask


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)

    art, mask = circular_crop(ASSET)
    canvas.paste(
        art,
        (CIRCLE_CX - CIRCLE_DIAM // 2, CIRCLE_CY - CIRCLE_DIAM // 2),
        mask,
    )

    max_text_width = 520 - PAD_L
    title_font = fit_text(
        draw, TITLE, FONT_DIR / "HYQiHei-70S.otf", 36, max_text_width
    )
    subtitle_font = fit_text(
        draw, SUBTITLE, FONT_DIR / "HYQiHei-50S.otf", 27, max_text_width
    )

    draw.text((PAD_L, TITLE_TOP), TITLE, font=title_font, fill="#000000", anchor="lt")
    title_bbox = draw.textbbox((PAD_L, TITLE_TOP), TITLE, font=title_font, anchor="lt")
    subtitle_y = title_bbox[3] + GAP_TS
    draw.text(
        (PAD_L, subtitle_y),
        SUBTITLE,
        font=subtitle_font,
        fill="#737373",
        anchor="lt",
    )

    canvas.save(OUT, "JPEG", quality=92, optimize=True, progressive=True)
    print(OUT)


if __name__ == "__main__":
    main()
