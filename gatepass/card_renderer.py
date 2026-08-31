"""Print-ready Gate Pass ID renderer at exact CR80 size (300 DPI)."""

from pathlib import Path

from PIL import Image, ImageDraw

import config
from gatepass.card_spec import (
    CARD_HEIGHT_PX,
    CARD_WIDTH_PX,
    CREAM,
    GOLD,
    GOLD_LIGHT,
    MUTED,
    NAVY,
    NAVY_DARK,
    PHOTO_BG,
    TEXT,
    WHITE,
    centered_text,
    fit_image,
    load_font,
    mm,
    wrap_text,
)

GATE_PASS_RULES = [
    "This Gate Pass is non-transferable and must be presented upon entry.",
    "The pass holder must comply with all church policies and guidelines.",
    "Lost or damaged passes must be reported immediately to the church office.",
    "Misuse of this pass may result in suspension or revocation.",
    "Security may deny entry if this pass is invalid, expired, or suspended.",
    "This pass remains the property of Tarlac First Baptist Church.",
    "Present this pass with a valid government ID when requested.",
]


def _ensure_logo() -> Path:
    logo_path = config.ASSETS_DIR / "logo.png"
    if logo_path.is_file():
        return logo_path
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    size = mm(24)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((1, 1, size - 2, size - 2), fill=NAVY, outline=GOLD, width=max(2, mm(0.8)))
    inset = mm(2.6)
    draw.ellipse((inset, inset, size - inset, size - inset), outline=GOLD_LIGHT, width=max(1, mm(0.28)))
    cx = size // 2
    bar = max(3, mm(1.55))
    draw.rectangle((cx - bar // 2, mm(5.2), cx + bar // 2, size - mm(7.4)), fill=GOLD)
    cy = size // 2 - mm(1.2)
    draw.rectangle((mm(6.4), cy - bar // 2, size - mm(6.4), cy + bar // 2), fill=GOLD)
    font = load_font(max(11, mm(3.4)), bold=True)
    centered_text(draw, "TFBC", size - mm(5.6), font, GOLD, size)
    img.save(logo_path)
    return logo_path


def _draw_card_border(draw: ImageDraw.ImageDraw) -> None:
    w, h = CARD_WIDTH_PX, CARD_HEIGHT_PX
    draw.rectangle((0, 0, w - 1, h - 1), outline=NAVY_DARK, width=max(1, mm(0.3)))
    draw.rectangle((mm(1.0), mm(1.0), w - mm(1.0) - 1, h - mm(1.0) - 1), outline=GOLD, width=mm(1.05))
    draw.rectangle((mm(2.3), mm(2.3), w - mm(2.3) - 1, h - mm(2.3) - 1), outline=NAVY, width=max(1, mm(0.25)))


def render_front(person: dict, full_name: str, gate_pass_id: str, qr_path: str | Path | None) -> Image.Image:
    canvas = Image.new("RGB", (CARD_WIDTH_PX, CARD_HEIGHT_PX), CREAM)
    draw = ImageDraw.Draw(canvas)
    _draw_card_border(draw)

    inner_l = mm(2.3)
    inner_r = CARD_WIDTH_PX - mm(2.3) - 1

    # Navy header band
    header_top = mm(2.3)
    header_h = mm(15.2)
    draw.rectangle((inner_l, header_top, inner_r, header_top + header_h), fill=NAVY)
    draw.rectangle((inner_l, header_top + header_h, inner_r, header_top + header_h + mm(0.65)), fill=GOLD)

    logo = Image.open(_ensure_logo()).convert("RGBA")
    logo_size = mm(8.8)
    logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
    canvas.paste(logo, ((CARD_WIDTH_PX - logo_size) // 2, header_top + mm(0.7)), logo)

    church_font = load_font(mm(2.15), bold=True)
    centered_text(draw, "TARLAC FIRST BAPTIST CHURCH", header_top + mm(10.0), church_font, GOLD, CARD_WIDTH_PX)

    title_font = load_font(mm(3.55), bold=True)
    centered_text(draw, "GATE PASS ID", header_top + header_h + mm(1.35), title_font, NAVY, CARD_WIDTH_PX)

    # Portrait photo
    photo_w, photo_h = mm(20.5), mm(24.5)
    px = (CARD_WIDTH_PX - photo_w) // 2
    py = header_top + header_h + mm(6.4)
    frame = mm(0.55)
    draw.rectangle((px - frame - 1, py - frame - 1, px + photo_w + frame + 1, py + photo_h + frame + 1), outline=NAVY, width=1)
    draw.rectangle((px - frame, py - frame, px + photo_w + frame, py + photo_h + frame), outline=GOLD, width=mm(0.55))

    photo_path = person.get("photo_path")
    if photo_path and Path(photo_path).is_file():
        canvas.paste(fit_image(photo_path, (photo_w, photo_h)), (px, py))
    else:
        draw.rectangle((px, py, px + photo_w, py + photo_h), fill=PHOTO_BG)
        centered_text(draw, "NO PHOTO", py + photo_h // 2 - mm(1.2), load_font(mm(2.2), bold=True), MUTED, CARD_WIDTH_PX)

    # Gold name bar
    bar_y = py + photo_h + mm(1.7)
    bar_h = mm(6.6)
    bar_l, bar_r = mm(4.0), CARD_WIDTH_PX - mm(4.0) - 1
    draw.rounded_rectangle((bar_l, bar_y, bar_r, bar_y + bar_h), radius=mm(0.6), fill=GOLD)
    name_font = load_font(mm(2.7), bold=True)
    name_lines = wrap_text(draw, full_name.upper(), name_font, bar_r - bar_l - mm(1.8), max_lines=2)
    line_h = mm(2.85)
    start_y = bar_y + max(0, (bar_h - line_h * len(name_lines)) // 2 - mm(0.15))
    for i, line in enumerate(name_lines):
        centered_text(draw, line, start_y + i * line_h, name_font, NAVY_DARK, CARD_WIDTH_PX)

    # Details on the left, QR on the right — QR must not cover text
    info_y = bar_y + bar_h + mm(1.5)
    label_font = load_font(mm(1.9), bold=True)
    value_font = load_font(mm(2.15), bold=False)
    col_x = mm(4.4)
    qr_size = mm(16.5)
    qr_x = CARD_WIDTH_PX - mm(3.8) - qr_size
    qr_y = info_y + mm(0.2)
    text_max_w = qr_x - col_x - mm(1.6)

    rows = [
        ("ID NO.", gate_pass_id),
        ("PLATE NO.", person.get("plate_number") or "—"),
        ("TRIBE LEADER", person.get("tribe_leader") or "—"),
        ("ADDRESS", person.get("address") or "—"),
    ]
    for label, value in rows:
        draw.text((col_x, info_y), label, font=label_font, fill=GOLD)
        value_lines = wrap_text(draw, str(value), value_font, text_max_w, max_lines=2)
        draw.text((col_x, info_y + mm(2.0)), value_lines[0], font=value_font, fill=TEXT)
        extra = mm(2.15) if len(value_lines) > 1 else 0
        if extra:
            draw.text((col_x, info_y + mm(4.1)), value_lines[1], font=value_font, fill=TEXT)
        info_y += mm(5.15) + extra

    if qr_path and Path(qr_path).is_file():
        qr = Image.open(qr_path).convert("RGB").resize((qr_size, qr_size), Image.Resampling.NEAREST)
        canvas.paste(qr, (qr_x, qr_y))

    return canvas


def render_back() -> Image.Image:
    canvas = Image.new("RGB", (CARD_WIDTH_PX, CARD_HEIGHT_PX), CREAM)
    draw = ImageDraw.Draw(canvas)
    _draw_card_border(draw)

    inner_l = mm(2.3)
    inner_r = CARD_WIDTH_PX - mm(2.3) - 1
    header_top = mm(2.3)
    header_h = mm(12.2)
    draw.rectangle((inner_l, header_top, inner_r, header_top + header_h), fill=NAVY)
    draw.rectangle((inner_l, header_top + header_h, inner_r, header_top + header_h + mm(0.65)), fill=GOLD)

    centered_text(draw, "GATE PASS", header_top + mm(2.2), load_font(mm(3.4), bold=True), WHITE, CARD_WIDTH_PX)
    centered_text(draw, "RULES & INSTRUCTIONS", header_top + mm(6.8), load_font(mm(2.2), bold=True), GOLD, CARD_WIDTH_PX)

    body_font = load_font(mm(2.05), bold=False)
    num_font = load_font(mm(2.05), bold=True)
    y = header_top + header_h + mm(2.4)
    max_w = CARD_WIDTH_PX - mm(12.2)
    for i, rule in enumerate(GATE_PASS_RULES, start=1):
        draw.text((mm(4.6), y), f"{i}.", font=num_font, fill=NAVY)
        lines = wrap_text(draw, rule, body_font, max_w, max_lines=3)
        for line in lines:
            draw.text((mm(8.0), y), line, font=body_font, fill=TEXT)
            y += mm(2.45)
        y += mm(1.15)

    footer_y = CARD_HEIGHT_PX - mm(12.5)
    draw.line((mm(8), footer_y, CARD_WIDTH_PX - mm(8) - 1, footer_y), fill=GOLD, width=max(1, mm(0.22)))
    centered_text(draw, "TARLAC FIRST BAPTIST CHURCH", footer_y + mm(1.5), load_font(mm(2.05), bold=True), NAVY, CARD_WIDTH_PX)
    centered_text(draw, "This card is church property.", footer_y + mm(4.2), load_font(mm(1.9)), MUTED, CARD_WIDTH_PX)
    centered_text(draw, "God bless!", footer_y + mm(6.8), load_font(mm(1.9), bold=True), NAVY, CARD_WIDTH_PX)
    return canvas
