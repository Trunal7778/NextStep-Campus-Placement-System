from zipfile import ZipFile
from pathlib import Path

DOCX = Path(__file__).resolve().parent / "Project_placement.docx"
OUT = Path(__file__).resolve().parent / "doc_format_verification.txt"

with ZipFile(DOCX, "r") as z:
    doc_xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
    styles_xml = z.read("word/styles.xml").decode("utf-8", errors="ignore")

checks = {
    "has_page_borders": "w:pgBorders" in doc_xml,
    "has_times_new_roman": "Times New Roman" in styles_xml or "Times New Roman" in doc_xml,
    "has_heading1_16": 'w:styleId="Heading1"' in styles_xml and 'w:sz w:val="32"' in styles_xml,
    "has_heading2_14": 'w:styleId="Heading2"' in styles_xml and 'w:sz w:val="28"' in styles_xml,
    "has_body_12_anywhere": 'w:sz w:val="24"' in styles_xml or 'w:sz w:val="24"' in doc_xml,
}

lines = [f"document: {DOCX}"]
for k, v in checks.items():
    lines.append(f"{k}: {v}")

OUT.write_text("\n".join(lines), encoding="utf-8")
