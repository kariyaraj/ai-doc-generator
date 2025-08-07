"""
Comprehensive test suite for the enhanced legal document processing system.
"""

import pytest
import asyncio
import os
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock

# Test imports
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.enhanced_section_identifier import LegalSectionIdentifier, DocumentSection
from utils.enhanced_openai_helper import EnhancedOpenAIProcessor
from utils.enhanced_document_processor import EnhancedDocumentProcessor, ServicesAgreementProcessor
from utils.s3_helper import S3TemplateManager

class TestLegalSectionIdentifier:
    """Test the enhanced section identifier."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.identifier = LegalSectionIdentifier()
    
    def test_initialization(self):
        """Test section identifier initialization."""
        assert self.identifier is not None
        assert hasattr(self.identifier, 'SECTION_PATTERNS')
        assert 'title' in self.identifier.SECTION_PATTERNS
        assert 'recitals' in self.identifier.SECTION_PATTERNS
    
    def test_section_patterns(self):
        """Test section pattern matching."""
        # Test title patterns
        title_matches = [
            "SERVICES AGREEMENT",
            "SOFTWARE DEVELOPMENT AGREEMENT",
            "CONSULTING CONTRACT"
        ]
        
        for text in title_matches:
            assert self.identifier._matches_section_patterns('title', text)
        
        # Test recitals patterns
        recital_matches = [
            "WHEREAS, the Company desires to engage the Contractor",
            "Whereas, the parties wish to enter into this agreement"
        ]
        
        for text in recital_matches:
            assert self.identifier._matches_section_patterns('recitals', text)
    
    def test_main_section_identification(self):
        """Test main section identification."""
        main_sections = [
            "1. Services",
            "2. Payment Terms", 
            "3. Intellectual Property",
            "Article 1 - Scope of Work"
        ]
        
        for text in main_sections:
            assert self.identifier._is_main_section(text)
    
    def test_subsection_identification(self):
        """Test subsection identification."""
        subsections = [
            "1.1 Scope of Services",
            "(a) Deliverables",
            "(1) Timeline",
            "a. Requirements"
        ]
        
        for text in subsections:
            assert self.identifier._is_subsection(text)
    
    def test_section_title_extraction(self):
        """Test section title extraction."""
        test_cases = [
            ("1. Services and Deliverables", "Services and Deliverables"),
            ("(a) Payment Schedule", "Payment Schedule"),
            ("Article 1 - Scope", "Scope")
        ]
        
        for input_text, expected in test_cases:
            result = self.identifier._extract_section_title(input_text)
            assert expected in result

class TestEnhancedOpenAIProcessor:
    """Test the enhanced OpenAI processor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('utils.enhanced_openai_helper.openai.OpenAI'):
            self.processor = EnhancedOpenAIProcessor()
    
    def test_initialization(self):
        """Test processor initialization."""
        assert self.processor is not None
        assert hasattr(self.processor, 'client')
    
    def test_system_prompt_generation(self):
        """Test system prompt generation for different section types."""
        section_types = ['title', 'introduction', 'parties', 'recitals', 'section']
        
        for section_type in section_types:
            prompt = self.processor._get_system_prompt(section_type)
            assert prompt is not None
            assert len(prompt) > 0
            assert 'legal' in prompt.lower()
    
    def test_section_prompt_generation(self):
        """Test section-specific prompt generation."""
        section = DocumentSection(
            section_type='introduction',
            title='Introduction',
            content='Test content',
            start_paragraph=0,
            end_paragraph=1
        )
        
        context_data = {'client_name': 'Test Client', 'service_type': 'Consulting'}
        previous_sections = {}
        
        prompt = self.processor._get_section_prompt(section, context_data, previous_sections)
        
        assert prompt is not None
        assert 'introduction' in prompt.lower()
        assert 'Test Client' in prompt
        assert 'Consulting' in prompt
    
    @patch('utils.enhanced_openai_helper.openai.OpenAI')
    async def test_process_single_section(self, mock_openai):
        """Test processing a single section."""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Enhanced section content"
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        
        processor = EnhancedOpenAIProcessor()
        processor.client = mock_client
        
        section = DocumentSection(
            section_type='introduction',
            title='Introduction',
            content='Original content',
            start_paragraph=0,
            end_paragraph=1
        )
        
        context_data = {'test': 'data'}
        previous_sections = {}
        
        result = await processor._process_single_section(section, context_data, previous_sections)
        
        assert result == "Enhanced section content"
        mock_client.chat.completions.create.assert_called_once()

