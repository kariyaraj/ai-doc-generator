"""
Test suite for the services agreement processing script.
"""

import pytest
import tempfile
import json
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

import services_agreement_processor

class TestServicesAgreementScript:
    """Test the services agreement processing script."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_load_config_from_file(self):
        """Test loading configuration from JSON file."""
        config_data = {
            "client_info": {"name": "Test Client"},
            "service_details": {"description": "Test"},
            "terms": {"payment_terms": "Net 30"}
        }
        
        config_path = os.path.join(self.temp_dir, "test_config.json")
        with open(config_path, 'w') as f:
            json.dump(config_data, f)
        
        loaded_config = services_agreement_processor.load_config_from_file(config_path)
        
        assert loaded_config == config_data
        assert loaded_config["client_info"]["name"] == "Test Client"
    
    def test_create_sample_config(self):
        """Test creation of sample configuration file."""
        config_path = os.path.join(self.temp_dir, "sample_config.json")
        
        services_agreement_processor.create_sample_config(config_path)
        
        # Verify file was created
        assert os.path.exists(config_path)
        
        # Verify it's valid JSON
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Verify required sections exist
        assert "client_info" in config
        assert "service_details" in config  
        assert "terms" in config
        assert "processing_options" in config
        
        # Verify required fields in each section
        assert "name" in config["client_info"]
        assert "address" in config["client_info"]
        assert "description" in config["service_details"]
        assert "payment_terms" in config["terms"]
    
    def create_test_docx(self, filename: str) -> str:
        """Create a test DOCX file."""
        from docx import Document
        
        doc = Document()
        doc.add_heading('SERVICES AGREEMENT', 0)
        doc.add_paragraph('This is a test services agreement.')
        doc.add_heading('1. Services', level=1)
        doc.add_paragraph('Service description goes here.')
        
        file_path = os.path.join(self.temp_dir, filename)
        doc.save(file_path)
        return file_path
    
    @patch('services_agreement_processor.LegalSectionIdentifier')
    def test_analyze_template(self, mock_identifier):
        """Test template analysis functionality."""
        # Create test document
        doc_path = self.create_test_docx('test_template.docx')
        
        # Mock section identifier
        mock_sections = [
            Mock(section_type='title', title='SERVICES AGREEMENT'),
            Mock(section_type='section', title='Services')
        ]
        
        mock_summary = {
            'total_sections': 2,
            'sections_by_type': {'title': 1, 'section': 1},
            'sections': [
                {'title': 'SERVICES AGREEMENT', 'type': 'title', 'start': 0, 'end': 0, 'subsections_count': 0},
                {'title': 'Services', 'type': 'section', 'start': 1, 'end': 2, 'subsections_count': 0}
            ]
        }
        
        mock_instance = Mock()
        mock_instance.identify_sections.return_value = mock_sections
        mock_instance.get_sections_summary.return_value = mock_summary
        mock_identifier.return_value = mock_instance
        
        # This would normally print analysis results
        # For testing, we just verify the mocks were called correctly
        import asyncio
        asyncio.run(services_agreement_processor.analyze_template(doc_path))
        
        mock_instance.identify_sections.assert_called_once_with(doc_path)
        mock_instance.get_sections_summary.assert_called_once()
    
    def create_test_config(self) -> str:
        """Create a test configuration file."""
        config_data = {
            "client_info": {
                "name": "Test Corporation",
                "address": "123 Test Street, Test City, TS 12345",
                "contact_person": "John Test",
                "email": "john@test.com",
                "phone": "+1-555-TEST"
            },
            "service_details": {
                "description": "Software development services",
                "scope": "Web application development",
                "deliverables": "Completed web application",
                "timeline": "6 months"
            },
            "terms": {
                "payment_terms": "Net 30 days",
                "duration": "12 months",
                "termination_clause": "30 days notice",
                "governing_law": "State of Test"
            },
            "processing_options": {
                "generate_pdf": True,
                "output_directory": self.temp_dir
            }
        }
        
        config_path = os.path.join(self.temp_dir, "test_config.json")
        with open(config_path, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        return config_path
    
    @patch('services_agreement_processor.ServicesAgreementProcessor')
    def test_process_services_agreement_success(self, mock_processor_class):
        """Test successful services agreement processing."""
        # Create test files
        template_path = self.create_test_docx('template.docx')
        config_path = self.create_test_config()
        
        # Mock processor
        mock_processor = Mock()
        mock_processor.validate_services_agreement_inputs.return_value = []  # No errors
        
        # Mock processing result
        mock_result = Mock()
        mock_result.output_files = {
            'docx': os.path.join(self.temp_dir, 'output.docx'),
            'pdf': os.path.join(self.temp_dir, 'output.pdf')
        }
        mock_result.document_summary = "Test document summary"
        mock_result.validation_results = {
            'recommendations': ['Test recommendation'],
            'critical_issues': []
        }
        mock_result.processing_metadata = {'processing_id': 'test123'}
        
        mock_processor.process_services_agreement = AsyncMock(return_value=mock_result)
        mock_processor.get_processing_summary.return_value = {
            'processing_id': 'test123',
            'status': 'completed',
            'sections_identified': 5,
            'sections_processed': 5,
            'validation_score': '8/10'
        }
        
        mock_processor_class.return_value = mock_processor
        
        # Create mock output files
        for file_path in mock_result.output_files.values():
            Path(file_path).touch()
        
        # Run processing
        import asyncio
        asyncio.run(services_agreement_processor.process_services_agreement(
            template_path, config_path, self.temp_dir
        ))
        
        # Verify processor was called correctly
        mock_processor.validate_services_agreement_inputs.assert_called_once()
        mock_processor.process_services_agreement.assert_called_once()
    
    @patch('services_agreement_processor.ServicesAgreementProcessor')
    def test_process_services_agreement_validation_errors(self, mock_processor_class):
        """Test processing with validation errors."""
        # Create test files
        template_path = self.create_test_docx('template.docx')
        config_path = self.create_test_config()
        
        # Mock processor with validation errors
        mock_processor = Mock()
        mock_processor.validate_services_agreement_inputs.return_value = [
            "Missing required field: client name",
            "Invalid payment terms"
        ]
        
        mock_processor_class.return_value = mock_processor
        
        # Run processing - should exit early due to validation errors
        import asyncio
        asyncio.run(services_agreement_processor.process_services_agreement(
            template_path, config_path, self.temp_dir
        ))
        
        # Verify validation was called but processing was not
        mock_processor.validate_services_agreement_inputs.assert_called_once()
        mock_processor.process_services_agreement.assert_not_called()
    
    def test_missing_config_file(self):
        """Test handling of missing configuration file."""
        template_path = self.create_test_docx('template.docx')
        missing_config_path = os.path.join(self.temp_dir, "missing_config.json")
        
        # Run processing with missing config
        import asyncio
        asyncio.run(services_agreement_processor.process_services_agreement(
            template_path, missing_config_path, self.temp_dir
        ))
        
        # Should handle the missing file gracefully (function should return early)
        # In real usage, this would print an error message
    
    def test_invalid_json_config(self):
        """Test handling of invalid JSON configuration."""
        template_path = self.create_test_docx('template.docx')
        
        # Create invalid JSON file
        invalid_config_path = os.path.join(self.temp_dir, "invalid_config.json")
        with open(invalid_config_path, 'w') as f:
            f.write("{ invalid json }")
        
        # Run processing with invalid config
        import asyncio
        asyncio.run(services_agreement_processor.process_services_agreement(
            template_path, invalid_config_path, self.temp_dir
        ))
        
        # Should handle the invalid JSON gracefully

class TestCommandLineInterface:
    """Test the command-line interface."""
    
    def test_argument_parsing(self):
        """Test command-line argument parsing."""
        # This would test the argparse setup
        # For now, just verify the main structure exists
        assert hasattr(services_agreement_processor, 'main')
        
    def test_help_functionality(self):
        """Test that help can be displayed."""
        # Mock sys.argv to test help
        with patch('sys.argv', ['services_agreement_processor.py', '--help']):
            with pytest.raises(SystemExit):
                services_agreement_processor.main()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])