import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC_PATH = Path(__file__).resolve().parent / "Project_placement.docx"
OUT_PATH = Path(__file__).resolve().parent / "Project_placement_formatted.docx"
REPORT_PATH = Path(__file__).resolve().parent / "format_update_report.txt"


def set_section_page_border(section, display_mode="allPages"):
    """Set a clean black page border on the section."""
    sect_pr = section._sectPr
    pg_borders = sect_pr.find(qn("w:pgBorders"))
    if pg_borders is None:
        pg_borders = OxmlElement("w:pgBorders")
        sect_pr.append(pg_borders)

    pg_borders.set(qn("w:offsetFrom"), "page")
    pg_borders.set(qn("w:display"), display_mode)
    pg_borders.set(qn("w:zOrder"), "front")

    for edge in ("top", "left", "bottom", "right"):
        edge_tag = qn(f"w:{edge}")
        edge_el = pg_borders.find(edge_tag)
        if edge_el is None:
            edge_el = OxmlElement(f"w:{edge}")
            pg_borders.append(edge_el)
        edge_el.set(qn("w:val"), "single")
        edge_el.set(qn("w:sz"), "12")
        edge_el.set(qn("w:space"), "24")
        edge_el.set(qn("w:color"), "000000")


def clear_section_page_border(section):
    sect_pr = section._sectPr
    pg_borders = sect_pr.find(qn("w:pgBorders"))
    if pg_borders is not None:
        sect_pr.remove(pg_borders)


def set_run_font(run, name="Times New Roman", size=12, bold=None):
    run.font.name = name
    run.font.size = None if size is None else __import__("docx.shared").shared.Pt(size)
    if bold is not None:
        run.font.bold = bold


def paragraph_text(paragraph):
    return paragraph.text.strip() if paragraph.text else ""


def apply_fonts(doc):
    # Base style defaults
    if "Normal" in doc.styles:
        doc.styles["Normal"].font.name = "Times New Roman"
        doc.styles["Normal"].font.size = __import__("docx.shared").shared.Pt(12)

    if "Heading 1" in doc.styles:
        doc.styles["Heading 1"].font.name = "Times New Roman"
        doc.styles["Heading 1"].font.size = __import__("docx.shared").shared.Pt(16)
        doc.styles["Heading 1"].font.bold = True

    if "Heading 2" in doc.styles:
        doc.styles["Heading 2"].font.name = "Times New Roman"
        doc.styles["Heading 2"].font.size = __import__("docx.shared").shared.Pt(14)
        doc.styles["Heading 2"].font.bold = True

    chapter_re = re.compile(r"^CHAPTER\s+\d+", re.IGNORECASE)
    subhead_re = re.compile(r"^\d+(\.\d+)+\s+")

    for paragraph in doc.paragraphs:
        text = paragraph_text(paragraph)
        if not text:
            continue

        if chapter_re.match(text):
            for run in paragraph.runs:
                set_run_font(run, size=16, bold=True)
            continue

        if subhead_re.match(text):
            for run in paragraph.runs:
                set_run_font(run, size=14, bold=True)
            continue

        for run in paragraph.runs:
            set_run_font(run, size=12)

    # Apply same font baseline inside tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    text = paragraph_text(paragraph)
                    if not text:
                        continue
                    for run in paragraph.runs:
                        set_run_font(run, size=12)


def main():
    if not DOC_PATH.exists():
        raise FileNotFoundError(f"Document not found: {DOC_PATH}")

    doc = Document(DOC_PATH)

    # Borders from page 2 onward:
    # section 1 -> no border on first page, border on subsequent pages.
    # additional sections -> border on all pages to keep continuity.
    if len(doc.sections) >= 1:
        clear_section_page_border(doc.sections[0])
        set_section_page_border(doc.sections[0], display_mode="notFirstPage")

    if len(doc.sections) > 1:
        for sec in doc.sections[1:]:
            clear_section_page_border(sec)
            set_section_page_border(sec, display_mode="allPages")

    apply_fonts(doc)
    doc.save(OUT_PATH)

    REPORT_PATH.write_text(
        "\n".join(
            [
                f"Updated: {DOC_PATH}",
                f"Saved as: {OUT_PATH}",
                f"Timestamp: {datetime.now().isoformat()}",
                "Page border: Applied from page 2 onward (first page excluded).",
                "Font: Times New Roman across content.",
                "Heading size: 16, Sub-heading size: 14, Body size: 12.",
                "Note: Exact stop at page 50 is not directly controllable in python-docx without Word pagination APIs.",
            ]
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
