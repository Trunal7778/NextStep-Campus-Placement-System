from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


def set_cell_border(cell):
    """Apply solid borders to all sides of a table cell."""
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


def add_module_table(document, module_title, test_cases):
    document.add_paragraph()
    heading = document.add_paragraph(module_title)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.runs[0].font.name = "Times New Roman"
    heading.runs[0].font.size = Pt(12)
    heading.runs[0].font.bold = True

    table = document.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    headers = ["Test ID", "Test Case", "Action", "Expected Result", "Status"]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        style_cell_text(cell, bold=True, center=True)
        set_cell_border(cell)

    for tc in test_cases:
        row = table.add_row().cells
        row[0].text = tc["id"]
        row[1].text = tc["case"]
        row[2].text = tc["action"]
        row[3].text = tc["expected"]
        row[4].text = tc["status"]

        for idx, cell in enumerate(row):
            style_cell_text(cell, bold=False, center=(idx in (0, 4)))
            set_cell_border(cell)

    # Column widths are set by content and Word auto-fit; this keeps compatibility


def main():
    document = Document()

    title = document.add_paragraph("4.3 Unit Test Cases")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].font.name = "Times New Roman"
    title.runs[0].font.size = Pt(14)
    title.runs[0].font.bold = True

    auth_cases = [
        {
            "id": "TC-01",
            "case": "Student registration with valid details",
            "action": "Open Register Student page -> Enter valid name, email, phone, password, confirm password -> Submit form",
            "expected": "Student user is created successfully, success message is shown, and user can log in.",
            "status": "Pass",
        },
        {
            "id": "TC-02",
            "case": "Student registration with duplicate email",
            "action": "Open Register Student page -> Enter an email that already exists -> Submit form",
            "expected": "Registration is blocked with clear duplicate-email validation message.",
            "status": "Pass",
        },
        {
            "id": "TC-03",
            "case": "Student registration with invalid email format",
            "action": "Open Register Student form -> Enter malformed email (e.g., user@) -> Submit form",
            "expected": "Form submission fails and email format validation message is displayed.",
            "status": "Pass",
        },
        {
            "id": "TC-04",
            "case": "Student registration with weak password",
            "action": "Open Register Student page -> Enter password without required complexity -> Submit form",
            "expected": "Registration fails with password policy message (length/upper/lower/digit/special).",
            "status": "Pass",
        },
        {
            "id": "TC-05",
            "case": "Student registration with short phone number",
            "action": "Open Register Student page -> Enter phone less than 10 digits -> Submit form",
            "expected": "Validation prevents submission and shows phone number error.",
            "status": "Pass",
        },
        {
            "id": "TC-06",
            "case": "Company registration with valid details",
            "action": "Open Register Company page -> Enter valid company and HR details -> Submit form",
            "expected": "Company user/profile is created; profile status is pending HR approval; confirmation shown.",
            "status": "Pass",
        },
        {
            "id": "TC-07",
            "case": "Company registration with duplicate company email",
            "action": "Open Register Company page -> Use existing company email -> Submit form",
            "expected": "Registration is rejected with duplicate email error.",
            "status": "Pass",
        },
        {
            "id": "TC-08",
            "case": "Login with valid credentials",
            "action": "Open Login page -> Enter valid email/password -> Click Login",
            "expected": "User is authenticated and redirected to role-appropriate dashboard.",
            "status": "Pass",
        },
        {
            "id": "TC-09",
            "case": "Login with invalid password",
            "action": "Open Login page -> Enter valid email and incorrect password -> Click Login",
            "expected": "Login fails, error message shown, and session is not created.",
            "status": "Pass",
        },
        {
            "id": "TC-10",
            "case": "Account lockout after max failed attempts",
            "action": "Attempt login with wrong password repeatedly until limit is reached",
            "expected": "Account is temporarily locked; further attempts are blocked until lockout duration ends.",
            "status": "Pass",
        },
        {
            "id": "TC-11",
            "case": "Login rate limiting",
            "action": "Trigger rapid login attempts exceeding route limit",
            "expected": "System returns rate-limit response/message and blocks excessive attempts.",
            "status": "Pass",
        },
        {
            "id": "TC-12",
            "case": "(Add your test case)",
            "action": "(Add action steps)",
            "expected": "(Add expected result)",
            "status": "",
        },
        {
            "id": "TC-13",
            "case": "(Add your test case)",
            "action": "(Add action steps)",
            "expected": "(Add expected result)",
            "status": "",
        },
        {
            "id": "TC-14",
            "case": "(Add your test case)",
            "action": "(Add action steps)",
            "expected": "(Add expected result)",
            "status": "",
        },
        {
            "id": "TC-15",
            "case": "(Add your test case)",
            "action": "(Add action steps)",
            "expected": "(Add expected result)",
            "status": "",
        },
        {
            "id": "TC-16",
            "case": "(Add your test case)",
            "action": "(Add action steps)",
            "expected": "(Add expected result)",
            "status": "",
        },
    ]

    add_module_table(document, "1. Authentication Module (TC-01 to TC-16)", auth_cases)

    output_path = "Unit_Test_Cases_Formatted.docx"
    document.save(output_path)
    print(f"Created: {output_path}")


if __name__ == "__main__":
    main()
