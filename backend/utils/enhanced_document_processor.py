"""
Enhanced document processor that combines section identification, AI processing, and document generation.
This is the main orchestrator for the legal document processing pipeline.
"""

import asyncio
import os
import uuid
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from dataclasses import asdict
import json

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from .enhanced_section_identifier import LegalSectionIdentifier, DocumentSection
from .enhanced_openai_helper import EnhancedOpenAIProcessor
from .s3_helper import S3TemplateManager, ProcessedDocumentManager
from .docx_helper import fill_sections

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessingResult:
    """Container for document processing results."""
    
    def __init__(self):
        self.original_sections: List[DocumentSection] = []
        self.processed_sections: Dict[str, str] = {}
        self.validation_results: Dict[str, Any] = {}
        self.document_summary: str = ""
        self.processing_metadata: Dict[str, Any] = {}
        self.output_files: Dict[str, str] = {}
        self.errors: List[str] = []

class EnhancedDocumentProcessor:
    """Main document processing orchestrator."""
    
    def __init__(self, use_s3: bool = True):
        """
        Initialize the document processor.
        
        Args:
            use_s3: Whether to use S3 for storage (default: True)
        """
        self.section_identifier = LegalSectionIdentifier()
        self.ai_processor = EnhancedOpenAIProcessor()
        self.use_s3 = use_s3
        
        if use_s3:
            try:
                self.s3_manager = S3TemplateManager()
                self.doc_manager = ProcessedDocumentManager()
            except Exception as e:
                logger.warning(f"S3 initialization failed: {str(e)}. Falling back to local storage.")
                self.use_s3 = False
    
    async def process_template(self, template_path: str, context_data: Dict[str, Any],
                             output_dir: str = "generated_v2",
                             generate_pdf: bool = True) -> DocumentProcessingResult:
        """
        Process a legal document template through the complete pipeline.
        
        Args:
            template_path: Path to the template document
            context_data: Context data for document generation
            output_dir: Directory for output files
            generate_pdf: Whether to generate PDF version
            
        Returns:
            DocumentProcessingResult with all processing information
        """
        result = DocumentProcessingResult()
        processing_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Starting document processing for: {template_path}")
            result.processing_metadata = {
                'processing_id': processing_id,
                'template_path': template_path,
                'started_at': str(asyncio.get_event_loop().time()),
                'context_data_keys': list(context_data.keys())
            }
            
            # Step 1: Identify sections
            logger.info("Step 1: Identifying document sections")
            result.original_sections = self.section_identifier.identify_sections(template_path)
            
            if not result.original_sections:
                raise ValueError("No sections identified in the document")
            
            # Step 2: Process sections with AI
            logger.info("Step 2: Processing sections with AI")
            result.processed_sections = await self.ai_processor.process_document_sections(
                result.original_sections, context_data
            )
            
            # Step 3: Validate processed content
            logger.info("Step 3: Validating processed content")
            result.validation_results = await self.ai_processor.validate_legal_compliance(
                result.processed_sections
            )
            
            # Step 4: Generate document summary
            logger.info("Step 4: Generating document summary")
            result.document_summary = await self.ai_processor.generate_document_summary(
                result.processed_sections
            )
            
            # Step 5: Create output documents
            logger.info("Step 5: Creating output documents")
            result.output_files = await self._create_output_documents(
                template_path, result.processed_sections, output_dir, 
                processing_id, generate_pdf
            )
            
            # Step 6: Store results (if using S3)
            if self.use_s3:
                logger.info("Step 6: Storing results in S3")
                await self._store_results_in_s3(result, processing_id)
            
            result.processing_metadata['completed_at'] = str(asyncio.get_event_loop().time())
            result.processing_metadata['status'] = 'success'
            
            logger.info(f"Document processing completed successfully: {processing_id}")
            
        except Exception as e:
            error_msg = f"Document processing failed: {str(e)}"
            logger.error(error_msg)
            result.errors.append(error_msg)
            result.processing_metadata['status'] = 'failed'
            result.processing_metadata['error'] = str(e)
        
        return result
    
    async def _create_output_documents(self, template_path: str, 
                                     processed_sections: Dict[str, str],
                                     output_dir: str, processing_id: str,
                                     generate_pdf: bool) -> Dict[str, str]:
        """Create output documents in various formats."""
        output_files = {}
        
        try:
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate DOCX
            docx_filename = f"processed_document_{processing_id}.docx"
            docx_path = os.path.join(output_dir, docx_filename)
            
            await self._create_enhanced_docx(template_path, processed_sections, docx_path)
            output_files['docx'] = docx_path
            
            # Generate PDF if requested with exact formatting
            if generate_pdf:
                try:
                    from .exact_template_processor import ExactFormattingProcessor
                    
                    pdf_filename = f"processed_document_{processing_id}.pdf"
                    pdf_path = os.path.join(output_dir, pdf_filename)
                    
                    exact_processor = ExactFormattingProcessor()
                    success = await exact_processor.create_exact_formatted_pdf(docx_path, pdf_path)
                    
                    if success:
                        output_files['pdf'] = pdf_path
                        logger.info(f"EXACT formatted PDF generated: {pdf_path}")
                    else:
                        output_files['pdf_error'] = "Exact formatted PDF generation failed"
                    
                except Exception as e:
                    logger.warning(f"Exact formatted PDF generation failed: {str(e)}")
                    output_files['pdf_error'] = str(e)
            
            # Generate JSON report
            json_filename = f"processing_report_{processing_id}.json"
            json_path = os.path.join(output_dir, json_filename)
            output_files['report'] = json_path
            
        except Exception as e:
            logger.error(f"Failed to create output documents: {str(e)}")
            raise
        
        return output_files
    
    async def _create_enhanced_docx(self, template_path: str, 
                                  processed_sections: Dict[str, str],
                                  output_path: str):
        """Create an enhanced DOCX document with EXACT formatting preservation."""
        try:
            # Use the EXACT template from generated_v2/templates
            exact_template_path = "../generated_v2/templates/Services Agreement (Kumar Development) TI 06192023.docx"
            
            # Import and use the exact formatting processor
            from .exact_template_processor import ExactFormattingProcessor
            
            # Get client info from request context if available
            client_info = getattr(self, '_current_client_info', {
                'name': 'Acme Corporation',
                'contact_person': 'John Smith',
                'address': '123 Business Street, Suite 100, Business City, CA 94101'
            })
            
            exact_processor = ExactFormattingProcessor()
            await exact_processor.create_exact_formatted_docx(
                exact_template_path, processed_sections, client_info, output_path
            )
            
        except Exception as e:
            logger.error(f"❌ Failed to create exact formatted DOCX: {str(e)}")
            raise
    
    async def _store_results_in_s3(self, result: DocumentProcessingResult, processing_id: str):
        """Store processing results in S3."""
        try:
            if not self.use_s3:
                return
            
            # Store each output file
            for file_type, file_path in result.output_files.items():
                if os.path.exists(file_path):
                    s3_result = self.doc_manager.save_processed_document(
                        file_path,
                        f"{processing_id}_{file_type}_{os.path.basename(file_path)}",
                        {
                            'processing_id': processing_id,
                            'file_type': file_type,
                            'original_template': result.processing_metadata.get('template_path', ''),
                            'validation_score': str(result.validation_results.get('overall_score', 'N/A'))
                        }
                    )
                    logger.info(f"Stored {file_type} in S3: {s3_result['document_id']}")
        
        except Exception as e:
            logger.warning(f"Failed to store results in S3: {str(e)}")
    
    def upload_template_to_s3(self, template_path: str, template_name: str = None,
                            metadata: Dict[str, str] = None) -> Dict[str, Any]:
        """Upload a template to S3 storage."""
        if not self.use_s3:
            raise ValueError("S3 storage not available")
        
        return self.s3_manager.upload_template(template_path, template_name, metadata)
    
    def list_s3_templates(self) -> List[Dict[str, Any]]:
        """List all templates in S3 storage."""
        if not self.use_s3:
            raise ValueError("S3 storage not available")
        
        return self.s3_manager.list_templates()
    
    def download_template_from_s3(self, template_id: str, download_path: str) -> str:
        """Download a template from S3 storage."""
        if not self.use_s3:
            raise ValueError("S3 storage not available")
        
        return self.s3_manager.download_template(template_id, download_path)
    
    async def process_template_from_s3(self, template_id: str, context_data: Dict[str, Any],
                                     output_dir: str = "generated_v2") -> DocumentProcessingResult:
        """Process a template directly from S3 storage."""
        if not self.use_s3:
            raise ValueError("S3 storage not available")
        
        # Download template temporarily
        temp_path = f"/tmp/template_{template_id}"
        self.download_template_from_s3(template_id, temp_path)
        
        try:
            # Process the template
            result = await self.process_template(temp_path, context_data, output_dir)
            result.processing_metadata['source'] = 's3'
            result.processing_metadata['template_id'] = template_id
            
            return result
        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def get_processing_summary(self, result: DocumentProcessingResult) -> Dict[str, Any]:
        """Get a comprehensive summary of processing results."""
        summary = {
            'processing_id': result.processing_metadata.get('processing_id'),
            'status': result.processing_metadata.get('status'),
            'sections_identified': len(result.original_sections),
            'sections_processed': len(result.processed_sections),
            'validation_score': result.validation_results.get('overall_score', 'N/A'),
            'critical_issues': result.validation_results.get('critical_issues', []),
            'output_files': list(result.output_files.keys()),
            'document_summary': result.document_summary,
            'errors': result.errors,
            'recommendations': result.validation_results.get('recommendations', [])
        }
        
        return summary

