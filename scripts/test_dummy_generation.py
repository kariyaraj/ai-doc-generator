import os
import sys
from pathlib import Path
from shutil import copyfile

# Ensure project root on sys.path so 'backend' package is importable when script executed directly.
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from backend.utils.docx_helper import extract_sections, fill_sections

TEMPLATE_SRC = "Services Agreement (Kumar Development) TI 06192023.docx"
TEMPLATE_COPY = "template_services_agreement.docx"
OUTPUT_DIR = Path("generated")
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DOC = OUTPUT_DIR / "test_dummy_services_agreement.docx"

# Copy original template to avoid altering source file
copyfile(TEMPLATE_SRC, TEMPLATE_COPY)

section_titles = [title for title, *_ in extract_sections(TEMPLATE_COPY)]

dummy_sections = {
    title: f"Dummy placeholder content for '{title}'. This text should appear under the heading in the generated agreement."  # noqa: E501
    for title in section_titles
}

fill_sections(TEMPLATE_COPY, str(OUTPUT_DOC), dummy_sections)

print(f"Generated dummy agreement at {OUTPUT_DOC.resolve()}") 