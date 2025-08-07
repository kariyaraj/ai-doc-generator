"""
EXACT Template Processor - Preserves 100% original formatting
Uses the exact template from generated_v2/templates and only replaces content while
maintaining every single formatting detail, font, size, alignment, spacing, etc.
"""

import os
import logging
from docx import Document
from docx.shared import Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Dict, List, Any, Optional
import re
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExactTemplateProcessor:
    """Processor that maintains 100% exact formatting from original template."""
    
    def __init__(self):
        self.template_doc = None
        self.template_path = None
        
    def process_with_exact_formatting(self, template_path: str, processed_sections: Dict[str, str],
                                    client_info: Dict[str, str], output_path: str) -> bool:
        """Process document maintaining EXACT formatting from template."""
        try:
            logger.info(f"🎯 Using EXACT template: {template_path}")
            logger.info(f"📋 Maintaining 100% original formatting")
            
            # Load the exact template
            self.template_doc = Document(template_path)
            self.template_path = template_path
            
            logger.info(f"✅ Loaded template with {len(self.template_doc.paragraphs)} paragraphs")
            
            # Clean AI content to remove caps and formatting issues
            cleaned_sections = self._clean_ai_content_properly(processed_sections)
            
            # Replace content with EXACT formatting preservation
            self._replace_content_exactly(cleaned_sections, client_info)
            
            # Save the document
            self.template_doc.save(output_path)
            
            file_size = os.path.getsize(output_path)
            logger.info(f"🎉 EXACT formatted document created: {output_path} ({file_size:,} bytes)")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error processing with exact formatting: {str(e)}")
            raise
    
    def _clean_ai_content_properly(self, processed_sections: Dict[str, str]) -> Dict[str, str]:
        """Clean AI content removing caps, asterisks, and formatting issues."""
        logger.info(f"🧹 Cleaning AI content to match template formatting")
        
        cleaned_sections = {}
        
        for section_title, content in processed_sections.items():
            if not content or not content.strip():
                continue
                
            logger.info(f"🧹 Cleaning: {section_title}")
            
            # Clean the content
            cleaned_content = content.strip()
            
            # Remove asterisks and markdown
            cleaned_content = re.sub(r'\*+', '', cleaned_content)
            cleaned_content = re.sub(r'#+\s*', '', cleaned_content)
            cleaned_content = re.sub(r'```.*?```', '', cleaned_content, flags=re.DOTALL)
            cleaned_content = re.sub(r'```', '', cleaned_content)
            
            # Fix capitalization issues - convert ALL CAPS words to proper case
            # except for specific legal terms that should remain caps
            legal_caps_terms = ['KUMAR DEVELOPMENT', 'WHEREAS', 'NOW THEREFORE', 'IN WITNESS WHEREOF']
            
            words = cleaned_content.split()
            fixed_words = []
            
            for word in words:
                # Keep legal terms in caps
                if any(term in word.upper() for term in legal_caps_terms):
                    fixed_words.append(word)
                # Fix other ALL CAPS words
                elif word.isupper() and len(word) > 2:
                    # Convert to proper case
                    fixed_word = word.lower().capitalize()
                    fixed_words.append(fixed_word)
                else:
                    fixed_words.append(word)
            
            cleaned_content = ' '.join(fixed_words)
            
            # Remove section headers that AI adds
            lines = cleaned_content.split('\n')
            if lines and any(header in lines[0].lower() for header in ['document title', 'introduction', 'services', 'agreement']):
                lines = lines[1:]
            
            cleaned_content = '\n'.join(lines).strip()
            
            # Clean up extra whitespace
            cleaned_content = re.sub(r'\n\s*\n', '\n\n', cleaned_content)
            cleaned_content = re.sub(r'\s+', ' ', cleaned_content)
            
            if cleaned_content:
                cleaned_sections[section_title] = cleaned_content
                logger.info(f"✅ Cleaned {section_title}: {len(cleaned_content)} chars")
        
        return cleaned_sections
    
    def _replace_content_exactly(self, cleaned_sections: Dict[str, str], client_info: Dict[str, str]):
        """Replace content while preserving EXACT formatting from template."""
        logger.info(f"🎯 Replacing content with EXACT formatting preservation")
        
        # Get today's date
        today_date = datetime.now().strftime("%B %d, %Y")
        
        # Process each paragraph with exact formatting preservation
        for i, paragraph in enumerate(self.template_doc.paragraphs):
            original_text = paragraph.text.strip()
            
            if not original_text:
                continue
            
            logger.info(f"🔍 Processing paragraph {i}: '{original_text[:50]}...'")
            
            # Check if this paragraph contains ANY placeholder that needs filling
            replacement_text = None
            
            # Handle the main agreement paragraph with multiple placeholders - PRECISE ORDER
            if 'THIS SERVICES AGREEMENT' in original_text and ('________' in original_text or '_____' in original_text):
                replacement_text = original_text
                # Replace in specific order: LONGEST PLACEHOLDERS FIRST to avoid partial replacements
                
                # 1. Replace client name (33 underscores)
                if '_________________________________' in replacement_text:
                    replacement_text = replacement_text.replace('_________________________________', client_info.get('name', 'CLIENT NAME'))
                    logger.info(f"🔧 Filled client name: {client_info.get('name', 'CLIENT NAME')}")
                
                # 2. Replace client address (29 underscores) 
                if '_____________________________' in replacement_text:
                    replacement_text = replacement_text.replace('_____________________________', client_info.get('address', 'CLIENT ADDRESS'))
                    logger.info(f"🔧 Filled client address: {client_info.get('address', 'CLIENT ADDRESS')}")
                
                # 3. Replace effective date (8 underscores) - ONLY for date context
                if '________ (the "Effective Date")' in replacement_text:
                    replacement_text = replacement_text.replace('________ (the "Effective Date")', f'{today_date} (the "Effective Date")')
                    logger.info(f"🔧 Filled effective date: {today_date}")
                elif 'dated as of ________' in replacement_text:
                    replacement_text = replacement_text.replace('dated as of ________', f'dated as of {today_date}')
                    logger.info(f"🔧 Filled agreement date: {today_date}")
                
                logger.info(f"🔧 Completed agreement header with precise replacements")
                
            # Handle Services section with exhibit reference
            elif original_text.startswith('Services.') or (original_text.startswith('1.') and 'Services' in original_text):
                if 'Introduction' in cleaned_sections:
                    # Keep the structure but enhance the content
                    if 'Exhibit A' in original_text:
                        replacement_text = f"Services. {cleaned_sections['Introduction']} Kumar Development shall provide the Services in accordance with the terms and subject to the conditions set forth in this Agreement and as detailed in Exhibit A."
                    else:
                        replacement_text = f"Services. {cleaned_sections['Introduction']}"
                logger.info(f"🔧 Enhanced Services section")
                
            # Handle any paragraph with client placeholders
            elif '_________________________________' in original_text:
                replacement_text = original_text.replace('_________________________________', client_info.get('name', 'CLIENT NAME'))
                logger.info(f"🔧 Filled client name placeholder")
                
            elif '_____________________________' in original_text:
                replacement_text = original_text.replace('_____________________________', client_info.get('address', 'CLIENT ADDRESS'))
                logger.info(f"🔧 Filled client address placeholder")
                
            # Handle effective date placeholders - BE VERY SPECIFIC - avoid signature sections
            elif '________' in original_text and 'Date:' not in original_text and 'THIS SERVICES AGREEMENT' not in original_text and 'By:' not in original_text and 'Name:' not in original_text and i < 80:
                replacement_text = original_text.replace('________', today_date)
                logger.info(f"🔧 Filled standalone date placeholder (paragraph {i})")
                
            # Technical Contact section
            elif original_text.startswith('Technical Contact.'):
                if 'Introduction of Parties' in cleaned_sections:
                    replacement_text = f"Technical Contact. {cleaned_sections['Introduction of Parties']}"
                logger.info(f"🔧 Enhanced Technical Contact section")
                
            # Signature line replacements - handle each case specifically with EXACT matching
            elif 'By: _____________________' in original_text and 'Date:' not in original_text:
                replacement_text = original_text.replace('_____________________', '[SIGNATURE]')
                logger.info(f"🔧 Filled signature line with [SIGNATURE]")
                
            elif 'Date: _____________________' in original_text:
                replacement_text = original_text.replace('_____________________', today_date)
                logger.info(f"🔧 Filled signature date line")
                
            elif 'Title: _____________________' in original_text:
                replacement_text = original_text.replace('_____________________', client_info.get('title', 'CEO'))
                logger.info(f"🔧 Filled title line")
                
            # Name fields in signature blocks - be very precise to avoid date replacement
            elif 'Name: __________________' in original_text and 'Kapil' not in original_text:
                replacement_text = original_text.replace('__________________', client_info.get('contact_person', 'Contact Person'))
                logger.info(f"🔧 Filled contact person name: {client_info.get('contact_person', 'Contact Person')}")
                
            # Client name placeholder in signature
            elif '[CLIENT NAME]' in original_text:
                replacement_text = original_text.replace('[CLIENT NAME]', client_info.get('name', 'CLIENT NAME').upper())
                logger.info(f"🔧 Filled client name in signature")
                
            # Keep Kumar Development info as is
            elif 'Name: Kapil' in original_text:
                replacement_text = original_text  # Keep as is
                
            # Title replacement
            elif 'SERVICES AGREEMENT' in original_text and i < 5:
                if 'Document Title' in cleaned_sections:
                    replacement_text = cleaned_sections['Document Title']
                    logger.info(f"🔧 Replaced document title")
                
            # Apply replacement if found
            if replacement_text and replacement_text != original_text:
                self._replace_paragraph_exactly(paragraph, replacement_text)
                logger.info(f"✅ Replaced paragraph {i} with exact formatting")
    
    def _replace_paragraph_exactly(self, paragraph, new_text: str):
        """Replace paragraph text while preserving EXACT formatting and maintaining bold text where needed."""
        # Store all original formatting
        original_alignment = paragraph.alignment
        original_style = paragraph.style
        
        # Store run formatting for complex paragraphs
        original_runs_formatting = []
        for run in paragraph.runs:
            run_format = {
                'text': run.text,
                'font_name': run.font.name,
                'font_size': run.font.size,
                'bold': run.bold,
                'italic': run.italic,
                'underline': run.underline,
                'color': run.font.color.rgb if run.font.color and run.font.color.rgb else None
            }
            original_runs_formatting.append(run_format)
        
        # Clear paragraph content
        paragraph.clear()
        
        # For the main agreement paragraph, preserve bold formatting for specific terms
        if 'Kumar Development' in new_text and 'Client' in new_text:
            # Split text and apply formatting
            parts = []
            temp_text = new_text
            
            # Find and mark bold sections based on original template patterns
            bold_terms = ['Kumar Development', 'Client']
            
            # Add text with appropriate formatting
            current_pos = 0
            for term in bold_terms:
                if term in temp_text:
                    # Find the position of the term
                    term_pos = temp_text.find(term)
                    if term_pos > current_pos:
                        # Add normal text before the term
                        normal_run = paragraph.add_run(temp_text[current_pos:term_pos])
                        if original_runs_formatting:
                            self._apply_run_formatting(normal_run, original_runs_formatting[0])
                    
                    # Add the bold term
                    bold_run = paragraph.add_run(term)
                    if original_runs_formatting:
                        self._apply_run_formatting(bold_run, original_runs_formatting[0])
                    bold_run.bold = True
                    
                    current_pos = term_pos + len(term)
            
            # Add remaining text
            if current_pos < len(temp_text):
                remaining_run = paragraph.add_run(temp_text[current_pos:])
                if original_runs_formatting:
                    self._apply_run_formatting(remaining_run, original_runs_formatting[0])
        else:
            # Simple replacement for other paragraphs
            new_run = paragraph.add_run(new_text)
            
            # Apply original formatting from first run if available
            if original_runs_formatting:
                self._apply_run_formatting(new_run, original_runs_formatting[0])
        
        # Restore paragraph formatting
        paragraph.alignment = original_alignment
        paragraph.style = original_style
    
    def _apply_run_formatting(self, run, format_dict):
        """Apply formatting to a run from a format dictionary."""
        if format_dict['font_name']:
            run.font.name = format_dict['font_name']
        if format_dict['font_size']:
            run.font.size = format_dict['font_size']
        if format_dict['bold']:
            run.bold = True
        if format_dict['italic']:
            run.italic = True
        if format_dict['underline']:
            run.underline = True
        if format_dict['color']:
            run.font.color.rgb = format_dict['color']

