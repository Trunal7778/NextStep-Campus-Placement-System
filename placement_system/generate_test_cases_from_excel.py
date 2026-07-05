from collections import OrderedDict
import re

import openpyxl
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


INPUT_XLSX = "placement_system_test_cases.xlsx"
OUTPUT_DOCX = "Unit_Test_Cases_All_Modules_Formatted.docx"


def normalize_text(value):
    if value is None:
        return ""
    return str(value).strip()


def extract_tc_number(test_id):
    match = re.search(r"(\d+)", test_id or "")
    return int(match.group(1)) if match else None


def set_cell_border(cell):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()

    tc_borders = tc_pr.find(qn("w:tcBorders"))
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)

    for edge in ("top", "left", "bottom", "right"):
        edge_tag = qn(f"w:{edge}")
        edge_element = tc_borders.find(edge_tag)
        if edge_element is None:
            edge_element = OxmlElement(f"w:{edge}")
            tc_borders.append(edge_element)

        edge_element.set(qn("w:val"), "single")
        edge_element.set(qn("w:sz"), "8")
        edge_element.set(qn("w:space"), "0")
        edge_element.set(qn("w:color"), "000000")


def set_table_borders(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    tbl_borders = tbl_pr.find(qn("w:tblBorders"))
    if tbl_borders is None:
        tbl_borders = OxmlElement("w:tblBorders")
        tbl_pr.append(tbl_borders)

    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge_tag = qn(f"w:{edge}")
        edge_element = tbl_borders.find(edge_tag)
        if edge_element is None:
            edge_element = OxmlElement(f"w:{edge}")
            tbl_borders.append(edge_element)

        edge_element.set(qn("w:val"), "single")
        edge_element.set(qn("w:sz"), "8")
        edge_element.set(qn("w:space"), "0")
        edge_element.set(qn("w:color"), "000000")


def style_cell_text(cell, bold=False, center=False):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY

    if not paragraph.runs:
        run = paragraph.add_run()
    else:
        run = paragraph.runs[0]

    font = run.font
    font.name = "Times New Roman"
    font.size = Pt(10)
    font.bold = bold


def read_test_cases_by_module(xlsx_path):
    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb[wb.sheetnames[0]]

    headers = [normalize_text(ws.cell(1, c).value).lower() for c in range(1, ws.max_column + 1)]

    def idx(header_name):
        return headers.index(header_name) + 1

    col_test_id = idx("test case id")
    col_module = idx("module")
    col_scenario = idx("test scenario")
    col_steps = idx("test steps")
    col_expected = idx("expected result")
    col_status = idx("output  status")

    grouped = OrderedDict()

    for r in range(2, ws.max_row + 1):
        test_id = normalize_text(ws.cell(r, col_test_id).value)
        module = normalize_text(ws.cell(r, col_module).value)
        scenario = normalize_text(ws.cell(r, col_scenario).value)
        steps = normalize_text(ws.cell(r, col_steps).value)
        expected = normalize_text(ws.cell(r, col_expected).value)
        status = normalize_text(ws.cell(r, col_status).value)

        if not any([test_id, module, scenario, steps, expected, status]):
            continue

        if not module:
            module = "Uncategorized"

        row = {
            "id": test_id,
            "case": scenario,
            "action": steps,
            "expected": expected,
            "status": status,
        }

        if module not in grouped:
            grouped[module] = []
        grouped[module].append(row)

    return grouped


def module_heading(module_name, cases):
    numbers = [extract_tc_number(c["id"]) for c in cases if extract_tc_number(c["id"]) is not None]
    if numbers:
        return f"{module_name} (TC-{min(numbers):02d} to TC-{max(numbers):02d})"
    return module_name


def add_module_table(document, module_name, cases):
    heading_text = module_heading(module_name, cases)
    heading = document.add_paragraph(heading_text)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_run = heading.runs[0]
    h_run.font.name = "Times New Roman"
    h_run.font.size = Pt(12)
    h_run.font.bold = True

    table = document.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    headers = ["Test ID", "Test Case", "Action", "Expected Result", "Status"]
    for i, text in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = text
        style_cell_text(cell, bold=True, center=True)
        set_cell_border(cell)

    for tc in cases:
        row = table.add_row().cells
        row[0].text = tc["id"]
        row[1].text = tc["case"]
        row[2].text = tc["action"]
        row[3].text = tc["expected"]
        row[4].text = tc["status"]

        for i, cell in enumerate(row):
            style_cell_text(cell, center=(i in (0, 4)))
            set_cell_border(cell)

    set_table_borders(table)


def generate_document(input_xlsx, output_docx):
    grouped = read_test_cases_by_module(input_xlsx)

    doc = Document()

    title = doc.add_paragraph("4.3 Unit Test Cases")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t_run = title.runs[0]
    t_run.font.name = "Times New Roman"
    t_run.font.size = Pt(14)
    t_run.font.bold = True

    for idx, (module, cases) in enumerate(grouped.items(), start=1):
        sub = doc.add_paragraph(f"{idx}. {module_heading(module, cases)}")
        sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s_run = sub.runs[0]
        s_run.font.name = "Times New Roman"
        s_run.font.size = Pt(11)
        s_run.font.bold = True

        add_module_table(doc, module, cases)

        if idx < len(grouped):
            doc.add_paragraph()

    doc.save(output_docx)


if __name__ == "__main__":
    generate_document(INPUT_XLSX, OUTPUT_DOCX)
    print(f"Created: {OUTPUT_DOCX}")
