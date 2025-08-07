import json
import sys
from pathlib import Path
from shutil import copyfile
from typing import Dict, Optional, List

# Ensure project root path for imports
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from backend.utils.docx_helper import (
    extract_sections,
    fill_sections,
    replace_terms_in_docx,
    replace_placeholders,
)
from backend.utils.openai_helper import generate_section_content

TEMPLATE_SRC = "Services Agreement (Kumar Development) TI 06192023.docx"
OUTPUT_DIR = Path("generated")
OUTPUT_DIR.mkdir(exist_ok=True)


def build_generated_doc(
    *,
    section_bodies: Optional[Dict[str, str]] = None,
    replacements: Optional[Dict[str, str]] = None,
    use_ai_for_missing: bool = False,
    output_filename: str = "generalized_output.docx",
    placeholder_values: Optional[List[str]] = None,
) -> Path:
    """Create a fully-customised DOCX by combining section-level replacements and
    global find/replace terms.

    Parameters
    ----------
    section_bodies : dict[str, str] | None
        Mapping of heading text → replacement body.  If a heading is present in the
        template but not in this dict, behaviour depends on *use_ai_for_missing*.
    replacements : dict[str, str] | None
        Plain string substitutions applied after section filling (affects entire
        document, including tables).
    use_ai_for_missing : bool
        If True, any section without user-supplied text is generated via OpenAI.
    output_filename : str
        Basename (not path) for the resulting DOCX written inside *generated/*.
    """

    section_bodies = section_bodies or {}
    replacements = replacements or {}

    # 1. Replace / generate section bodies first (works on temp copy)
    tmp_docx = OUTPUT_DIR / f"tmp_{output_filename}"
    copyfile(TEMPLATE_SRC, tmp_docx)

    # Collect headings from template
    section_titles = [title for title, *_ in extract_sections(str(tmp_docx))]

    generated_map: Dict[str, str] = {}
    for title in section_titles:
        if title in section_bodies:
            generated_map[title] = section_bodies[title]
        elif use_ai_for_missing:
            try:
                generated_map[title] = generate_section_content(title, {})
            except Exception as e:
                print(f"[WARN] AI generation failed for '{title}': {e}")
        # else: leave body untouched

    if generated_map:
        filled_docx = OUTPUT_DIR / f"filled_{output_filename}"
        fill_sections(str(tmp_docx), str(filled_docx), generated_map)
    else:
        filled_docx = tmp_docx

    # 2. Apply placeholder underline replacements if provided
    placeholder_intermediate = filled_docx
    if placeholder_values:
        tmp_placeholder = OUTPUT_DIR / f"ph_{output_filename}"
        replace_placeholders(str(filled_docx), str(tmp_placeholder), placeholder_values)
        placeholder_intermediate = tmp_placeholder

    # 3. Apply global text replacements (this preserves formatting)
    final_docx = OUTPUT_DIR / output_filename
    if replacements:
        replace_terms_in_docx(str(placeholder_intermediate), str(final_docx), replacements)
    else:
        copyfile(placeholder_intermediate, final_docx)

    # Clean up tmp files (keep filled_docx if different and user may inspect)
    try:
        tmp_docx.unlink(missing_ok=True)
    except Exception:
        pass

    return final_docx


if __name__ == "__main__":
    # Example usage with dummy data
    demo_sections = {
        # This will overwrite the entire Services section
        "Services.": "***Demo paragraph for the Services section.***",
        # Add more section names as keys to overwrite
    }

    demo_replacements = {
        "Kumar Development": "Demo Company",
        "Kapil": "Alex Smith",
        "Haryana": "California",
        "Bhiwani": "Los Angeles",
        "INR 500.00/-": "USD 500.00",
    }

    out_path = build_generated_doc(
        section_bodies=demo_sections,
        replacements=demo_replacements,
        use_ai_for_missing=False,
        output_filename="test_generalized_services_agreement.docx",
    )

    print("Generated:", out_path.resolve()) 