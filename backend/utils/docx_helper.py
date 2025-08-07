from typing import Dict, List, Tuple
import re

from docx import Document


def _is_heading(paragraph) -> bool:
    """Check if a paragraph style is a Heading (any level)."""
    style_name = paragraph.style.name.lower()
    return style_name.startswith("heading")


def extract_sections(doc_path: str) -> List[Tuple[str, int, int]]:
    """Return a list of (title, start_idx, end_idx) for every heading section in a DOCX."""
    doc = Document(doc_path)
    heading_positions: List[Tuple[int, str]] = []

    for idx, para in enumerate(doc.paragraphs):
        if _is_heading(para):
            heading_positions.append((idx, para.text.strip()))

    sections: List[Tuple[str, int, int]] = []
    for i, (start_idx, title) in enumerate(heading_positions):
        end_idx = (
            heading_positions[i + 1][0] if i + 1 < len(heading_positions) else len(doc.paragraphs)
        )
        sections.append((title, start_idx, end_idx))

    return sections


def _replace_runs(paragraph, new_text: str) -> None:
    """Replace all runs in a paragraph with a single run containing new_text."""
    paragraph.clear()
    paragraph.add_run(new_text)


def fill_sections(template_path: str, output_path: str, generated_sections: Dict[str, str]):
    """Copy *template_path* DOCX and overwrite each section's body with *generated_sections* text.

    generated_sections must map the exact heading text -> replacement body string.
    """
    doc = Document(template_path)
    sections = extract_sections(template_path)

    for title, start_idx, end_idx in sections:
        body_text = generated_sections.get(title)
        if not body_text:
            # Skip if we didn't get AI content for this section
            continue

        # Ensure there is at least one paragraph after the heading to work with
        insert_idx = start_idx + 1
        if insert_idx >= len(doc.paragraphs):
            doc.add_paragraph("")

        # Delete all body paragraphs in the original template for this section
        for p_idx in range(end_idx - 1, insert_idx - 1, -1):
            para = doc.paragraphs[p_idx]
            para._element.getparent().remove(para._element)

        # Insert new paragraphs (split on blank lines to preserve paragraphs)
        for para_text in reversed(body_text.split("\n\n")):
            ref_para = doc.paragraphs[insert_idx - 1]
            new_para = ref_para.insert_paragraph_after(para_text)
            # Optional: copy paragraph style from reference or leave default
            new_para.style = ref_para.style

    doc.save(output_path)


def _iter_paragraphs_and_runs(doc):
    """Yield every (paragraph, run) tuple from the main doc and all tables."""

    for para in doc.paragraphs:
        for run in para.runs:
            yield para, run

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    for run in para.runs:
                        yield para, run


def replace_terms_in_docx(template_path: str, output_path: str, replacements: Dict[str, str]):
    """Create *output_path* as a copy of *template_path* with every occurrence of keys in
    *replacements* substituted by their respective values.  Search is case-sensitive to avoid
    accidental changes (e.g., replacing partial words).  Runs are updated in-place so original
    styling (bold/italic etc.) is preserved.
    """

    doc = Document(template_path)

    for _para, run in _iter_paragraphs_and_runs(doc):
        text = run.text
        if not text:
            continue
        for old, new in replacements.items():
            if old in text:
                text = text.replace(old, new)
        run.text = text

    doc.save(output_path)


def replace_placeholders(doc_path: str, output_path: str, values: List[str]):
    """Replace each underline placeholder (one or more consecutive '_') sequentially
    with provided values list.
    """
    doc = Document(doc_path)
    placeholder_regex = r"_+"

    val_iter = iter(values)

    for para in doc.paragraphs:
        if re.search(placeholder_regex, para.text):
            def repl(match):
                try:
                    return next(val_iter)
                except StopIteration:
                    return match.group(0)

            para.text = re.sub(placeholder_regex, repl, para.text, count=1)

    # tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    if re.search(placeholder_regex, para.text):
                        def repl2(match):
                            try:
                                return next(val_iter)
                            except StopIteration:
                                return match.group(0)

                        para.text = re.sub(placeholder_regex, repl2, para.text, count=1)

    doc.save(output_path)


def generate_services_agreement_docx(template_path: str, output_path: str, replacements: Dict[str, str]):
    """Generate a Services Agreement document with specific replacements while preserving formatting.
    
    This function is specifically designed for the Services Agreement template and handles
    the specific placeholders and text patterns found in that document.
    """
    doc = Document(template_path)
    
    # Define the specific replacements for the Services Agreement template
    default_replacements = {
        "________": "",  # Clear the date placeholder
        "Kumar Development": "Service Provider",
        "Client": "Client",
        "Kapil": "Service Provider Representative",
        "Haryana": "State",
        "Bhiwani": "City",
        "INR 500.00/-": "USD 500.00",
    }
    
    # Merge with user-provided replacements
    all_replacements = {**default_replacements, **replacements}
    
    # Apply replacements to all paragraphs and runs
    for para in doc.paragraphs:
        for run in para.runs:
            text = run.text
            if not text:
                continue
            for old, new in all_replacements.items():
                if old in text:
                    text = text.replace(old, new)
            run.text = text
    
    # Handle tables if any
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    for run in para.runs:
                        text = run.text
                        if not text:
                            continue
                        for old, new in all_replacements.items():
                            if old in text:
                                text = text.replace(old, new)
                        run.text = text
    
    doc.save(output_path)
    return output_path


