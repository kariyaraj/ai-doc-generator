"""
Enhanced section identification system for legal documents.
Identifies standard legal document sections with improved pattern matching.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from docx import Document
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DocumentSection:
    """Represents a section in a legal document."""
    section_type: str
    title: str
    content: str
    start_paragraph: int
    end_paragraph: int
    subsections: List['DocumentSection'] = None

    def __post_init__(self):
        if self.subsections is None:
            self.subsections = []

class LegalSectionIdentifier:
    """Advanced section identifier for legal documents."""
    
    # Define section patterns and keywords
    SECTION_PATTERNS = {
        'title': {
            'patterns': [
                r'^[A-Z\s]+AGREEMENT\s*$',
                r'^[A-Z\s]+CONTRACT\s*$',
                r'^[A-Z\s]+SERVICES\s+AGREEMENT\s*$'
            ],
            'keywords': ['agreement', 'contract', 'services agreement'],
            'position': 'top'
        },
        'subtitle': {
            'patterns': [
                r'^\([^)]+\)\s*$',
                r'^Between:?\s+.+$',
                r'^This\s+.+agreement.*between.*$'
            ],
            'keywords': ['between', 'parties', 'this agreement'],
            'position': 'after_title'
        },
        'introduction': {
            'patterns': [
                r'^THIS\s+.+AGREEMENT.*$',
                r'^This\s+.+Agreement.*$'
            ],
            'keywords': ['this agreement', 'dated', 'effective date', 'entered into'],
            'position': 'early'
        },
        'parties': {
            'patterns': [
                r'^\d+\.\s*Parties\.?\s*$',
                r'^Parties\.?\s*$',
                r'^PARTIES\.?\s*$'
            ],
            'keywords': ['parties', 'client', 'contractor', 'company'],
            'content_indicators': ['shall be referred to', 'company', 'client']
        },
        'recitals': {
            'patterns': [
                r'^WHEREAS,?\s+.*$',
                r'^Whereas,?\s+.*$',
                r'^RECITALS\.?\s*$'
            ],
            'keywords': ['whereas', 'recitals'],
            'multi_paragraph': True
        },
        'now_therefore': {
            'patterns': [
                r'^NOW,?\s+THEREFORE.*$',
                r'^Now,?\s+therefore.*$'
            ],
            'keywords': ['now therefore', 'now, therefore'],
            'transition': True
        },
        'agreement_body': {
            'patterns': [
                r'^\d+\.\s*.+$',
                r'^[A-Z]+\s*\.\s*.+$'
            ],
            'keywords': ['services', 'obligations', 'terms', 'conditions'],
            'numbered': True
        },
        'witness_clause': {
            'patterns': [
                r'^IN\s+WITNESS\s+WHEREOF.*$',
                r'^In\s+witness\s+whereof.*$'
            ],
            'keywords': ['in witness whereof', 'executed', 'signed'],
            'position': 'end'
        },
        'signature_block': {
            'patterns': [
                r'^By:\s*_+.*$',
                r'^Signature:\s*.*$',
                r'^[A-Z\s]+:?\s*$'
            ],
            'keywords': ['signature', 'by:', 'name:', 'title:', 'date:'],
            'position': 'end'
        }
    }

    def __init__(self):
        self.document = None
        self.paragraphs = []
        self.identified_sections = []

    def identify_sections(self, doc_path: str) -> List[DocumentSection]:
        """
        Identify and extract all sections from a legal document.
        
        Args:
            doc_path: Path to the DOCX document
            
        Returns:
            List of DocumentSection objects
        """
        logger.info(f"Starting section identification for: {doc_path}")
        
        self.document = Document(doc_path)
        self.paragraphs = [para.text.strip() for para in self.document.paragraphs if para.text.strip()]
        self.identified_sections = []
        
        # Identify sections in order
        self._identify_title()
        self._identify_subtitle()
        self._identify_introduction()
        self._identify_parties()
        self._identify_recitals()
        self._identify_now_therefore()
        self._identify_agreement_sections()
        self._identify_witness_clause()
        self._identify_signature_blocks()
        
        logger.info(f"Identified {len(self.identified_sections)} sections")
        return self.identified_sections

    def _identify_title(self):
        """Identify document title."""
        for i, text in enumerate(self.paragraphs[:5]):  # Check first 5 paragraphs
            if self._matches_section_patterns('title', text):
                section = DocumentSection(
                    section_type='title',
                    title='Document Title',
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
                self.identified_sections.append(section)
                logger.info(f"Found title: {text}")
                break

    def _identify_subtitle(self):
        """Identify document subtitle if applicable."""
        title_end = self.identified_sections[0].end_paragraph if self.identified_sections else 0
        
        for i in range(title_end + 1, min(title_end + 3, len(self.paragraphs))):
            text = self.paragraphs[i]
            if self._matches_section_patterns('subtitle', text):
                section = DocumentSection(
                    section_type='subtitle',
                    title='Document Subtitle',
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
                self.identified_sections.append(section)
                logger.info(f"Found subtitle: {text}")
                break

    def _identify_introduction(self):
        """Identify introduction section."""
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('introduction', text):
                # Find the end of introduction (usually ends with definition of parties)
                end_i = self._find_section_end(i, ['parties', 'whereas', 'now therefore'])
                
                content = '\n'.join(self.paragraphs[i:end_i])
                section = DocumentSection(
                    section_type='introduction',
                    title='Introduction',
                    content=content,
                    start_paragraph=i,
                    end_paragraph=end_i - 1
                )
                self.identified_sections.append(section)
                logger.info(f"Found introduction at paragraph {i}")
                break

    def _identify_parties(self):
        """Identify parties section."""
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('parties', text):
                end_i = self._find_section_end(i, ['whereas', 'recitals', 'now therefore'])
                
                content = '\n'.join(self.paragraphs[i:end_i])
                section = DocumentSection(
                    section_type='parties',
                    title='Introduction of Parties',
                    content=content,
                    start_paragraph=i,
                    end_paragraph=end_i - 1
                )
                self.identified_sections.append(section)
                logger.info(f"Found parties section at paragraph {i}")
                break

    def _identify_recitals(self):
        """Identify recitals (WHEREAS clauses)."""
        recital_start = None
        recital_paragraphs = []
        
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('recitals', text):
                if recital_start is None:
                    recital_start = i
                recital_paragraphs.append(text)
            elif recital_start is not None and not text.upper().startswith('WHEREAS'):
                # End of recitals found
                break
        
        if recital_start is not None:
            content = '\n'.join(recital_paragraphs)
            section = DocumentSection(
                section_type='recitals',
                title='Recitals (Whereas Clauses)',
                content=content,
                start_paragraph=recital_start,
                end_paragraph=recital_start + len(recital_paragraphs) - 1
            )
            self.identified_sections.append(section)
            logger.info(f"Found {len(recital_paragraphs)} recital clauses")

    def _identify_now_therefore(self):
        """Identify 'Now Therefore' transition clause."""
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('now_therefore', text):
                section = DocumentSection(
                    section_type='now_therefore',
                    title='Now Therefore',
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
                self.identified_sections.append(section)
                logger.info(f"Found 'Now Therefore' clause at paragraph {i}")
                break

    def _identify_agreement_sections(self):
        """Identify main agreement sections and subsections."""
        agreement_start = self._find_agreement_start()
        if agreement_start == -1:
            return
        
        current_section = None
        current_subsection = None
        
        for i in range(agreement_start, len(self.paragraphs)):
            text = self.paragraphs[i]
            
            # Skip if we've reached signature area
            if self._matches_section_patterns('witness_clause', text) or \
               self._matches_section_patterns('signature_block', text):
                break
            
            # Check if this is a main section (numbered)
            if self._is_main_section(text):
                # Save previous section
                if current_section:
                    self.identified_sections.append(current_section)
                
                current_section = DocumentSection(
                    section_type='section',
                    title=self._extract_section_title(text),
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
                current_subsection = None
            
            # Check if this is a subsection
            elif self._is_subsection(text) and current_section:
                if current_subsection:
                    current_section.subsections.append(current_subsection)
                
                current_subsection = DocumentSection(
                    section_type='subsection',
                    title=self._extract_section_title(text),
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
            
            # Add content to current section/subsection
            else:
                if current_subsection:
                    current_subsection.content += '\n' + text
                    current_subsection.end_paragraph = i
                elif current_section:
                    current_section.content += '\n' + text
                    current_section.end_paragraph = i
        
        # Save last section
        if current_section:
            if current_subsection:
                current_section.subsections.append(current_subsection)
            self.identified_sections.append(current_section)

    def _identify_witness_clause(self):
        """Identify 'In Witness Whereof' clause."""
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('witness_clause', text):
                section = DocumentSection(
                    section_type='witness_clause',
                    title='In Witness Whereof',
                    content=text,
                    start_paragraph=i,
                    end_paragraph=i
                )
                self.identified_sections.append(section)
                logger.info(f"Found witness clause at paragraph {i}")
                break

    def _identify_signature_blocks(self):
        """Identify signature blocks."""
        signature_blocks = []
        current_block = []
        in_signature_area = False
        
        for i, text in enumerate(self.paragraphs):
            if self._matches_section_patterns('signature_block', text) or in_signature_area:
                in_signature_area = True
                current_block.append(text)
                
                # Check if this completes a signature block
                if any(keyword in text.lower() for keyword in ['date:', 'title:']):
                    if current_block:
                        content = '\n'.join(current_block)
                        section = DocumentSection(
                            section_type='signature_block',
                            title='Signature Block',
                            content=content,
                            start_paragraph=i - len(current_block) + 1,
                            end_paragraph=i
                        )
                        signature_blocks.append(section)
                        current_block = []
                        in_signature_area = False
        
        # Add any remaining signature block
        if current_block:
            content = '\n'.join(current_block)
            section = DocumentSection(
                section_type='signature_block',
                title='Signature Block',
                content=content,
                start_paragraph=len(self.paragraphs) - len(current_block),
                end_paragraph=len(self.paragraphs) - 1
            )
            signature_blocks.append(section)
        
        self.identified_sections.extend(signature_blocks)
        logger.info(f"Found {len(signature_blocks)} signature blocks")

    def _matches_section_patterns(self, section_type: str, text: str) -> bool:
        """Check if text matches patterns for a given section type."""
        if section_type not in self.SECTION_PATTERNS:
            return False
        
        patterns = self.SECTION_PATTERNS[section_type]
        
        # Check regex patterns
        for pattern in patterns.get('patterns', []):
            if re.match(pattern, text, re.IGNORECASE):
                return True
        
        # Check keywords
        text_lower = text.lower()
        for keyword in patterns.get('keywords', []):
            if keyword.lower() in text_lower:
                return True
        
        return False

    def _find_section_end(self, start_idx: int, end_indicators: List[str]) -> int:
        """Find the end of a section based on indicators."""
        for i in range(start_idx + 1, len(self.paragraphs)):
            text_lower = self.paragraphs[i].lower()
            for indicator in end_indicators:
                if indicator in text_lower:
                    return i
        return len(self.paragraphs)

    def _find_agreement_start(self) -> int:
        """Find where the main agreement sections start."""
        for i, text in enumerate(self.paragraphs):
            if self._is_main_section(text):
                return i
        return -1

    def _is_main_section(self, text: str) -> bool:
        """Check if text represents a main section header."""
        # Look for numbered sections like "1. Services" or "Article 1"
        patterns = [
            r'^\d+\.\s+[A-Z]',
            r'^Article\s+\d+',
            r'^Section\s+\d+',
            r'^\d+\s+[A-Z]'
        ]
        
        for pattern in patterns:
            if re.match(pattern, text):
                return True
        return False

    def _is_subsection(self, text: str) -> bool:
        """Check if text represents a subsection header."""
        patterns = [
            r'^\d+\.\d+\s+',
            r'^\([a-z]\)\s+',
            r'^\([0-9]+\)\s+',
            r'^[a-z]\.\s+'
        ]
        
        for pattern in patterns:
            if re.match(pattern, text):
                return True
        return False

    def _extract_section_title(self, text: str) -> str:
        """Extract the title from a section header."""
        # Remove numbering and get the main title
        text = re.sub(r'^\d+\.?\s*', '', text)
        text = re.sub(r'^\([a-z0-9]+\)\s*', '', text)
        text = re.sub(r'^[a-z]\.\s*', '', text)
        
        # Take first sentence or up to 50 characters
        sentences = text.split('.')
        title = sentences[0] if sentences else text
        
        return title[:50] + '...' if len(title) > 50 else title

    def get_sections_summary(self) -> Dict:
        """Get a summary of all identified sections."""
        summary = {
            'total_sections': len(self.identified_sections),
            'sections_by_type': {},
            'sections': []
        }
        
        for section in self.identified_sections:
            section_type = section.section_type
            if section_type not in summary['sections_by_type']:
                summary['sections_by_type'][section_type] = 0
            summary['sections_by_type'][section_type] += 1
            
            section_info = {
                'type': section.section_type,
                'title': section.title,
                'start': section.start_paragraph,
                'end': section.end_paragraph,
                'subsections_count': len(section.subsections) if section.subsections else 0
            }
            summary['sections'].append(section_info)
        
        return summary