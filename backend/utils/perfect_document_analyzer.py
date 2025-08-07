"""
Perfect Document Analyzer - Extracts complete structure from Services Agreement template
This script analyzes the original DOCX to understand every paragraph, section, and formatting detail.
"""

import os
import logging
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Dict, List, Any, Optional
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentStructureAnalyzer:
    """Analyzes the complete structure of the Services Agreement template."""
    
    def __init__(self):
        self.document_structure = {
            'total_paragraphs': 0,
            'sections': [],
            'formatting_details': {},
            'page_breaks': [],
            'styles_used': set(),
            'paragraph_details': []
        }
    
    def analyze_complete_document(self, template_path: str) -> Dict[str, Any]:
        """Extract complete document structure and formatting."""
        try:
            logger.info(f"🔍 Analyzing complete document structure: {template_path}")
            
            doc = Document(template_path)
            self.document_structure['total_paragraphs'] = len(doc.paragraphs)
            
            logger.info(f"📄 Found {len(doc.paragraphs)} paragraphs to analyze")
            
            # Analyze each paragraph in detail
            for i, paragraph in enumerate(doc.paragraphs):
                para_details = self._analyze_paragraph(i, paragraph)
                self.document_structure['paragraph_details'].append(para_details)
                
                # Identify section headers
                if self._is_section_header(paragraph):
                    section_info = self._extract_section_info(i, paragraph)
                    self.document_structure['sections'].append(section_info)
            
            logger.info(f"✅ Identified {len(self.document_structure['sections'])} main sections")
            
            # Analyze styles
            self._analyze_document_styles(doc)
            
            return self.document_structure
            
        except Exception as e:
            logger.error(f"❌ Error analyzing document: {str(e)}")
            raise
    
    def _analyze_paragraph(self, index: int, paragraph) -> Dict[str, Any]:
        """Analyze individual paragraph for complete details."""
        text = paragraph.text.strip()
        
        para_details = {
            'index': index,
            'text': text,
            'text_length': len(text),
            'alignment': paragraph.alignment,
            'style_name': paragraph.style.name if paragraph.style else None,
            'runs_count': len(paragraph.runs),
            'runs_details': [],
            'is_bold': False,
            'is_italic': False,
            'font_size': None,
            'font_name': None,
            'is_empty': len(text) == 0
        }
        
        # Analyze runs for formatting
        for run in paragraph.runs:
            run_details = {
                'text': run.text,
                'bold': run.bold,
                'italic': run.italic,
                'font_size': run.font.size,
                'font_name': run.font.name
            }
            para_details['runs_details'].append(run_details)
            
            # Set paragraph-level formatting from first run
            if run.text.strip() and not para_details['is_bold']:
                para_details['is_bold'] = run.bold or False
                para_details['is_italic'] = run.italic or False
                para_details['font_size'] = run.font.size
                para_details['font_name'] = run.font.name
        
        return para_details
    
    def _is_section_header(self, paragraph) -> bool:
        """Identify if paragraph is a section header."""
        text = paragraph.text.strip()
        
        # Section header patterns
        header_patterns = [
            'SERVICES AGREEMENT',
            'THIS SERVICES AGREEMENT',
            'Services.',
            'Technical Contact.',
            'Exceptions.',
            'Fees and Expenses.',
            'Intellectual Property.',
            'Confidentiality.',
            'Term.',
            'Termination.',
            'Effect of Client Failure',
            'Independent Contractor.',
            'Client\'s Warranties',
            'LIMITED WARRANTY.',
            'LIMITATION OF LIABILITY.',
            'Notices.',
            'Headings.',
            'Severability.',
            'Entire Agreement.',
            'Amendment and Modification.',
            'Waiver.',
            'Successors and Assigns.',
            'Governing Law.',
            'Counterparts.',
            'Force Majeure.',
            'No Deductions or Setoffs.',
            'IN WITNESS WHEREOF',
            'EXHIBIT A'
        ]
        
        # Check if text starts with any header pattern
        for pattern in header_patterns:
            if text.startswith(pattern):
                return True
        
        # Check for numbered sections
        if text and (text[0].isdigit() or text.startswith('(') or text.isupper()):
            return True
            
        return False
    
    def _extract_section_info(self, index: int, paragraph) -> Dict[str, Any]:
        """Extract section information."""
        text = paragraph.text.strip()
        
        section_info = {
            'paragraph_index': index,
            'title': text,
            'type': self._determine_section_type(text),
            'level': self._determine_section_level(text),
            'formatting': {
                'bold': any(run.bold for run in paragraph.runs if run.text.strip()),
                'alignment': paragraph.alignment,
                'style': paragraph.style.name if paragraph.style else None
            }
        }
        
        return section_info
    
    def _determine_section_type(self, text: str) -> str:
        """Determine the type of section."""
        text_lower = text.lower()
        
        if 'services agreement' in text_lower:
            return 'title'
        elif 'this services agreement' in text_lower:
            return 'subtitle'
        elif 'services.' in text_lower:
            return 'section'
        elif 'whereas' in text_lower:
            return 'recital'
        elif 'witness whereof' in text_lower:
            return 'witness_clause'
        elif 'exhibit' in text_lower:
            return 'exhibit'
        elif text.endswith('.'):
            return 'section'
        else:
            return 'paragraph'
    
    def _determine_section_level(self, text: str) -> int:
        """Determine section hierarchy level."""
        if text.isupper() and len(text) > 10:
            return 1  # Main title
        elif text.endswith('.') and text[0].isupper():
            return 2  # Section header
        elif text.startswith('('):
            return 3  # Subsection
        else:
            return 4  # Regular paragraph
    
    def _analyze_document_styles(self, doc):
        """Analyze all styles used in the document."""
        styles_info = {}
        
        for style in doc.styles:
            try:
                styles_info[style.name] = {
                    'type': str(style.type),
                    'base_style': style.base_style.name if hasattr(style, 'base_style') and style.base_style else None
                }
            except Exception:
                # Skip problematic styles
                styles_info[style.name] = {
                    'type': 'unknown',
                    'base_style': None
                }
        
        self.document_structure['styles_used'] = styles_info
    
    def save_analysis(self, output_path: str):
        """Save the complete analysis to a JSON file."""
        try:
            # Convert sets to lists for JSON serialization
            analysis_copy = self.document_structure.copy()
            if 'styles_used' in analysis_copy:
                analysis_copy['styles_used'] = dict(analysis_copy['styles_used'])
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(analysis_copy, f, indent=2, default=str)
            
            logger.info(f"✅ Document analysis saved to: {output_path}")
            
        except Exception as e:
            logger.error(f"❌ Error saving analysis: {str(e)}")
            raise

if __name__ == "__main__":
    # Test the analyzer
    analyzer = DocumentStructureAnalyzer()
    template_path = "../Services Agreement (Kumar Development) TI 06192023.docx"
    
    if os.path.exists(template_path):
        structure = analyzer.analyze_complete_document(template_path)
        analyzer.save_analysis("document_analysis.json")
        
        print(f"\n📊 ANALYSIS SUMMARY:")
        print(f"Total Paragraphs: {structure['total_paragraphs']}")
        print(f"Identified Sections: {len(structure['sections'])}")
        print(f"Styles Used: {len(structure.get('styles_used', {}))}")
        
        print(f"\n📋 SECTIONS FOUND:")
        for i, section in enumerate(structure['sections']):
            print(f"{i+1}. {section['title'][:50]}... (Level {section['level']}, Type: {section['type']})")
    else:
        print(f"❌ Template file not found: {template_path}")