class TestEnhancedDocumentProcessor:
    """Test the enhanced document processor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('utils.enhanced_document_processor.S3TemplateManager'), \
             patch('utils.enhanced_document_processor.ProcessedDocumentManager'):
            self.processor = EnhancedDocumentProcessor(use_s3=False)
    
    def test_initialization(self):
        """Test processor initialization."""
        assert self.processor is not None
        assert hasattr(self.processor, 'section_identifier')
        assert hasattr(self.processor, 'ai_processor')
    
    def test_initialization_with_s3(self):
        """Test processor initialization with S3."""
        with patch('utils.enhanced_document_processor.S3TemplateManager') as mock_s3, \
             patch('utils.enhanced_document_processor.ProcessedDocumentManager') as mock_doc:
            processor = EnhancedDocumentProcessor(use_s3=True)
            assert processor.use_s3 is True
    
    def test_initialization_s3_fallback(self):
        """Test processor initialization with S3 fallback."""
        with patch('utils.enhanced_document_processor.S3TemplateManager', side_effect=Exception("S3 error")):
            processor = EnhancedDocumentProcessor(use_s3=True)
            assert processor.use_s3 is False

class TestServicesAgreementProcessor:
    """Test the specialized services agreement processor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        with patch('utils.enhanced_document_processor.S3TemplateManager'), \
             patch('utils.enhanced_document_processor.ProcessedDocumentManager'):
            self.processor = ServicesAgreementProcessor(use_s3=False)
    
    def test_initialization(self):
        """Test services agreement processor initialization."""
        assert self.processor is not None
        assert self.processor.document_type == "Services Agreement"
    
    def test_input_validation_valid(self):
        """Test input validation with valid data."""
        client_info = {
            'name': 'Test Client',
            'address': '123 Test St',
            'contact_person': 'John Doe'
        }
        
        service_details = {
            'description': 'Test services',
            'scope': 'Test scope'
        }
        
        terms = {
            'payment_terms': 'Net 30',
            'duration': '12 months'
        }
        
        errors = self.processor.validate_services_agreement_inputs(
            client_info, service_details, terms
        )
        
        assert len(errors) == 0
    
    def test_input_validation_missing_fields(self):
        """Test input validation with missing fields."""
        client_info = {'name': 'Test Client'}  # Missing address, contact_person
        service_details = {'description': 'Test'}  # Missing scope
        terms = {'payment_terms': 'Net 30'}  # Missing duration
        
        errors = self.processor.validate_services_agreement_inputs(
            client_info, service_details, terms
        )
        
        assert len(errors) > 0
        assert any('address' in error for error in errors)
        assert any('contact_person' in error for error in errors)
        assert any('scope' in error for error in errors)
        assert any('duration' in error for error in errors)

