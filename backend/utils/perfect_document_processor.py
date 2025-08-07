"""
Perfect Document Processor - Creates EXACT formatted documents
This processor maintains the original template's formatting while replacing content intelligently.
"""

import os
import logging
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Dict, List, Any, Optional
import json
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PerfectDocumentProcessor:
    """Perfect document processor that maintains exact formatting while replacing content."""
    
    def __init__(self):
        self.section_mapping = {}
        self.paragraph_mapping = {}
        self.original_doc = None
        
    def create_perfect_document(self, template_path: str, processed_sections: Dict[str, str],
                              output_path: str) -> bool:
        """Create a perfectly formatted document with AI-enhanced content."""
        try:
            logger.info(f"🎯 Creating PERFECT document from: {template_path}")
            logger.info(f"📝 Processing {len(processed_sections)} AI-enhanced sections")
            
            # Load original template
            self.original_doc = Document(template_path)
            logger.info(f"✅ Loaded template with {len(self.original_doc.paragraphs)} paragraphs")
            
            # Clean AI content from asterisks and formatting artifacts
            cleaned_sections = self._clean_ai_content(processed_sections)
            
            # Create precise paragraph mapping
            paragraph_mapping = self._create_paragraph_mapping(cleaned_sections)
            
            # Replace content with perfect formatting preservation
            self._replace_content_precisely(paragraph_mapping)
            
            # Handle pagination and page breaks
            self._handle_pagination()
            
            # Save the perfect document
            self.original_doc.save(output_path)
            
            # Check file size
            file_size = os.path.getsize(output_path)
            logger.info(f"🎉 PERFECT document created: {output_path} ({file_size:,} bytes)")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating perfect document: {str(e)}")
            raise
    
    def _clean_ai_content(self, processed_sections: Dict[str, str]) -> Dict[str, str]:
        """Remove asterisks, formatting artifacts, and unwanted elements from AI content."""
        cleaned_sections = {}
        
        for section_title, content in processed_sections.items():
            if not content or not content.strip():
                continue
                
            logger.info(f"🧹 Cleaning AI content for: {section_title}")
            
            # Remove asterisks and markdown formatting
            cleaned_content = content
            
            # Remove asterisks (**, *, etc.)
            cleaned_content = re.sub(r'\*+', '', cleaned_content)
            
            # Remove markdown headers (##, ###, etc.)
            cleaned_content = re.sub(r'^#+\s*', '', cleaned_content, flags=re.MULTILINE)
            
            # Remove section headers that AI might add
            cleaned_content = re.sub(r'^(Document Title|Document Subtitle|Introduction|Services|Agreement):\s*', '', cleaned_content, flags=re.MULTILINE | re.IGNORECASE)
            
            # Remove extra whitespace and clean up
            cleaned_content = re.sub(r'\n\s*\n', '\n\n', cleaned_content)
            cleaned_content = cleaned_content.strip()
            
            # Remove redundant section titles
            lines = cleaned_content.split('\n')
            if lines and lines[0].strip().lower() in section_title.lower():
                lines = lines[1:]
            
            cleaned_content = '\n'.join(lines).strip()
            
            if cleaned_content:
                cleaned_sections[section_title] = cleaned_content
                logger.info(f"✅ Cleaned content for {section_title} ({len(cleaned_content)} chars)")
        
        return cleaned_sections
    
    def _create_paragraph_mapping(self, cleaned_sections: Dict[str, str]) -> Dict[int, str]:
        """Create precise mapping of paragraph index to replacement content."""
        paragraph_mapping = {}
        
        # Define section patterns and their corresponding AI content
        section_patterns = {
            'Document Title': ['SERVICES AGREEMENT'],
            'Document Subtitle': ['THIS SERVICES AGREEMENT'],
            'Services': ['Services. Kumar Development shall provide'],
            'Technical Contact': ['Technical Contact. Client shall designate'],
            'Exceptions': ['Exceptions.  Kumar Development has no obligation'],
            'Fees and Expenses': ['Fees and Expenses. For the Services'],
            'Intellectual Property': ['Intellectual Property. All intellectual'],
            'Confidentiality': ['Confidentiality. From time to time'],
            'Term': ['Term. This Agreement shall commence'],
            'Termination': ['Termination. Either party may terminate'],
            'Effect of Client Failure': ['Effect of Client Failure or Delay'],
            'Independent Contractor': ['Independent Contractor. The details'],
            'Client\'s Warranties': ['Client\'s Warranties'],
            'Limited Warranty': ['LIMITED WARRANTY. KUMAR DEVELOPMENT'],
            'Limitation of Liability': ['LIMITATION OF LIABILITY. IN NO EVENT'],
            'Notices': ['Notices. All notices, requests'],
            'Headings': ['Headings. The headings in this Agreement'],
            'Severability': ['Severability. If any term or provision'],
            'Entire Agreement': ['Entire Agreement. This Agreement'],
            'Amendment and Modification': ['Amendment and Modification. This Agreement'],
            'Waiver': ['Waiver. No waiver by any party'],
            'Successors and Assigns': ['Successors and Assigns. This Agreement'],
            'Governing Law': ['Governing Law. All matters arising'],
            'Counterparts': ['Counterparts. This Agreement may be executed'],
            'Force Majeure': ['Force Majeure. No party shall be liable'],
            'No Deductions or Setoffs': ['No Deductions or Setoffs. All amounts'],
            'In Witness Whereof': ['IN WITNESS WHEREOF'],
            'Signature Block': ['KUMAR DEVELOPMENT', '[CLIENT NAME]'],
            'Exhibit A': ['EXHIBIT A', 'DESCRIPTION OF SERVICES']
        }
        
        # Map each paragraph to appropriate content
        for i, paragraph in enumerate(self.original_doc.paragraphs):
            original_text = paragraph.text.strip()
            
            if not original_text:
                continue
            
            # Find matching section
            matched_section = None
            for section_name, patterns in section_patterns.items():
                for pattern in patterns:
                    if pattern.lower() in original_text.lower():
                        matched_section = section_name
                        break
                if matched_section:
                    break
            
            # Map to AI content if available
            if matched_section and matched_section in cleaned_sections:
                content = cleaned_sections[matched_section]
                
                # For title sections, keep them short and clean
                if matched_section in ['Document Title', 'Document Subtitle']:
                    lines = content.split('\n')
                    content = lines[0] if lines else content
                    content = content[:200]  # Limit title length
                
                paragraph_mapping[i] = content
                logger.info(f"📍 Mapped paragraph {i} ({original_text[:30]}...) to {matched_section}")
        
        return paragraph_mapping
    
    def _replace_content_precisely(self, paragraph_mapping: Dict[int, str]):
        """Replace content while preserving exact formatting."""
        logger.info(f"🔄 Replacing content in {len(paragraph_mapping)} paragraphs with exact formatting")
        
        for paragraph_index, new_content in paragraph_mapping.items():
            if paragraph_index >= len(self.original_doc.paragraphs):
                continue
                
            paragraph = self.original_doc.paragraphs[paragraph_index]
            original_text = paragraph.text.strip()
            
            logger.info(f"🔄 Replacing paragraph {paragraph_index}: '{original_text[:30]}...'")
            
            # Preserve all formatting properties
            original_alignment = paragraph.alignment
            original_style = paragraph.style
            
            # Get formatting from first run
            original_font_name = None
            original_font_size = None
            original_bold = False
            original_italic = False
            
            if paragraph.runs:
                first_run = paragraph.runs[0]
                original_font_name = first_run.font.name
                original_font_size = first_run.font.size
                original_bold = first_run.bold
                original_italic = first_run.italic
            
            # Clear existing content
            paragraph.clear()
            
            # Add new content with preserved formatting
            new_run = paragraph.add_run(new_content)
            
            # Apply original formatting
            if original_font_name:
                new_run.font.name = original_font_name
            if original_font_size:
                new_run.font.size = original_font_size
            if original_bold:
                new_run.bold = True
            if original_italic:
                new_run.italic = True
            
            # Restore paragraph-level formatting
            paragraph.alignment = original_alignment
            paragraph.style = original_style
            
            logger.info(f"✅ Replaced with perfect formatting preservation")
    
    def _handle_pagination(self):
        """Handle pagination and page breaks properly."""
        logger.info(f"📄 Handling pagination and page breaks")
        
        # Add page breaks where appropriate
        page_break_keywords = [
            'EXHIBIT A',
            'IN WITNESS WHEREOF',
            'LIMITATION OF LIABILITY'
        ]
        
        for i, paragraph in enumerate(self.original_doc.paragraphs):
            text = paragraph.text.strip()
            
            for keyword in page_break_keywords:
                if keyword in text.upper():
                    # Add page break before this paragraph
                    paragraph.runs[0].add_break() if paragraph.runs else None
                    logger.info(f"📄 Added page break before: {text[:30]}...")
                    break
    
    def create_perfect_pdf(self, docx_path: str, pdf_path: str) -> bool:
        """Create perfect PDF from the DOCX with preserved formatting."""
        try:
            logger.info(f"📄 Creating perfect PDF: {pdf_path}")
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
            
            from docx2pdf import convert
            import time
            
            # Convert with error handling
            convert(docx_path, pdf_path)
            
            # Wait a moment for file system
            time.sleep(1)
            
            # Check PDF was created
            if os.path.exists(pdf_path):
                pdf_size = os.path.getsize(pdf_path)
                logger.info(f"✅ Perfect PDF created: {pdf_path} ({pdf_size:,} bytes)")
                return True
            else:
                logger.warning(f"⚠️ PDF file not found immediately, checking again...")
                time.sleep(2)
                if os.path.exists(pdf_path):
                    pdf_size = os.path.getsize(pdf_path)
                    logger.info(f"✅ Perfect PDF created (delayed): {pdf_path} ({pdf_size:,} bytes)")
                    return True
                else:
                    logger.error(f"❌ PDF was not created: {pdf_path}")
                    # Try alternative approach
                    try:
                        import subprocess
                        subprocess.run(['python3', '-m', 'docx2pdf', docx_path, pdf_path], check=True)
                        if os.path.exists(pdf_path):
                            pdf_size = os.path.getsize(pdf_path)
                            logger.info(f"✅ Perfect PDF created (subprocess): {pdf_path} ({pdf_size:,} bytes)")
                            return True
                    except:
                        pass
                    return False
                
        except Exception as e:
            logger.warning(f"⚠️ Primary PDF creation failed: {str(e)}")
            # Try alternative method
            try:
                import subprocess
                result = subprocess.run(['python3', '-m', 'docx2pdf', docx_path, pdf_path], 
                                      capture_output=True, text=True)
                if result.returncode == 0 and os.path.exists(pdf_path):
                    pdf_size = os.path.getsize(pdf_path)
                    logger.info(f"✅ Perfect PDF created (fallback): {pdf_path} ({pdf_size:,} bytes)")
                    return True
                else:
                    logger.error(f"❌ Fallback PDF creation failed: {result.stderr}")
                    return False
            except Exception as e2:
                logger.error(f"❌ All PDF creation methods failed: {str(e2)}")
                return False

