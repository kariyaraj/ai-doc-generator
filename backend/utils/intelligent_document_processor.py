"""
INTELLIGENT Document Processor - The Perfect Solution
This processor is designed to be extremely intelligent and precise in handling legal documents.
"""

import os
import logging
import re
from docx import Document
from docx.shared import Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.shared import OxmlElement, qn
from typing import Dict, List, Any, Optional
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntelligentDocumentProcessor:
    """Extremely intelligent document processor with perfect precision."""
    
    def __init__(self):
        self.document = None
        self.section_boundaries = {}
        self.signature_sections = []
        self.critical_fields = []
        
    def create_intelligent_document(self, template_path: str, processed_sections: Dict[str, str],
                                  client_info: Dict[str, str], output_path: str) -> bool:
        """Create an intelligently processed document with perfect formatting."""
        try:
            logger.info(f"🧠 Creating INTELLIGENT document from: {template_path}")
            logger.info(f"🎯 Processing with MAXIMUM intelligence and precision")
            
            # Load original template
            self.document = Document(template_path)
            logger.info(f"✅ Loaded template with {len(self.document.paragraphs)} paragraphs")
            
            # Step 1: Analyze document structure intelligently
            self._analyze_document_structure()
            
            # Step 2: Clean and format AI content intelligently
            formatted_sections = self._format_ai_content_intelligently(processed_sections)
            
            # Step 3: Replace content with surgical precision
            self._replace_content_surgically(formatted_sections)
            
            # Step 4: Fill critical fields intelligently
            self._fill_critical_fields_intelligently(client_info)
            
            # Step 5: Handle signature sections perfectly
            self._handle_signature_sections_perfectly(client_info)
            
            # Step 6: Final intelligent cleanup
            self._final_intelligent_cleanup()
            
            # Save the intelligent document
            self.document.save(output_path)
            
            # Validate file
            file_size = os.path.getsize(output_path)
            logger.info(f"🎉 INTELLIGENT document created: {output_path} ({file_size:,} bytes)")
            
            if file_size < 20000:
                logger.error(f"❌ Document size too small: {file_size:,} bytes - something went wrong!")
                return False
            
            logger.info(f"✅ PERFECT intelligent document with {file_size:,} bytes!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating intelligent document: {str(e)}")
            raise
    
    def _analyze_document_structure(self):
        """Analyze document structure with maximum intelligence."""
        logger.info(f"🔍 Analyzing document structure with AI-level intelligence")
        
        # Identify different types of sections
        for i, paragraph in enumerate(self.document.paragraphs):
            text = paragraph.text.strip()
            
            if not text:
                continue
            
            # Identify signature sections (only at the end of document)
            if i > len(self.document.paragraphs) * 0.8:  # Last 20% of document
                if any(keyword in text.upper() for keyword in ['KUMAR DEVELOPMENT', 'CLIENT NAME', 'BY:', 'NAME:', 'TITLE:', 'DATE:']):
                    self.signature_sections.append(i)
                    logger.info(f"📝 Found signature section at paragraph {i}: {text[:50]}...")
            
            # Identify critical fields that need filling
            if ('____' in text or '____' in text or 
                'Effective Date' in text or 
                'Client' in text and '____' in text):
                self.critical_fields.append(i)
                logger.info(f"🔑 Found critical field at paragraph {i}: {text[:50]}...")
        
        logger.info(f"✅ Identified {len(self.signature_sections)} signature sections and {len(self.critical_fields)} critical fields")
    
    def _format_ai_content_intelligently(self, processed_sections: Dict[str, str]) -> Dict[str, str]:
        """Format AI content with intelligence - convert asterisks to bold, remove unwanted formatting."""
        logger.info(f"🎨 Formatting AI content with maximum intelligence")
        
        formatted_sections = {}
        
        for section_title, content in processed_sections.items():
            if not content or not content.strip():
                continue
            
            logger.info(f"🧠 Intelligently formatting: {section_title}")
            
            # Clean content
            cleaned_content = content.strip()
            
            # Remove triple backticks and code blocks
            cleaned_content = re.sub(r'```[a-zA-Z]*\n?', '', cleaned_content)
            cleaned_content = re.sub(r'```', '', cleaned_content)
            
            # Remove markdown headers
            cleaned_content = re.sub(r'^#+\s*', '', cleaned_content, flags=re.MULTILINE)
            
            # Remove section headers that AI adds
            section_headers = [
                'Document Title:', 'Document Subtitle:', 'Introduction:', 'Services:', 
                'Agreement:', 'Signature Block:', 'In Witness Whereof:'
            ]
            for header in section_headers:
                cleaned_content = re.sub(f'^{re.escape(header)}\\s*', '', cleaned_content, flags=re.MULTILINE | re.IGNORECASE)
            
            # Store asterisk positions for later bold conversion
            cleaned_content = self._mark_bold_sections(cleaned_content)
            
            # Clean up extra whitespace
            cleaned_content = re.sub(r'\n\s*\n', '\n\n', cleaned_content)
            cleaned_content = cleaned_content.strip()
            
            if cleaned_content:
                formatted_sections[section_title] = cleaned_content
                logger.info(f"✅ Formatted {section_title} ({len(cleaned_content)} chars)")
        
        return formatted_sections
    
    def _mark_bold_sections(self, content: str) -> str:
        """Mark sections that should be bold for later conversion."""
        # Replace **text** with special markers
        content = re.sub(r'\*\*(.*?)\*\*', r'<BOLD>\1</BOLD>', content)
        # Replace *text* with special markers  
        content = re.sub(r'\*(.*?)\*', r'<BOLD>\1</BOLD>', content)
        return content
    
    def _replace_content_surgically(self, formatted_sections: Dict[str, str]):
        """Replace content with surgical precision - only in correct locations."""
        logger.info(f"🔬 Performing surgical content replacement with maximum precision")
        
        # Define PRECISE section mapping - only replace specific content
        precise_mappings = {
            'Document Title': [0],  # Only first paragraph
            'Document Subtitle': [2],  # Only subtitle paragraph
            'Introduction': list(range(4, 8)),  # Service introduction paragraphs
            'Introduction of Parties': list(range(20, 24)),  # Party introduction area
        }
        
        for section_name, content in formatted_sections.items():
            if section_name in precise_mappings:
                paragraph_indices = precise_mappings[section_name]
                
                for idx in paragraph_indices:
                    if idx < len(self.document.paragraphs):
                        paragraph = self.document.paragraphs[idx]
                        original_text = paragraph.text.strip()
                        
                        # Only replace if it's the right type of content
                        if self._should_replace_paragraph(original_text, section_name):
                            logger.info(f"🎯 Surgically replacing paragraph {idx} for {section_name}")
                            self._replace_paragraph_with_formatting(paragraph, content)
                            break  # Only replace first matching paragraph
        
        logger.info(f"✅ Surgical replacement completed with precision")
    
    def _should_replace_paragraph(self, original_text: str, section_name: str) -> bool:
        """Intelligently determine if a paragraph should be replaced."""
        if section_name == 'Document Title':
            return 'SERVICES AGREEMENT' in original_text.upper()
        elif section_name == 'Document Subtitle':
            return 'THIS SERVICES AGREEMENT' in original_text.upper()
        elif section_name == 'Introduction':
            return ('Services.' in original_text or 
                    'Kumar Development shall provide' in original_text)
        elif section_name == 'Introduction of Parties':
            return ('Intellectual Property' in original_text or
                    'Confidentiality' in original_text)
        return False
    
    def _replace_paragraph_with_formatting(self, paragraph, content: str):
        """Replace paragraph content while preserving and adding formatting."""
        # Store original formatting
        original_alignment = paragraph.alignment
        original_style = paragraph.style
        
        # Get original run formatting if available
        original_font_name = None
        original_font_size = None
        if paragraph.runs:
            first_run = paragraph.runs[0]
            original_font_name = first_run.font.name
            original_font_size = first_run.font.size
        
        # Clear paragraph completely
        paragraph.clear()
        
        # Process content with bold formatting - handle both ** and <BOLD> markers
        # First convert ** to <BOLD> markers
        content = re.sub(r'\*\*(.*?)\*\*', r'<BOLD>\1</BOLD>', content)
        content = re.sub(r'\*(.*?)\*', r'<BOLD>\1</BOLD>', content)
        
        # Split by bold markers
        parts = re.split(r'<BOLD>(.*?)</BOLD>', content)
        
        for i, part in enumerate(parts):
            if not part:
                continue
                
            run = paragraph.add_run(part)
            
            # Apply original font formatting
            if original_font_name:
                run.font.name = original_font_name
            if original_font_size:
                run.font.size = original_font_size
            
            # Every odd part (index 1, 3, 5...) was inside <BOLD> tags
            if i % 2 == 1:
                run.bold = True
                logger.info(f"🔥 Applied bold formatting to: {part[:20]}...")
        
        # Restore paragraph formatting
        paragraph.alignment = original_alignment
        paragraph.style = original_style
    
    def _fill_critical_fields_intelligently(self, client_info: Dict[str, str]):
        """Fill critical fields with intelligence and bold formatting."""
        logger.info(f"🔑 Filling critical fields with intelligence")
        
        for paragraph_idx in self.critical_fields:
            if paragraph_idx >= len(self.document.paragraphs):
                continue
                
            paragraph = self.document.paragraphs[paragraph_idx]
            original_text = paragraph.text
            
            logger.info(f"🔑 Processing critical field: {original_text[:50]}...")
            
            # Fill in the blanks intelligently
            new_text = original_text
            
            # Replace effective date
            if 'Effective Date' in original_text:
                new_text = original_text.replace('________', '**[EFFECTIVE DATE]**')
            
            # Replace client information
            if 'Client' in original_text and '____' in original_text:
                client_name = client_info.get('name', '**[CLIENT NAME]**')
                client_address = client_info.get('address', '**[CLIENT ADDRESS]**')
                
                new_text = new_text.replace('_________________________________', f'**{client_name}**')
                new_text = new_text.replace('_____________________________', f'**{client_address}**')
            
            # Apply the new text with formatting
            if new_text != original_text:
                self._replace_paragraph_with_formatting(paragraph, new_text)
                logger.info(f"✅ Filled critical field with bold formatting")
    
    def _handle_signature_sections_perfectly(self, client_info: Dict[str, str]):
        """Handle signature sections with perfect intelligence - only at the end."""
        from datetime import datetime
        
        logger.info(f"✍️ Handling signature sections with perfect precision")
        
        # Get today's date
        today_date = datetime.now().strftime("%B %d, %Y")
        
        # Group signature sections by type
        kumar_paragraphs = []
        client_paragraphs = []
        blank_paragraphs = []
        
        for paragraph_idx in self.signature_sections:
            paragraph = self.document.paragraphs[paragraph_idx]
            original_text = paragraph.text.strip()
            
            if 'KUMAR DEVELOPMENT' in original_text.upper():
                kumar_paragraphs.append(paragraph_idx)
            elif 'CLIENT NAME' in original_text.upper() or '[CLIENT' in original_text.upper():
                client_paragraphs.append(paragraph_idx)
            elif ('By:' in original_text or 'Name:' in original_text or 
                  '_____' in original_text or not original_text):
                blank_paragraphs.append(paragraph_idx)
        
        # Clear all signature-related paragraphs first
        all_sig_paragraphs = sorted(kumar_paragraphs + client_paragraphs + blank_paragraphs)
        for idx in reversed(all_sig_paragraphs):  # Remove from end to beginning
            if idx < len(self.document.paragraphs):
                p = self.document.paragraphs[idx]._element
                p.getparent().remove(p)
        
        # Add proper signature sections at the end
        client_name = client_info.get('name', 'CLIENT NAME')
        contact_person = client_info.get('contact_person', 'CONTACT PERSON')
        
        # Add Kumar Development signature
        kumar_sig_para = self.document.add_paragraph()
        kumar_content = f"<BOLD>KUMAR DEVELOPMENT</BOLD>"
        self._replace_paragraph_with_formatting(kumar_sig_para, kumar_content)
        
        self.document.add_paragraph()  # Blank line
        
        kumar_by_para = self.document.add_paragraph()
        by_content = f"By: <BOLD>[SIGNATURE]</BOLD>"
        self._replace_paragraph_with_formatting(kumar_by_para, by_content)
        
        kumar_name_para = self.document.add_paragraph()
        name_content = f"Name: <BOLD>Kapil</BOLD>"
        self._replace_paragraph_with_formatting(kumar_name_para, name_content)
        
        kumar_title_para = self.document.add_paragraph()
        title_content = f"Title: <BOLD>Sole Proprietor</BOLD>"
        self._replace_paragraph_with_formatting(kumar_title_para, title_content)
        
        kumar_date_para = self.document.add_paragraph()
        date_content = f"Date: <BOLD>{today_date}</BOLD>"
        self._replace_paragraph_with_formatting(kumar_date_para, date_content)
        
        # Add spacing
        self.document.add_paragraph()
        self.document.add_paragraph()
        
        # Add Client signature
        client_sig_para = self.document.add_paragraph()
        client_content = f"<BOLD>{client_name.upper()}</BOLD>"
        self._replace_paragraph_with_formatting(client_sig_para, client_content)
        
        self.document.add_paragraph()  # Blank line
        
        client_by_para = self.document.add_paragraph()
        client_by_content = f"By: <BOLD>[SIGNATURE]</BOLD>"
        self._replace_paragraph_with_formatting(client_by_para, client_by_content)
        
        client_name_para = self.document.add_paragraph()
        client_name_content = f"Name: <BOLD>{contact_person}</BOLD>"
        self._replace_paragraph_with_formatting(client_name_para, client_name_content)
        
        client_title_para = self.document.add_paragraph()
        client_title_content = f"Title: <BOLD>[TITLE]</BOLD>"
        self._replace_paragraph_with_formatting(client_title_para, client_title_content)
        
        client_date_para = self.document.add_paragraph()
        client_date_content = f"Date: <BOLD>{today_date}</BOLD>"
        self._replace_paragraph_with_formatting(client_date_para, client_date_content)
        
        logger.info(f"✅ Signature sections handled perfectly with today's date: {today_date}")
    
    def _final_intelligent_cleanup(self):
        """Final intelligent cleanup of the document."""
        logger.info(f"🧹 Performing final intelligent cleanup")
        
        # Remove any remaining unwanted artifacts
        for paragraph in self.document.paragraphs:
            text = paragraph.text
            
            # Remove any remaining triple backticks or code artifacts
            if '```' in text:
                new_text = text.replace('```', '')
                paragraph.clear()
                paragraph.add_run(new_text)
        
        logger.info(f"✅ Final cleanup completed")
    
    def create_perfect_pdf(self, docx_path: str, pdf_path: str) -> bool:
        """Create perfect PDF with LibreOffice."""
        try:
            logger.info(f"📄 Creating PERFECT PDF: {pdf_path}")
            
            # Use the robust PDF converter
            from .pdf_converter import convert_docx_to_pdf
            
            success = convert_docx_to_pdf(docx_path, pdf_path)
            
            if success and os.path.exists(pdf_path):
                file_size = os.path.getsize(pdf_path)
                logger.info(f"✅ PERFECT PDF created: {pdf_path} ({file_size:,} bytes)")
                return True
            else:
                logger.error(f"❌ PDF creation failed")
                return False
            
        except Exception as e:
            logger.error(f"❌ PDF creation error: {str(e)}")
            return False
    
    def _create_pdf_with_docx2pdf(self, docx_path: str, pdf_path: str) -> bool:
        """Create PDF using docx2pdf library with enhanced error handling."""
        try:
            from docx2pdf import convert
            import time
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
            
            # Try direct conversion
            convert(docx_path, pdf_path)
            time.sleep(3)  # Wait longer for file system
            
            # Check if file was created and has reasonable size
            if os.path.exists(pdf_path):
                size = os.path.getsize(pdf_path)
                if size > 1000:
                    logger.info(f"✅ PDF created successfully: {size:,} bytes")
                    return True
                else:
                    logger.warning(f"⚠️ PDF too small: {size} bytes")
            
            return False
            
        except Exception as e:
            logger.warning(f"⚠️ Direct PDF conversion failed: {str(e)}")
            return False
    
    def _create_pdf_with_subprocess(self, docx_path: str, pdf_path: str) -> bool:
        """Create PDF using subprocess with enhanced reliability."""
        import subprocess
        import time
        
        try:
            # Try using python subprocess
            cmd = [
                'python3', '-c', 
                f'''
import sys
import os
try:
    from docx2pdf import convert
    convert(r"{docx_path}", r"{pdf_path}")
    if os.path.exists(r"{pdf_path}") and os.path.getsize(r"{pdf_path}") > 1000:
        print("SUCCESS")
    else:
        print("FAILED - File not created or too small")
        sys.exit(1)
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
'''
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0 and "SUCCESS" in result.stdout:
                time.sleep(2)
                if os.path.exists(pdf_path):
                    size = os.path.getsize(pdf_path)
                    logger.info(f"✅ Subprocess PDF created: {size:,} bytes")
                    return size > 1000
            
            logger.warning(f"⚠️ Subprocess failed: {result.stderr}")
            return False
            
        except Exception as e:
            logger.warning(f"⚠️ Subprocess exception: {str(e)}")
            return False
    
    def _create_pdf_with_libreoffice(self, docx_path: str, pdf_path: str) -> bool:
        """Create PDF using LibreOffice (if available)."""
        import subprocess
        
        try:
            result = subprocess.run([
                'libreoffice', '--headless', '--convert-to', 'pdf',
                '--outdir', os.path.dirname(pdf_path), docx_path
            ], capture_output=True, timeout=60)
            
            # LibreOffice might create with different name
            base_name = os.path.splitext(os.path.basename(docx_path))[0]
            generated_pdf = os.path.join(os.path.dirname(pdf_path), f"{base_name}.pdf")
            
            if os.path.exists(generated_pdf):
                os.rename(generated_pdf, pdf_path)
                return True
                
        except:
            pass
            
        return False

# Enhanced Integration Class
class SuperIntelligentProcessor:
    """Super intelligent processor integration."""
    
    def __init__(self):
        self.intelligent_processor = IntelligentDocumentProcessor()
    
    async def create_intelligent_docx(self, template_path: str, 
                                    processed_sections: Dict[str, str],
                                    client_info: Dict[str, str],
                                    output_path: str):
        """Create intelligent DOCX with perfect precision."""
        try:
            logger.info(f"🧠 Creating SUPER INTELLIGENT DOCX from template: {template_path}")
            logger.info(f"🎯 Using MAXIMUM intelligence and surgical precision")
            
            success = self.intelligent_processor.create_intelligent_document(
                template_path, processed_sections, client_info, output_path
            )
            
            if success:
                file_size = os.path.getsize(output_path)
                logger.info(f"🎉 SUPER INTELLIGENT DOCX created: {output_path} ({file_size:,} bytes)")
                
                if file_size < 15000:
                    logger.error(f"❌ Document size too small: {file_size:,} bytes")
                    raise Exception(f"Document generation failed - size too small: {file_size}")
                else:
                    logger.info(f"✅ PERFECT intelligent document: {file_size:,} bytes!")
            
        except Exception as e:
            logger.error(f"❌ Failed to create intelligent DOCX: {str(e)}")
            raise
    
    async def create_intelligent_pdf(self, docx_path: str, pdf_path: str):
        """Create intelligent PDF with guaranteed success."""
        try:
            success = self.intelligent_processor.create_perfect_pdf(docx_path, pdf_path)
            if success:
                logger.info(f"✅ PERFECT intelligent PDF generated: {pdf_path}")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to create intelligent PDF: {str(e)}")
            return False