class ServicesAgreementProcessor(EnhancedDocumentProcessor):
    """Specialized processor for Services Agreement documents."""
    
    def __init__(self, use_s3: bool = True):
        super().__init__(use_s3)
        self.document_type = "Services Agreement"
    
    async def process_services_agreement(self, template_path: str, 
                                       client_info: Dict[str, str],
                                       service_details: Dict[str, str],
                                       terms: Dict[str, str],
                                       output_dir: str = "generated_v2") -> DocumentProcessingResult:
        """
        Process a services agreement with specialized context data structure.
        
        Args:
            template_path: Path to services agreement template
            client_info: Client information (name, address, contact, etc.)
            service_details: Service description, scope, deliverables
            terms: Terms and conditions (payment, timeline, etc.)
            output_dir: Output directory
            
        Returns:
            DocumentProcessingResult
        """
        
        # Structure context data for services agreement
        context_data = {
            'document_type': 'Services Agreement',
            'client': client_info,
            'services': service_details,
            'terms': terms,
            'generation_date': str(asyncio.get_event_loop().time())
        }
        
        logger.info("Processing Services Agreement with specialized workflow")
        return await self.process_template(template_path, context_data, output_dir)
    
    def validate_services_agreement_inputs(self, client_info: Dict[str, str],
                                         service_details: Dict[str, str],
                                         terms: Dict[str, str]) -> List[str]:
        """Validate inputs specific to services agreements."""
        errors = []
        
        # Required client information
        required_client_fields = ['name', 'address', 'contact_person']
        for field in required_client_fields:
            if not client_info.get(field):
                errors.append(f"Missing required client information: {field}")
        
        # Required service details
        required_service_fields = ['description', 'scope']
        for field in required_service_fields:
            if not service_details.get(field):
                errors.append(f"Missing required service information: {field}")
        
        # Required terms
        required_terms = ['payment_terms', 'duration']
        for field in required_terms:
            if not terms.get(field):
                errors.append(f"Missing required terms: {field}")
        
        return errors

# Convenience functions
async def process_document(template_path: str, context_data: Dict[str, Any],
                         output_dir: str = "generated_v2", use_s3: bool = True) -> DocumentProcessingResult:
    """Convenience function for document processing."""
    processor = EnhancedDocumentProcessor(use_s3)
    return await processor.process_template(template_path, context_data, output_dir)

async def process_services_agreement(template_path: str, client_info: Dict[str, str],
                                   service_details: Dict[str, str], terms: Dict[str, str],
                                   output_dir: str = "generated_v2") -> DocumentProcessingResult:
    """Convenience function for services agreement processing."""
    processor = ServicesAgreementProcessor()
    return await processor.process_services_agreement(
        template_path, client_info, service_details, terms, output_dir
    )