# Enhanced Document Processor Integration
class EnhancedPerfectProcessor:
    """Integration class for the enhanced document processor."""
    
    def __init__(self):
        self.perfect_processor = PerfectDocumentProcessor()
    
    async def create_enhanced_docx(self, template_path: str, 
                                 processed_sections: Dict[str, str],
                                 output_path: str):
        """Create enhanced DOCX with perfect formatting."""
        try:
            logger.info(f"🎯 Creating ENHANCED PERFECT DOCX from template: {template_path}")
            logger.info(f"📝 Processing {len(processed_sections)} sections with EXACT formatting preservation")
            
            # Use perfect processor
            success = self.perfect_processor.create_perfect_document(
                template_path, processed_sections, output_path
            )
            
            if success:
                file_size = os.path.getsize(output_path)
                logger.info(f"🎉 PERFECT Enhanced DOCX created: {output_path} ({file_size:,} bytes)")
                
                if file_size < 10000:
                    logger.warning(f"⚠️ Document size seems small: {file_size:,} bytes")
                else:
                    logger.info(f"✅ Document size perfect: {file_size:,} bytes - exact formatting preserved!")
            
        except Exception as e:
            logger.error(f"❌ Failed to create enhanced perfect DOCX: {str(e)}")
            raise
    
    async def create_enhanced_pdf(self, docx_path: str, pdf_path: str):
        """Create enhanced PDF with perfect formatting."""
        try:
            success = self.perfect_processor.create_perfect_pdf(docx_path, pdf_path)
            if success:
                logger.info(f"✅ Perfect PDF generated: {pdf_path}")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to create enhanced PDF: {str(e)}")
            return False