"""Generate print-ready Gate Pass IDs at exact ISO ID-1 (CR80) size."""

from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Mm, Pt
from PIL import Image

import config
from gatepass.card_renderer import render_back, render_front
from gatepass.card_spec import CARD_HEIGHT_MM, CARD_WIDTH_MM, PRINT_DPI
from models.person import PersonRepository

# EMU: 914400 per inch. 1 mm = 36000 EMU.
EMU_PER_MM = 36000
PAGE_WIDTH_EMU = int(round(CARD_WIDTH_MM * EMU_PER_MM))
PAGE_HEIGHT_EMU = int(round(CARD_HEIGHT_MM * EMU_PER_MM))
PAGE_WIDTH_TWIPS = int(round(CARD_WIDTH_MM / 25.4 * 1440))
PAGE_HEIGHT_TWIPS = int(round(CARD_HEIGHT_MM / 25.4 * 1440))


def _set_section_id_size(section) -> None:
    section.page_width = Mm(CARD_WIDTH_MM)
    section.page_height = Mm(CARD_HEIGHT_MM)
    section.top_margin = Mm(0)
    section.bottom_margin = Mm(0)
    section.left_margin = Mm(0)
    section.right_margin = Mm(0)
    section.header_distance = Mm(0)
    section.footer_distance = Mm(0)
    section.gutter = Mm(0)

    pg_sz = section._sectPr.find(qn("w:pgSz"))
    if pg_sz is None:
        pg_sz = OxmlElement("w:pgSz")
        section._sectPr.append(pg_sz)
    pg_sz.set(qn("w:w"), str(PAGE_WIDTH_TWIPS))
    pg_sz.set(qn("w:h"), str(PAGE_HEIGHT_TWIPS))
    pg_sz.set(qn("w:orient"), "portrait")


def _zero_paragraph(paragraph) -> None:
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing = 1.0
    fmt.left_indent = Mm(0)
    fmt.right_indent = Mm(0)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_pr = paragraph._p.get_or_add_pPr()
    spacing = p_pr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        p_pr.append(spacing)
    spacing.set(qn("w:before"), "0")
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), "240")
    spacing.set(qn("w:lineRule"), "auto")


def _add_full_bleed_image(doc: Document, image: Image.Image) -> None:
    """Place the ID artwork so it fills the entire page with no Word scaling."""
    buffer = BytesIO()
    image.save(buffer, format="PNG", dpi=(PRINT_DPI, PRINT_DPI))
    buffer.seek(0)

    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    table.allow_autofit = False

    tbl = table._tbl
    tbl_pr = tbl.tblPr if table._tbl.tblPr is not None else OxmlElement("w:tblPr")
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(PAGE_WIDTH_TWIPS))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "0")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)

    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")
        borders.append(el)
    tbl_pr.append(borders)

    cell = table.cell(0, 0)
    cell.width = Emu(PAGE_WIDTH_EMU)
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_w = OxmlElement("w:tcW")
    tc_w.set(qn("w:w"), str(PAGE_WIDTH_TWIPS))
    tc_w.set(qn("w:type"), "dxa")
    tc_pr.append(tc_w)

    tc_mar = OxmlElement("w:tcMar")
    for side in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), "0")
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)

    tr = table.rows[0]._tr
    tr_pr = tr.get_or_add_trPr()
    tr_height = OxmlElement("w:trHeight")
    tr_height.set(qn("w:val"), str(PAGE_HEIGHT_TWIPS))
    tr_height.set(qn("w:hRule"), "exact")
    tr_pr.append(tr_height)

    paragraph = cell.paragraphs[0]
    _zero_paragraph(paragraph)
    run = paragraph.add_run()
    run.add_picture(buffer, width=Emu(PAGE_WIDTH_EMU), height=Emu(PAGE_HEIGHT_EMU))


def _save_png(image: Image.Image, path: Path) -> None:
    image.save(path, format="PNG", dpi=(PRINT_DPI, PRINT_DPI))


def _save_pdf(front: Image.Image, back: Image.Image, path: Path) -> None:
    front.convert("RGB").save(
        path,
        "PDF",
        resolution=float(PRINT_DPI),
        save_all=True,
        append_images=[back.convert("RGB")],
    )


class GatePassDocxGenerator:
    def __init__(self) -> None:
        self._people = PersonRepository()

    def generate(self, person_id: int, output_dir: Path | None = None) -> tuple[bool, str]:
        person = self._people.get_by_id(person_id)
        if not person:
            return False, "Person not found."

        gate_pass_id = person["gate_pass_id"]
        full_name = PersonRepository.full_name(person)
        out_dir = output_dir or config.EXPORTS_DIR
        out_dir.mkdir(parents=True, exist_ok=True)

        qr_path = person.get("qr_code_path")
        if not qr_path or not Path(qr_path).is_file():
            fallback = config.QR_CODES_DIR / f"{gate_pass_id}.png"
            qr_path = str(fallback) if fallback.is_file() else None

        front = render_front(person, full_name, gate_pass_id, qr_path)
        back = render_back()

        front_png = out_dir / f"GatePass_{gate_pass_id}_front.png"
        back_png = out_dir / f"GatePass_{gate_pass_id}_back.png"
        pdf_path = out_dir / f"GatePass_{gate_pass_id}.pdf"
        docx_path = out_dir / f"GatePass_{gate_pass_id}.docx"

        _save_png(front, front_png)
        _save_png(back, back_png)
        _save_pdf(front, back, pdf_path)

        doc = Document()
        if doc.paragraphs:
            empty = doc.paragraphs[0]
            empty._element.getparent().remove(empty._element)

        section = doc.sections[0]
        _set_section_id_size(section)
        style = doc.styles["Normal"]
        style.font.size = Pt(1)
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(0)

        _add_full_bleed_image(doc, front)

        doc.add_section()
        _set_section_id_size(doc.sections[1])
        _add_full_bleed_image(doc, back)

        doc.save(docx_path)

        return (
            True,
            f"{docx_path}\nPDF: {pdf_path}\nPrint at 100% / Actual Size (do not use Fit to Page).",
        )

    def render_preview(self, person_id: int) -> Image.Image | None:
        person = self._people.get_by_id(person_id)
        if not person:
            return None
        qr_path = person.get("qr_code_path")
        if not qr_path or not Path(qr_path).is_file():
            fallback = config.QR_CODES_DIR / f"{person['gate_pass_id']}.png"
            qr_path = str(fallback) if fallback.is_file() else None
        return render_front(person, PersonRepository.full_name(person), person["gate_pass_id"], qr_path)
