#!/usr/bin/env python3
"""
Specialized Python script for Services Agreement processing.
This script provides command-line interface for processing services agreements
with enhanced section identification and AI content generation.
"""

import asyncio
import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.utils.enhanced_document_processor import ServicesAgreementProcessor
from backend.utils.enhanced_section_identifier import LegalSectionIdentifier
from backend.config import settings

def load_config_from_file(config_path: str) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    with open(config_path, 'r') as f:
        return json.load(f)

def create_sample_config(output_path: str):
    """Create a sample configuration file for services agreement processing."""
    sample_config = {
        "client_info": {
            "name": "Acme Corporation",
            "address": "123 Business Street, Suite 100, Business City, ST 12345",
            "contact_person": "John Doe",
            "email": "john.doe@acme.com",
            "phone": "+1 (555) 123-4567",
            "company_type": "Corporation",
            "state_of_incorporation": "Delaware"
        },
        "service_details": {
            "description": "Custom software development and consulting services",
            "scope": "Design, development, testing, and deployment of web applications and mobile applications",
            "deliverables": "Completed software applications with source code, documentation, and training materials",
            "timeline": "6 months from project initiation",
            "milestones": "Phase 1: Requirements and Design (Month 1), Phase 2: Development (Months 2-4), Phase 3: Testing and Deployment (Months 5-6)",
            "acceptance_criteria": "All deliverables must pass client acceptance testing and meet specified requirements"
        },
        "terms": {
            "payment_terms": "Net 30 days from invoice date",
            "total_amount": "$75,000",
            "payment_schedule": "25% upon signing, 50% at milestone completion, 25% upon final delivery",
            "duration": "12 months",
            "renewal_terms": "Automatic renewal for additional 12-month periods unless terminated",
            "termination_clause": "Either party may terminate with 30 days written notice",
            "governing_law": "State of California",
            "dispute_resolution": "Binding arbitration under AAA Commercial Arbitration Rules",
            "intellectual_property": "Client owns all work product; Contractor retains rights to general methodologies",
            "confidentiality": "Both parties agree to maintain confidentiality of proprietary information",
            "limitation_of_liability": "Total liability limited to amount paid under this agreement"
        },
        "processing_options": {
            "generate_pdf": True,
            "use_enhanced_formatting": True,
            "include_validation_report": True,
            "output_directory": "generated_v2"
        }
    }
    
    with open(output_path, 'w') as f:
        json.dump(sample_config, f, indent=2)
    
    print(f"Sample configuration created: {output_path}")
    print("Edit this file with your specific information and run the script again.")

async def analyze_template(template_path: str):
    """Analyze a template to show its structure."""
    print(f"Analyzing template: {template_path}")
    print("=" * 60)
    
    identifier = LegalSectionIdentifier()
    sections = identifier.identify_sections(template_path)
    summary = identifier.get_sections_summary()
    
    print(f"Document Analysis Results:")
    print(f"Total sections identified: {summary['total_sections']}")
    print(f"Sections by type: {summary['sections_by_type']}")
    print()
    
    print("Detailed Section List:")
    print("-" * 40)
    for i, section_info in enumerate(summary['sections'], 1):
        print(f"{i}. {section_info['title']}")
        print(f"   Type: {section_info['type']}")
        print(f"   Paragraphs: {section_info['start']}-{section_info['end']}")
        if section_info['subsections_count'] > 0:
            print(f"   Subsections: {section_info['subsections_count']}")
        print()