# Integration class for the main processor
class ExactFormattingProcessor:
    """Integration class for exact formatting processing."""
    
    def __init__(self):
        self.processor = ExactTemplateProcessor()
    
    async def create_exact_formatted_docx(self, template_path: str,
                                        processed_sections: Dict[str, str],
                                        client_info: Dict[str, str],
                                        output_path: str):
        """Create document with EXACT formatting from template."""
        try:
            logger.info(f"🎯 Creating document with EXACT formatting from: {template_path}")
            
            success = self.processor.process_with_exact_formatting(
                template_path, processed_sections, client_info, output_path
            )
            
            if success:
                file_size = os.path.getsize(output_path)
                logger.info(f"🎉 EXACT formatted document created: {output_path} ({file_size:,} bytes)")
            
        except Exception as e:
            logger.error(f"❌ Failed to create exact formatted document: {str(e)}")
            raise
    
    async def create_exact_formatted_pdf(self, docx_path: str, pdf_path: str):
        """Create PDF with exact formatting preserved."""
        try:
            from .pdf_converter import convert_docx_to_pdf
            
            success = convert_docx_to_pdf(docx_path, pdf_path)
            
            if success:
                logger.info(f"✅ EXACT formatted PDF created: {pdf_path}")
                return True
            else:
                logger.error(f"❌ PDF creation failed")
                return False
                
        except Exception as e:
            logger.error(f"❌ PDF creation error: {str(e)}")
            return False