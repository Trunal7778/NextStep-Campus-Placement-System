from collections import OrderedDict
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from openpyxl import load_workbook


INPUT_XLSX = Path("placement_system_test_cases.xlsx")
OUTPUT_DOCX = Path("placement_system_test_cases_formatted.docx")


def set_default_font(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(12)


def add_module_heading(document: Document, index: int, module_name: str) -> None:
    heading = document.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = heading.add_run(f"{index}. {module_name} Module")
    run.bold = True
    run.underline = True
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(14)


def format_header_cell(cell) -> None:
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if not para.runs:
        para.add_run(cell.text)
    for run in para.runs:
        run.bold = True
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        run.font.size = Pt(12)


def format_body_cell(cell) -> None:
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    for para in cell.paragraphs:
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if not para.runs:
            para.add_run(para.text)
        for run in para.runs:
            run.font.name = "Times New Roman"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            run.font.size = Pt(12)


def build_table(document: Document, rows: list[tuple[str, str, str, str, str]]) -> None:
    headers = ["Test ID", "Test Case", "Action", "Expected Result", "Status"]
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False

    col_widths = [Inches(1.35), Inches(1.45), Inches(1.8), Inches(2.0), Inches(0.7)]
    for idx, width in enumerate(col_widths):
        table.columns[idx].width = width

    hdr_cells = table.rows[0].cells
    for i, label in enumerate(headers):
        hdr_cells[i].text = label
        format_header_cell(hdr_cells[i])

    for test_id, test_case, action, expected, status in rows:
        row_cells = table.add_row().cells
        row_cells[0].text = test_id
        row_cells[1].text = test_case
        row_cells[2].text = action
        row_cells[3].text = expected
        row_cells[4].text = status

        for cell in row_cells:
            format_body_cell(cell)


def load_grouped_testcases(xlsx_path: Path) -> OrderedDict[str, list[tuple[str, str, str, str, str]]]:
    wb = load_workbook(xlsx_path, data_only=True)
    ws = wb.active

    grouped: OrderedDict[str, list[tuple[str, str, str, str, str]]] = OrderedDict()

    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue

        test_id = str(row[0]).strip() if row[0] else ""
        module = str(row[1]).strip() if row[1] else "General"
        test_case = str(row[2]).strip() if row[2] else ""
        action = str(row[3]).strip() if row[3] else ""
        expected_result = str(row[4]).strip() if row[4] else ""
        status = str(row[5]).strip() if row[5] else ""

        grouped.setdefault(module, []).append(
            (test_id, test_case, action, expected_result, status)
        )

    return grouped


def convert_excel_to_word(input_file: Path, output_file: Path) -> None:
    grouped = load_grouped_testcases(input_file)

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

    set_default_font(document)

    for index, (module_name, rows) in enumerate(grouped.items(), start=1):
        add_module_heading(document, index, module_name)
        build_table(document, rows)

        if index != len(grouped):
            document.add_page_break()

    document.save(output_file)


if __name__ == "__main__":
    convert_excel_to_word(INPUT_XLSX, OUTPUT_DOCX)
    print(f"Created: {OUTPUT_DOCX}")