async def process_services_agreement(template_path: str, config_path: str, 
                                   output_dir: str = "generated_v2"):
    """Process a services agreement with the given configuration."""
    print(f"Processing Services Agreement")
    print(f"Template: {template_path}")
    print(f"Config: {config_path}")
    print(f"Output: {output_dir}")
    print("=" * 60)
    
    # Load configuration
    try:
        config = load_config_from_file(config_path)
    except FileNotFoundError:
        print(f"Error: Configuration file not found: {config_path}")
        print("Use --create-config to generate a sample configuration file.")
        return
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in configuration file: {e}")
        return
    
    # Extract configuration sections
    client_info = config.get('client_info', {})
    service_details = config.get('service_details', {})
    terms = config.get('terms', {})
    options = config.get('processing_options', {})
    
    # Initialize processor
    try:
        processor = ServicesAgreementProcessor(use_s3=False)  # Use local storage for script
    except Exception as e:
        print(f"Error initializing processor: {e}")
        return
    
    # Validate inputs
    print("Validating configuration...")
    validation_errors = processor.validate_services_agreement_inputs(
        client_info, service_details, terms
    )
    
    if validation_errors:
        print("Configuration validation failed:")
        for error in validation_errors:
            print(f"  - {error}")
        return
    
    print("Configuration validated successfully!")
    print()
    
    # Process the agreement
    try:
        print("Processing document...")
        result = await processor.process_services_agreement(
            template_path,
            client_info,
            service_details,
            terms,
            output_dir
        )
        
        # Display results
        print("Processing completed successfully!")
        print("=" * 60)
        
        summary = processor.get_processing_summary(result)
        
        print(f"Processing ID: {summary['processing_id']}")
        print(f"Status: {summary['status']}")
        print(f"Sections identified: {summary['sections_identified']}")
        print(f"Sections processed: {summary['sections_processed']}")
        print(f"Validation score: {summary['validation_score']}")
        print()
        
        print("Output files generated:")
        for file_type, file_path in result.output_files.items():
            if os.path.exists(file_path):
                print(f"  - {file_type.upper()}: {file_path}")
        print()
        
        print("Document Summary:")
        print("-" * 40)
        print(result.document_summary)
        print()
        
        if result.validation_results.get('recommendations'):
            print("Recommendations:")
            print("-" * 40)
            for rec in result.validation_results['recommendations']:
                print(f"  - {rec}")
            print()
        
        if result.validation_results.get('critical_issues'):
            print("Critical Issues:")
            print("-" * 40)
            for issue in result.validation_results['critical_issues']:
                print(f"  ⚠️  {issue}")
            print()
        
        # Generate processing report
        report_path = os.path.join(output_dir, f"processing_report_{summary['processing_id']}.json")
        with open(report_path, 'w') as f:
            json.dump({
                'summary': summary,
                'validation_results': result.validation_results,
                'processing_metadata': result.processing_metadata,
                'configuration_used': config
            }, f, indent=2)
        
        print(f"Processing report saved: {report_path}")
        
    except Exception as e:
        print(f"Processing failed: {e}")
        return

def main():
    """Main function for command-line interface."""
    parser = argparse.ArgumentParser(
        description="Services Agreement Processor - AI-powered legal document generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a sample configuration file
  python services_agreement_processor.py --create-config config.json
  
  # Analyze a template structure
  python services_agreement_processor.py --analyze template.docx
  
  # Process a services agreement
  python services_agreement_processor.py --template template.docx --config config.json
  
  # Process with custom output directory
  python services_agreement_processor.py --template template.docx --config config.json --output custom_output/
"""
    )
    
    parser.add_argument('--template', '-t', type=str,
                       help='Path to the services agreement template (DOCX file)')
    
    parser.add_argument('--config', '-c', type=str,
                       help='Path to configuration JSON file')
    
    parser.add_argument('--output', '-o', type=str, default='generated_v2',
                       help='Output directory for generated documents (default: generated_v2)')
    
    parser.add_argument('--analyze', '-a', type=str,
                       help='Analyze template structure without processing')
    
    parser.add_argument('--create-config', type=str,
                       help='Create a sample configuration file at the specified path')
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose output')
    
    args = parser.parse_args()
    
    # Configure logging
    if args.verbose:
        import logging
        logging.basicConfig(level=logging.DEBUG)
    
    # Handle different operations
    if args.create_config:
        create_sample_config(args.create_config)
        return
    
    if args.analyze:
        if not os.path.exists(args.analyze):
            print(f"Error: Template file not found: {args.analyze}")
            return
        
        asyncio.run(analyze_template(args.analyze))
        return
    
    # Process services agreement
    if not args.template or not args.config:
        parser.print_help()
        print("\nError: Both --template and --config are required for processing.")
        print("Use --create-config to generate a sample configuration file.")
        return
    
    if not os.path.exists(args.template):
        print(f"Error: Template file not found: {args.template}")
        return
    
    if not os.path.exists(args.config):
        print(f"Error: Configuration file not found: {args.config}")
        print("Use --create-config to generate a sample configuration file.")
        return
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    # Run processing
    asyncio.run(process_services_agreement(args.template, args.config, args.output))

if __name__ == "__main__":
    main()