"""ISO/IEC 7810 ID-1 (CR80) physical size — standard plastic ID card.

Portrait orientation matches typical church Gate Pass IDs:
  53.98 mm wide × 85.60 mm high  (≈ 54 mm × 86 mm)
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Standard ID-1 / CR80 card (portrait)
CARD_WIDTH_MM = 53.98
CARD_HEIGHT_MM = 85.60
PRINT_DPI = 300

# 1 inch = 25.4 mm
CARD_WIDTH_PX = round(CARD_WIDTH_MM / 25.4 * PRINT_DPI)   # 638
CARD_HEIGHT_PX = round(CARD_HEIGHT_MM / 25.4 * PRINT_DPI)  # 1011


def mm(value: float) -> int:
    """Convert millimetres to pixels at print DPI."""
    return int(round(value / 25.4 * PRINT_DPI))


# Colors matching a professional church / security ID
NAVY = (27, 54, 93)
NAVY_DARK = (18, 38, 68)
GOLD = (196, 154, 70)
GOLD_LIGHT = (232, 205, 128)
CREAM = (255, 252, 246)
WHITE = (255, 255, 255)
TEXT = (28, 41, 58)
MUTED = (90, 98, 110)
PHOTO_BG = (226, 230, 236)


def load_font(size_px: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = (
        ["arialbd.ttf", "calibrib.ttf", "segoeuib.ttf", "timesbd.ttf"]
        if bold
        else ["arial.ttf", "calibri.ttf", "segoeui.ttf", "times.ttf"]
    )
    fonts_dir = Path(r"C:\Windows\Fonts")
    for name in names:
        path = fonts_dir / name
        if path.is_file():
            return ImageFont.truetype(str(path), size_px)
    return ImageFont.load_default()


def fit_image(path: str | Path, size: tuple[int, int]) -> Image.Image:
    img = Image.open(path).convert("RGB")
    from PIL import ImageOps

    return ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.2))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int, max_lines: int = 3) -> list[str]:
    words = (text or "").split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break
    if len(lines) < max_lines:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    if draw.textlength(lines[-1], font=font) > max_width:
        while lines[-1] and draw.textlength(lines[-1] + "…", font=font) > max_width:
            lines[-1] = lines[-1][:-1]
        if not lines[-1].endswith("…"):
            lines[-1] = lines[-1].rstrip() + "…"
    return lines


def centered_text(draw: ImageDraw.ImageDraw, text: str, y: int, font, fill, canvas_width: int) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text(((canvas_width - w) // 2, y), text, font=font, fill=fill)