def replace_services_agreement_placeholders(template_path: str, output_path: str, 
                                         effective_date: str = "", client_name: str = "", 
                                         client_address: str = "", signature_name: str = ""):
    """Replace specific placeholders in the Services Agreement template.
    
    This function handles the specific placeholders found in the Services Agreement template:
    - Date placeholder: ________
    - Client name references
    - Address references
    - Signature references
    """
    doc = Document(template_path)
    
    # Find and replace the date placeholder
    date_placeholder = "________"
    date_found = False
    
    for para in doc.paragraphs:
        for run in para.runs:
            if date_placeholder in run.text:
                run.text = run.text.replace(date_placeholder, effective_date)
                date_found = True
                break
        if date_found:
            break
    
    # Replace client name references
    if client_name:
        for para in doc.paragraphs:
            for run in para.runs:
                # Replace "Client" with actual client name in specific contexts
                if "Client" in run.text and "Client shall" in para.text:
                    run.text = run.text.replace("Client", client_name)
    
    # Replace address references (if provided)
    if client_address:
        # This would need more specific logic based on the template structure
        pass
    
    # Replace signature references
    if signature_name:
        for para in doc.paragraphs:
            for run in para.runs:
                if "__________________" in run.text:
                    run.text = run.text.replace("__________________", signature_name)
    
    doc.save(output_path)
    return output_path


async def generate_services_agreement_with_sections(template_path: str, output_path: str, 
                                                   user_answers: Dict[str, str], 
                                                   generated_sections: Dict[str, str]):
    """Generate a complete Services Agreement with AI-generated section content.
    
    This function:
    1. Replaces basic placeholders (dates, names, etc.)
    2. Inserts AI-generated content for each section
    3. Preserves all formatting and styling
    """
    doc = Document(template_path)
    
    # First, replace basic placeholders
    effective_date = user_answers.get("effective_date", "")
    client_name = user_answers.get("client_name", "")
    service_provider_name = user_answers.get("service_provider_name", "")
    
    # Replace date placeholder
    date_placeholder = "________"
    for para in doc.paragraphs:
        for run in para.runs:
            if date_placeholder in run.text:
                run.text = run.text.replace(date_placeholder, effective_date)
    
    # Replace basic name references
    if client_name:
        for para in doc.paragraphs:
            for run in para.runs:
                if "Client" in run.text:
                    run.text = run.text.replace("Client", client_name)
    
    if service_provider_name:
        for para in doc.paragraphs:
            for run in para.runs:
                if "Kumar Development" in run.text:
                    run.text = run.text.replace("Kumar Development", service_provider_name)
    
    # Now insert AI-generated section content
    # Find sections and replace their content
    section_markers = [
        "Services.",
        "Payment Terms.",
        "Term and Termination.",
        "Confidentiality.",
        "Intellectual Property.",
        "Limitation of Liability.",
        "General Provisions."
    ]
    
    for i, para in enumerate(doc.paragraphs):
        para_text = para.text.strip()
        
        # Check if this paragraph is a section header
        for section_name in section_markers:
            if para_text == section_name:
                # Find the section content to insert
                section_content = generated_sections.get(section_name, "")
                if section_content:
                    # Insert the generated content after this paragraph
                    # First, find where this section ends (next section or end of document)
                    section_end = len(doc.paragraphs)
                    for j in range(i + 1, len(doc.paragraphs)):
                        if any(marker in doc.paragraphs[j].text for marker in section_markers):
                            section_end = j
                            break
                    
                    # Remove existing content in this section
                    for k in range(section_end - 1, i, -1):
                        doc.paragraphs[k]._element.getparent().remove(doc.paragraphs[k]._element)
                    
                    # Insert new content
                    content_paragraphs = section_content.split('\n\n')
                    for content_para in content_paragraphs:
                        if content_para.strip():
                            new_para = para.insert_paragraph_after(content_para.strip())
                            # Copy the style from the section header
                            new_para.style = para.style
                
                break
    
    doc.save(output_path)
    return output_path


def find_section_boundaries(doc: Document) -> List[Tuple[str, int, int]]:
    """Find the boundaries of each section in the document."""
    sections = []
    current_section = None
    current_start = 0
    
    for i, para in enumerate(doc.paragraphs):
        para_text = para.text.strip()
        
        # Check if this is a section header
        section_markers = [
            "Services.",
            "Payment Terms.",
            "Term and Termination.",
            "Confidentiality.",
            "Intellectual Property.",
            "Limitation of Liability.",
            "General Provisions."
        ]
        
        if para_text in section_markers:
            # If we have a previous section, save it
            if current_section:
                sections.append((current_section, current_start, i))
            
            # Start new section
            current_section = para_text
            current_start = i
    
    # Add the last section
    if current_section:
        sections.append((current_section, current_start, len(doc.paragraphs)))
    
    return sections 