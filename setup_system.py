#!/usr/bin/env python3
"""
Setup script for the Enhanced Legal Document Processing System.
This script sets up the environment, installs dependencies, and configures the system.
"""

import subprocess
import sys
import os
import json
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version}")
    return True

def install_dependencies():
    """Install required Python packages."""
    print("\n📦 Installing dependencies...")
    
    try:
        # Install backend dependencies
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'backend/requirements.txt'
        ], check=True, capture_output=True, text=True)
        
        print("✅ Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e.stderr}")
        return False

def create_environment_file():
    """Create .env file with required environment variables."""
    env_file = Path('.env')
    
    print("\n🔧 Setting up environment configuration...")
    
    if env_file.exists():
        print("⚠️  .env file already exists. Skipping creation.")
        return True
    
    env_content = """# Enhanced Legal Document Processing System Configuration

# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=your_openai_api_key_here

# AWS Configuration (Optional - for S3 storage)
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
S3_BUCKET_NAME=legal-doc-templates
AWS_REGION=us-east-1

# System Configuration
ENVIRONMENT=development
LOG_LEVEL=INFO
"""
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        print("✅ Created .env file")
        print("⚠️  Please edit .env file and add your OpenAI API key")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create .env file: {str(e)}")
        return False

def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    directories = [
        'generated_v2',
        'generated_v2/templates',
        'generated_v2/processed',
        'generated_v2/reports',
        'backend/logs'
    ]
    
    for directory in directories:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"❌ Failed to create directory {directory}: {str(e)}")
            return False
    
    return True

def create_sample_configuration():
    """Create sample configuration files."""
    print("\n📄 Creating sample configuration...")
    
    # Create sample services agreement config
    sample_config = {
        "client_info": {
            "name": "[CLIENT_NAME]",
            "address": "[CLIENT_ADDRESS]",
            "contact_person": "[CONTACT_PERSON]",
            "email": "[CLIENT_EMAIL]",
            "phone": "[CLIENT_PHONE]"
        },
        "service_details": {
            "description": "[SERVICE_DESCRIPTION]",
            "scope": "[SERVICE_SCOPE]",
            "deliverables": "[DELIVERABLES]",
            "timeline": "[PROJECT_TIMELINE]"
        },
        "terms": {
            "payment_terms": "[PAYMENT_TERMS]",
            "total_amount": "[TOTAL_AMOUNT]",
            "duration": "[CONTRACT_DURATION]",
            "termination_clause": "[TERMINATION_TERMS]",
            "governing_law": "[GOVERNING_LAW]"
        },
        "processing_options": {
            "generate_pdf": True,
            "use_enhanced_formatting": True,
            "include_validation_report": True,
            "output_directory": "generated_v2"
        }
    }
    
    try:
        config_path = Path('sample_services_agreement_config.json')
        with open(config_path, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        print(f"✅ Created sample configuration: {config_path}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create sample configuration: {str(e)}")
        return False

def test_system():
    """Run basic system tests."""
    print("\n🧪 Running system tests...")
    
    try:
        # Test imports
        sys.path.append('backend')
        
        from utils.enhanced_section_identifier import LegalSectionIdentifier
        from utils.enhanced_document_processor import EnhancedDocumentProcessor
        
        print("✅ Core modules import successfully")
        
        # Test section identifier
        identifier = LegalSectionIdentifier()
        print("✅ Section identifier initialized")
        
        # Test document processor (without S3)
        processor = EnhancedDocumentProcessor(use_s3=False)
        print("✅ Document processor initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ System test failed: {str(e)}")
        return False

def show_usage_instructions():
    """Show usage instructions."""
    print("\n" + "=" * 60)
    print("🎉 SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    
    print("""
📚 USAGE INSTRUCTIONS:

1. Configure your environment:
   - Edit .env file and add your OpenAI API key
   - Optionally add AWS credentials for S3 storage

2. Run the enhanced backend server:
   cd backend
   python enhanced_main.py

3. Process documents using the command-line script:
   python services_agreement_processor.py --help

4. Example usage:
   # Create a configuration file
   python services_agreement_processor.py --create-config my_config.json
   
   # Edit my_config.json with your information
   
   # Process a services agreement
   python services_agreement_processor.py --template template.docx --config my_config.json

5. API endpoints (when backend is running):
   - Health check: http://localhost:8000/health
   - Upload template: POST http://localhost:8000/templates/upload
   - Process document: POST http://localhost:8000/documents/process
   - Services agreement: POST http://localhost:8000/documents/services-agreement

6. Run tests:
   python run_tests.py

📁 OUTPUT LOCATIONS:
   - Generated documents: generated_v2/
   - Templates: generated_v2/templates/
   - Processing reports: generated_v2/reports/

⚠️  IMPORTANT:
   - Make sure to add your OpenAI API key to .env file
   - For S3 storage, configure AWS credentials
   - PDF generation requires LibreOffice or Microsoft Word installed
""")

def main():
    """Main setup function."""
    print("🚀 Enhanced Legal Document Processing System")
    print("   Setup Script v2.0")
    print("=" * 60)
    
    steps = [
        ("Checking Python version", check_python_version),
        ("Installing dependencies", install_dependencies),
        ("Creating environment file", create_environment_file),
        ("Creating directories", create_directories),
        ("Creating sample configuration", create_sample_configuration),
        ("Testing system", test_system)
    ]
    
    for step_name, step_func in steps:
        print(f"\n🔧 {step_name}...")
        if not step_func():
            print(f"❌ Setup failed at: {step_name}")
            return 1
    
    show_usage_instructions()
    return 0

if __name__ == "__main__":
    sys.exit(main())