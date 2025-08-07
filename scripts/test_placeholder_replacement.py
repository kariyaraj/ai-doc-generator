from pathlib import Path
from shutil import copyfile
import re
from docx import Document

TEMPLATE_SRC = "Services Agreement (Kumar Development) TI 06192023.docx"
OUTPUT_DIR = Path("generated")
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DOC = OUTPUT_DIR / "test_placeholder_services_agreement.docx"

copyfile(TEMPLATE_SRC, OUTPUT_DOC)

doc = Document(OUTPUT_DOC)

# Sequential replacement mapping based on position in document
replacement_values = [
    "20 July 2025",          # Effective Date
    "ACME LLC",             # Client Name (first occurrence)
    "123 Main St, Springfield, USA",  # Client Address
    "Jane Smith"            # Signature Name
]

value_iter = iter(replacement_values)

placeholder_regex = re.compile(r"_+")

for para in doc.paragraphs:
    if placeholder_regex.search(para.text):
        def repl(match):
            try:
                return next(value_iter)
            except StopIteration:
                return match.group(0)  # leave unchanged if out of values
        para.text = placeholder_regex.sub(repl, para.text, count=1)  # replace first match per paragraph

# After loop, save doc

# Optionally add 'Client Name' in signature block where underscores > 5 underscores but not replaced? capture earlier but fine.

doc.save(OUTPUT_DOC)

print(f"Generated placeholder-filled agreement at {OUTPUT_DOC.resolve()}") 