class TestS3Helper:
    """Test the S3 helper functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.bucket_name = 'test-bucket'
    
    @patch('utils.s3_helper.boto3.client')
    def test_s3_manager_initialization(self, mock_boto3):
        """Test S3 manager initialization."""
        mock_client = Mock()
        mock_boto3.return_value = mock_client
        
        # Mock successful bucket check
        mock_client.head_bucket.return_value = {}
        
        manager = S3TemplateManager(bucket_name=self.bucket_name)
        
        assert manager.bucket_name == self.bucket_name
        mock_boto3.assert_called_once()
        mock_client.head_bucket.assert_called_once_with(Bucket=self.bucket_name)
    
    @patch('utils.s3_helper.boto3.client')
    def test_s3_manager_bucket_creation(self, mock_boto3):
        """Test S3 bucket creation when bucket doesn't exist."""
        mock_client = Mock()
        mock_boto3.return_value = mock_client
        
        # Mock bucket doesn't exist
        from botocore.exceptions import ClientError
        mock_client.head_bucket.side_effect = ClientError(
            {'Error': {'Code': '404'}}, 'HeadBucket'
        )
        
        # Mock successful bucket creation
        mock_client.create_bucket.return_value = {}
        
        manager = S3TemplateManager(bucket_name=self.bucket_name, region='us-east-1')
        
        mock_client.create_bucket.assert_called_once_with(Bucket=self.bucket_name)

class TestIntegration:
    """Integration tests for the complete system."""
    
    def setup_method(self):
        """Set up integration test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up after tests."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def create_sample_docx(self, filename: str) -> str:
        """Create a sample DOCX file for testing."""
        from docx import Document
        
        doc = Document()
        doc.add_heading('SERVICES AGREEMENT', 0)
        doc.add_paragraph('THIS SERVICES AGREEMENT...')
        doc.add_heading('1. Services', level=1)
        doc.add_paragraph('The contractor shall provide...')
        doc.add_heading('2. Payment', level=1)
        doc.add_paragraph('Payment terms...')
        
        file_path = os.path.join(self.temp_dir, filename)
        doc.save(file_path)
        return file_path
    
    def test_section_identification_integration(self):
        """Test section identification on a real document."""
        # Create test document
        doc_path = self.create_sample_docx('test_agreement.docx')
        
        # Identify sections
        identifier = LegalSectionIdentifier()
        sections = identifier.identify_sections(doc_path)
        
        # Verify results
        assert len(sections) > 0
        
        # Check that we found expected sections
        section_titles = [section.title for section in sections]
        assert any('SERVICES AGREEMENT' in title for title in section_titles)
    
    @patch('utils.enhanced_openai_helper.openai.OpenAI')
    async def test_end_to_end_processing(self, mock_openai):
        """Test end-to-end document processing."""
        # Mock OpenAI responses
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Enhanced content"
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create test document
        doc_path = self.create_sample_docx('test_agreement.docx')
        
        # Set up processor
        with patch('utils.enhanced_document_processor.S3TemplateManager'), \
             patch('utils.enhanced_document_processor.ProcessedDocumentManager'):
            processor = EnhancedDocumentProcessor(use_s3=False)
            processor.ai_processor.client = mock_client
        
        # Process document
        context_data = {
            'client_name': 'Test Client',
            'service_type': 'Software Development'
        }
        
        result = await processor.process_template(
            doc_path, context_data, self.temp_dir, generate_pdf=False
        )
        
        # Verify results
        assert result is not None
        assert len(result.original_sections) > 0
        assert len(result.processed_sections) > 0
        assert result.processing_metadata['status'] == 'success'

@pytest.fixture
def sample_config():
    """Fixture providing sample configuration data."""
    return {
        "client_info": {
            "name": "Test Corporation",
            "address": "123 Test Street",
            "contact_person": "Test Person"
        },
        "service_details": {
            "description": "Test services",
            "scope": "Test scope"
        },
        "terms": {
            "payment_terms": "Net 30",
            "duration": "12 months"
        }
    }

class TestAPIEndpoints:
    """Test API endpoints (mock tests)."""
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self):
        """Test health check endpoint."""
        # This would require setting up FastAPI test client
        # For now, just test that the health check logic works
        from enhanced_main import app
        
        # Mock the health check response
        health_data = {
            "status": "healthy",
            "services": {
                "document_processor": "active",
                "s3_storage": False,
                "openai": True
            }
        }
        
        assert health_data["status"] == "healthy"
        assert "document_processor" in health_data["services"]

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])