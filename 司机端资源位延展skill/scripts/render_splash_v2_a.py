import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CANVAS_SIZE = (640, 960)
IMAGE_AREA_HEIGHT = 780
BOTTOM_LOGO_Y = 780
TITLE_LINES = ("滴滴出租车", "夏日好服务")
TITLE_GROUP_ROTATION_DEGREES = 5
TITLE_OBLIQUE_SHEAR = 0.14


def draw_rotated_title(lines: tuple[str, str], font_path: Path) -> Image.Image:
    font = ImageFont.truetype(str(font_path), 60)
    line_gap = 4
    metrics = [font.getbbox(line) for line in lines]
    width = max(box[2] - box[0] for box in metrics)
    line_height = max(box[3] - box[1] for box in metrics)
    layer = Image.new("RGBA", (width + 24, line_height * len(lines) + line_gap + 24))
    draw = ImageDraw.Draw(layer)

    y = 12
    for line, box in zip(lines, metrics):
        line_width = box[2] - box[0]
        draw.text(((layer.width - line_width) // 2 - box[0], y - box[1]), line, font=font, fill="#333333")
        y += line_height + line_gap

    alpha = layer.getchannel("A")
    bbox = alpha.getbbox()
    cropped = layer.crop(bbox)

    shear = TITLE_OBLIQUE_SHEAR
    max_shift = round(shear * cropped.height)
    title_italic = Image.new("RGBA", (cropped.width + max_shift, cropped.height), (0, 0, 0, 0))
    for y in range(cropped.height):
        shift = round(shear * (cropped.height - y))
        row = cropped.crop((0, y, cropped.width, y + 1))
        title_italic.paste(row, (shift, y), row)

    return title_italic.rotate(
        TITLE_GROUP_ROTATION_DEGREES,
        resample=Image.Resampling.BICUBIC,
        expand=True,
    )


def cover_resize(source: Image.Image, size: tuple[int, int], center_y: float = 0.55) -> Image.Image:
    scale = max(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (round(source.width * scale), round(source.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = max(0, (resized.width - size[0]) // 2)
    top = round((resized.height - size[1]) * center_y)
    top = max(0, min(top, resized.height - size[1]))
    return resized.crop((left, top, left + size[0], top + size[1]))


def add_readability_lift(canvas: Image.Image) -> Image.Image:
    sample = canvas.crop((40, 40, 600, 400)).resize((1, 1), Image.Resampling.BOX)
    r, g, b = sample.getpixel((0, 0))
    overlay_color = (
        round(r + (255 - r) * 0.40),
        round(g + (255 - g) * 0.40),
        round(b + (255 - b) * 0.40),
    )

    overlay = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    center_x, center_y = 320, 255
    radius_x, radius_y = 320, 155
    for y in range(130, 385):
        for x in range(0, CANVAS_SIZE[0]):
            dx = (x - center_x) / radius_x
            dy = (y - center_y) / radius_y
            distance = dx * dx + dy * dy
            if distance < 1:
                alpha = round(130 * (1 - distance) ** 1.8)
                overlay.putpixel((x, y), (*overlay_color, alpha))
    return Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")


def parse_title(value: str) -> tuple[str, str]:
    lines = tuple(part.strip() for part in value.replace("\\n", "\n").splitlines() if part.strip())
    if len(lines) == 1 and " " in lines[0]:
        lines = tuple(part.strip() for part in lines[0].split(" ") if part.strip())
    if len(lines) != 2:
        raise ValueError("main title must be exactly two lines for this layout")
    if any(len(line) > 6 for line in lines):
        raise ValueError("each title line must be 6 Chinese characters or fewer")
    return lines  # type: ignore[return-value]


def resolve_source(source: str) -> Path:
    source_path = Path(source)
    if source_path.is_absolute():
        return source_path
    return ROOT / source_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="02.png")
    parser.add_argument("--title", default="\n".join(TITLE_LINES))
    parser.add_argument("--crop-anchor", type=float, default=0.55)
    parser.add_argument("--output", default=str(ROOT / "outputs" / "driver_splash_layout2_A_summer_service_zh_v01.jpg"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    title_lines = parse_title(args.title)
    source = Image.open(resolve_source(args.source)).convert("RGB")
    canvas = Image.new("RGB", CANVAS_SIZE, "#FFFFFF")
    canvas.paste(
        cover_resize(source, (CANVAS_SIZE[0], IMAGE_AREA_HEIGHT), center_y=args.crop_anchor),
        (0, 0),
    )
    canvas = add_readability_lift(canvas)

    top_logo = Image.open(ROOT / "logos" / "矢量智能对象.png").convert("RGBA")
    top_logo = top_logo.resize((round(top_logo.width * 40 / top_logo.height), 40), Image.Resampling.LANCZOS)
    canvas.paste(top_logo, ((CANVAS_SIZE[0] - top_logo.width) // 2, 80), top_logo)

    title = draw_rotated_title(title_lines, ROOT / "fonts" / "滴滴活力黑-斜体.otf")
    title_x = (CANVAS_SIZE[0] - title.width) // 2
    title_y = 178
    canvas.paste(title, (title_x, title_y), title)

    bottom_logo = Image.open(ROOT / "images" / "开屏" / "板式二 常规尺寸A -底部logo.jpg").convert("RGB")
    canvas.paste(bottom_logo, (0, BOTTOM_LOGO_Y))

    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / "outputs" / output
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, "JPEG", quality=86, optimize=True, progressive=True)
    print(output)


if __name__ == "__main__":
    main()
