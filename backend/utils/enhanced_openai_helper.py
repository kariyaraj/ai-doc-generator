"""
Enhanced OpenAI integration for legal document processing.
Provides section-by-section processing with specific formatting requirements.
"""

import openai
import json
import asyncio
from typing import Dict, List, Optional, Any
import logging
from dataclasses import asdict

from config import settings
from .enhanced_section_identifier import DocumentSection

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set the API key globally for the openai SDK
openai.api_key = settings.OPENAI_API_KEY

class EnhancedOpenAIProcessor:
    """Enhanced OpenAI processor for legal document sections."""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def process_document_sections(self, sections: List[DocumentSection], 
                                      context_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Process all document sections through OpenAI with section-specific prompts.
        
        Args:
            sections: List of DocumentSection objects
            context_data: Document context and user input data
            
        Returns:
            Dictionary mapping section titles to processed content
        """
        logger.info(f"Processing {len(sections)} sections through OpenAI")
        
        processed_sections = {}
        
        # Process sections in order, maintaining context
        for section in sections:
            try:
                processed_content = await self._process_single_section(
                    section, context_data, processed_sections
                )
                processed_sections[section.title] = processed_content
                logger.info(f"Processed section: {section.title}")
            except Exception as e:
                logger.error(f"Error processing section {section.title}: {str(e)}")
                # Keep original content if processing fails
                processed_sections[section.title] = section.content
        
        return processed_sections
    
    async def _process_single_section(self, section: DocumentSection, 
                                    context_data: Dict[str, Any],
                                    previous_sections: Dict[str, str]) -> str:
        """Process a single section through OpenAI."""
        
        # Get section-specific prompt
        prompt = self._get_section_prompt(section, context_data, previous_sections)
        
        try:
            logger.info(f"🤖 Sending section '{section.title}' to OpenAI (gpt-4o-mini)")
            logger.info(f"📝 Section type: {section.section_type}, Content length: {len(section.content)}")
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self._get_system_prompt(section.section_type)},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            logger.info(f"✅ OpenAI response received for '{section.title}' - Tokens: {response.usage.total_tokens if response.usage else 'N/A'}")
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI API error for section {section.title}: {str(e)}")
            raise
    
    def _get_system_prompt(self, section_type: str) -> str:
        """Get section-specific system prompt."""
        
        base_prompt = """You are a professional legal document assistant specializing in creating high-quality, legally sound content for service agreements. Your responses should be:

1. Professional and formal in tone
2. Legally appropriate and comprehensive
3. Clear and unambiguous
4. Properly formatted for legal documents
5. Consistent with standard legal practices

Always maintain the structure and formatting appropriate for legal documents."""

        section_specific_prompts = {
            'title': base_prompt + "\n\nFocus on creating clear, professional document titles that accurately reflect the nature of the agreement.",
            
            'introduction': base_prompt + "\n\nCreate comprehensive introductory clauses that properly identify the parties, effective date, and purpose of the agreement. Include all necessary legal formalities.",
            
            'parties': base_prompt + "\n\nCraft detailed party identification sections that clearly define each party's legal status, address, and role in the agreement.",
            
            'recitals': base_prompt + "\n\nDevelop meaningful recital clauses (WHEREAS clauses) that provide context and background for the agreement. Each recital should advance the legal narrative.",
            
            'section': base_prompt + "\n\nCreate substantial, legally complete sections with clear obligations, rights, and procedures. Ensure all terms are definitive and enforceable.",
            
            'subsection': base_prompt + "\n\nDevelop detailed subsection content that supports and elaborates on the main section requirements.",
            
            'witness_clause': base_prompt + "\n\nCreate standard witness clauses that properly conclude the agreement terms and transition to signature blocks.",
            
            'signature_block': base_prompt + "\n\nFormat professional signature blocks with appropriate spaces for signatures, printed names, titles, and dates."
        }
        
        return section_specific_prompts.get(section_type, base_prompt)
    
    def _get_section_prompt(self, section: DocumentSection, context_data: Dict[str, Any], 
                           previous_sections: Dict[str, str]) -> str:
        """Generate section-specific processing prompt."""
        
        base_context = f"""
Document Context:
- Document Type: Service Agreement
- Section Type: {section.section_type}
- Section Title: {section.title}
- Original Content: {section.content}

User Context Data:
{json.dumps(context_data, indent=2)}
"""

        section_specific_instructions = {
            'title': """
Create a professional, clear title for this service agreement. Consider the nature of services and parties involved.

Requirements:
- Must be concise and descriptive
- Should reflect the type of services being provided
- Use standard legal document formatting
- Do not include party names in the title

Return only the title text, no additional formatting or explanation.
""",

            'introduction': """
Create a comprehensive introduction that establishes the agreement between the parties.

Requirements:
- Include placeholders for effective date: [EFFECTIVE_DATE]
- Properly identify both parties with placeholders: [CLIENT_NAME], [CLIENT_ADDRESS], [SERVICE_PROVIDER_NAME], [SERVICE_PROVIDER_ADDRESS]
- Establish the purpose of the agreement
- Use formal legal language
- Include standard legal formalities

Return only the introduction text in proper paragraph format.
""",

            'parties': """
Create a detailed parties section that formally identifies all parties to the agreement.

Requirements:
- Define each party's legal status (corporation, LLC, individual, etc.)
- Include address information using placeholders
- Establish how parties will be referred to throughout the document
- Include any relevant business identifiers
- Use proper legal formatting

Return only the parties section content.
""",

            'recitals': """
Create meaningful WHEREAS clauses that provide background and context for the agreement.

Requirements:
- Start each clause with "WHEREAS"
- Provide logical progression of facts
- Establish the need for the agreement
- Reference relevant capabilities and requirements
- End with "NOW, THEREFORE" transition
- Use proper legal formatting

Return only the recital clauses.
""",

            'section': """
Create a comprehensive main section with proper legal structure.

Requirements:
- Begin with clear section heading
- Include detailed obligations and rights
- Define terms where necessary
- Ensure enforceability
- Use proper subsection formatting if needed
- Include relevant standard clauses for this section type

Return only the section content with proper formatting.
""",

            'subsection': """
Create detailed subsection content that elaborates on the main section.

Requirements:
- Support the main section's objectives
- Provide specific procedures or requirements
- Maintain consistency with overall document tone
- Use clear, unambiguous language
- Include necessary detail for enforceability

Return only the subsection content.
""",

            'witness_clause': """
Create a standard "IN WITNESS WHEREOF" clause that properly concludes the agreement terms.

Requirements:
- Use traditional legal language
- Reference the execution of the agreement
- Include appropriate date references
- Transition smoothly to signature blocks
- Follow standard legal formats

Return only the witness clause text.
""",

            'signature_block': """
Create professional signature blocks for all parties.

Requirements:
- Include signature lines
- Space for printed names
- Title/position lines
- Date lines
- Proper formatting and spacing
- Consider the number of parties involved

Return only the signature block formatting.
"""
        }

        instruction = section_specific_instructions.get(
            section.section_type, 
            "Improve and enhance this section while maintaining its legal purpose and structure."
        )

        # Add context from previous sections if relevant
        context_sections = ""
        if previous_sections:
            context_sections = f"""

Previously Processed Sections (for context):
{json.dumps(previous_sections, indent=2)}
"""

        return base_context + context_sections + instruction

    async def enhance_existing_content(self, content: str, section_type: str, 
                                     enhancement_instructions: str = None) -> str:
        """
        Enhance existing content with specific instructions.
        
        Args:
            content: Original content to enhance
            section_type: Type of section being enhanced
            enhancement_instructions: Specific enhancement instructions
            
        Returns:
            Enhanced content
        """
        default_instruction = f"""
Please enhance the following {section_type} content while maintaining its legal validity and structure.

Original Content:
{content}

Requirements:
- Maintain legal accuracy and validity
- Improve clarity and professional language
- Ensure proper legal formatting
- Keep the same general structure and intent
- Make the language more precise and comprehensive

Return only the enhanced content.
"""

        prompt = enhancement_instructions or default_instruction

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self._get_system_prompt(section_type)},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error enhancing content: {str(e)}")
            return content  # Return original if enhancement fails

    async def validate_legal_compliance(self, processed_sections: Dict[str, str]) -> Dict[str, Any]:
        """
        Validate processed sections for legal compliance and completeness.
        
        Args:
            processed_sections: Dictionary of processed section content
            
        Returns:
            Validation results with recommendations
        """
        
        validation_prompt = f"""
Please review the following processed legal document sections for compliance and completeness.

Processed Sections:
{json.dumps(processed_sections, indent=2)}

Please evaluate:
1. Legal completeness - Are all necessary legal elements present?
2. Consistency - Are terms used consistently throughout?
3. Enforceability - Are obligations clear and enforceable?
4. Standard compliance - Does it follow standard legal document practices?
5. Potential issues - Are there any problematic clauses or omissions?

Return your analysis in JSON format with the following structure:
{{
    "overall_score": "score from 1-10",
    "completeness": {{
        "score": "score from 1-10",
        "issues": ["list of completeness issues"]
    }},
    "consistency": {{
        "score": "score from 1-10", 
        "issues": ["list of consistency issues"]
    }},
    "enforceability": {{
        "score": "score from 1-10",
        "issues": ["list of enforceability issues"]
    }},
    "recommendations": ["list of improvement recommendations"],
    "critical_issues": ["list of critical issues that must be addressed"]
}}
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a legal document compliance expert. Provide thorough, accurate analysis in the requested JSON format."},
                    {"role": "user", "content": validation_prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            result = response.choices[0].message.content.strip()
            return json.loads(result)
            
        except Exception as e:
            logger.error(f"Error in legal compliance validation: {str(e)}")
            return {
                "overall_score": "N/A",
                "error": str(e),
                "recommendations": ["Manual legal review recommended due to validation error"]
            }

    async def generate_document_summary(self, processed_sections: Dict[str, str]) -> str:
        """Generate a summary of the processed document."""
        
        summary_prompt = f"""
Generate a professional summary of this service agreement document.

Document Sections:
{json.dumps(processed_sections, indent=2)}

Create a summary that includes:
1. Document type and purpose
2. Key parties involved
3. Main services or obligations
4. Important terms and conditions
5. Document structure overview

Keep the summary concise but comprehensive (2-3 paragraphs).
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a legal document analyst. Create clear, professional summaries."},
                    {"role": "user", "content": summary_prompt}
                ],
                temperature=0.3,
                max_tokens=800
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating document summary: {str(e)}")
            return "Summary generation failed. Manual review recommended."

# Convenience functions for backward compatibility
async def process_sections_with_ai(sections: List[DocumentSection], 
                                 context_data: Dict[str, Any]) -> Dict[str, str]:
    """Convenience function for processing sections."""
    processor = EnhancedOpenAIProcessor()
    return await processor.process_document_sections(sections, context_data)

async def enhance_content(content: str, section_type: str, 
                         instructions: str = None) -> str:
    """Convenience function for content enhancement."""
    processor = EnhancedOpenAIProcessor()
    return await processor.enhance_existing_content(content, section_type, instructions)

async def validate_document(processed_sections: Dict[str, str]) -> Dict[str, Any]:
    """Convenience function for document validation."""
    processor = EnhancedOpenAIProcessor()
    return await processor.validate_legal_compliance(processed_sections)