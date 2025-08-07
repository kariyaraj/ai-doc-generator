import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from backend.utils.docx_helper import replace_terms_in_docx

TEMPLATE_SRC = "Services Agreement (Kumar Development) TI 06192023.docx"
OUTPUT_DIR = Path("generated")
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DOC = OUTPUT_DIR / "test_term_services_agreement.docx"

replacements = {
    "Kumar Development": "Test DevCo",
    "Kapil": "John Doe",
    "Bhiwani": "Metropolis",
    "Haryana": "California",
    "INR 500.00/-": "USD 500.00",
    # Add more as needed
}

replace_terms_in_docx(TEMPLATE_SRC, str(OUTPUT_DOC), replacements)

print(f"Generated term-replaced agreement at {OUTPUT_DOC.resolve()}") 