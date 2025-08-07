# Enhanced Legal Document Processing System v2.0

A comprehensive AI-powered legal document processing system that identifies document sections, processes them through ChatGPT API, and generates enhanced legal documents with improved content and formatting.

## 🚀 Features

### Core Capabilities
- **Advanced Section Identification**: Automatically identifies and categorizes legal document sections including:
  - Document Title & Subtitle
  - Introduction & Parties
  - Recitals (Whereas clauses)
  - Main Agreement Sections & Subsections
  - Witness Clauses & Signature Blocks

- **AI-Powered Content Enhancement**: Each section is processed through ChatGPT with section-specific prompts for:
  - Legal language improvement
  - Content completeness
  - Professional formatting
  - Compliance validation

- **Multiple Output Formats**: Generate both DOCX and PDF versions of processed documents

- **Cloud Storage Integration**: AWS S3 integration for template and document storage

- **Specialized Services Agreement Processing**: Dedicated workflow for services agreements with validation

### Technical Features
- **RESTful API**: FastAPI-based backend with comprehensive endpoints
- **Command-Line Interface**: Dedicated script for services agreement processing
- **Comprehensive Testing**: Full test suite with unit and integration tests
- **Async Processing**: Asynchronous document processing for better performance
- **Validation System**: Legal compliance and completeness validation

## 📁 Project Structure

```
enhanced-legal-doc-generator/
├── backend/
│   ├── utils/
│   │   ├── enhanced_section_identifier.py    # Advanced section identification
│   │   ├── enhanced_openai_helper.py          # Enhanced AI processing
│   │   ├── enhanced_document_processor.py     # Main processing orchestrator
│   │   └── s3_helper.py                       # AWS S3 integration
│   ├── tests/                                 # Comprehensive test suite
│   ├── enhanced_main.py                       # Enhanced FastAPI backend
│   └── requirements.txt                       # Python dependencies
├── generated_v2/                              # Enhanced output directory
├── services_agreement_processor.py            # CLI script for services agreements
├── setup_system.py                            # System setup script
├── run_tests.py                               # Test runner
└── README_ENHANCED_V2.md                      # This documentation
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- OpenAI API key
- AWS credentials (optional, for S3 storage)

### Quick Setup
```bash
# Run the automated setup script
python setup_system.py
```

### Manual Setup
1. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   Create a `.env` file:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   AWS_ACCESS_KEY_ID=your_aws_access_key_here  # Optional
   AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here  # Optional
   S3_BUCKET_NAME=legal-doc-templates
   AWS_REGION=us-east-1
   ```

3. **Create directories**:
   ```bash
   mkdir -p generated_v2/{templates,processed,reports}
   ```

## 🚀 Usage

### 1. Command-Line Processing (Recommended for Services Agreements)

#### Create Configuration
```bash
python services_agreement_processor.py --create-config my_config.json
```

#### Edit Configuration
Edit `my_config.json` with your specific information:
```json
{
  "client_info": {
    "name": "Acme Corporation",
    "address": "123 Business St, City, State 12345",
    "contact_person": "John Doe",
    "email": "john@acme.com",
    "phone": "+1-555-0123"
  },
  "service_details": {
    "description": "Software development services",
    "scope": "Web application development and maintenance",
    "deliverables": "Completed web application with documentation",
    "timeline": "6 months"
  },
  "terms": {
    "payment_terms": "Net 30 days",
    "duration": "12 months",
    "termination_clause": "30 days written notice",
    "governing_law": "State of California"
  }
}
```

#### Process Document
```bash
python services_agreement_processor.py --template template.docx --config my_config.json
```

#### Analyze Template Structure
```bash
python services_agreement_processor.py --analyze template.docx
```

### 2. API Usage

#### Start the Enhanced Backend
```bash
cd backend
python enhanced_main.py
```

#### API Endpoints

**Upload Template**:
```bash
curl -X POST "http://localhost:8000/templates/upload" \
  -F "file=@template.docx" \
  -F "template_name=my_template"
```

**Process Services Agreement**:
```bash
curl -X POST "http://localhost:8000/documents/services-agreement" \
  -H "Content-Type: application/json" \
  -d '{
    "template_path": "template.docx",
    "client_info": {...},
    "service_details": {...},
    "terms": {...}
  }'
```

**Analyze Document**:
```bash
curl -X POST "http://localhost:8000/documents/analyze" \
  -F "file=@template.docx"
```

## 📊 Section Identification

The system automatically identifies these legal document sections:

| Section Type | Description | Examples |
|--------------|-------------|----------|
| **Title** | Document title | "SERVICES AGREEMENT", "SOFTWARE LICENSE" |
| **Subtitle** | Document subtitle | Party introductions, effective dates |
| **Introduction** | Opening clauses | "THIS AGREEMENT is entered into..." |
| **Parties** | Party definitions | Company and client identification |
| **Recitals** | Whereas clauses | "WHEREAS, Company provides..." |
| **Now Therefore** | Transition clause | "NOW, THEREFORE, the parties agree..." |
| **Sections** | Main agreement terms | Numbered sections (1. Services, 2. Payment) |
| **Subsections** | Detailed provisions | Lettered subsections (a), (b), (c) |
| **Witness Clause** | Execution clause | "IN WITNESS WHEREOF..." |
| **Signature Blocks** | Signature areas | Party signature lines |

## 🤖 AI Processing

Each section is processed with specialized prompts:

- **Legal Language Enhancement**: Improve clarity and professional tone
- **Completeness Validation**: Ensure all necessary legal elements
- **Consistency Checking**: Maintain term consistency throughout
- **Compliance Review**: Validate against legal standards
- **Format Optimization**: Proper legal document formatting

## 📋 Output Files

The system generates multiple output files:

1. **Enhanced DOCX**: Processed document with AI-enhanced content
2. **PDF Version**: Professional PDF format (when enabled)
3. **Processing Report**: Detailed JSON report with:
   - Validation results
   - Section analysis
   - Recommendations
   - Processing metadata

## 🧪 Testing

### Run All Tests
```bash
python run_tests.py
```

### Run Specific Tests
```bash
cd backend
pytest tests/test_enhanced_system.py -v
pytest tests/test_services_agreement_script.py -v
```

### Test Coverage
- Section identification accuracy
- AI processing functionality
- Document generation
- API endpoints
- Error handling
- Integration workflows

## 🛡️ Validation & Quality Assurance

The system includes comprehensive validation:

### Legal Compliance Validation
- **Completeness Check**: All required sections present
- **Consistency Validation**: Term usage consistency
- **Enforceability Review**: Clear obligations and rights
- **Standard Compliance**: Legal document best practices

### Quality Scoring
- Overall document score (1-10)
- Section-specific scores
- Critical issue identification
- Improvement recommendations

## 🔧 Configuration Options

### Processing Options
```json
{
  "processing_options": {
    "generate_pdf": true,
    "use_enhanced_formatting": true,
    "include_validation_report": true,
    "output_directory": "generated_v2"
  }
}
```

### S3 Storage Configuration
```env
S3_BUCKET_NAME=your-legal-templates-bucket
AWS_REGION=us-east-1
```

## 📈 Performance & Scalability

- **Async Processing**: Non-blocking document processing
- **Cloud Storage**: Scalable S3 integration
- **Caching**: Intelligent caching for repeated operations
- **Batch Processing**: Support for multiple documents
- **Rate Limiting**: OpenAI API rate management

## 🔒 Security Considerations

- **API Key Security**: Environment-based configuration
- **Document Privacy**: Secure temporary file handling
- **AWS Integration**: IAM role-based access
- **Input Validation**: Comprehensive input sanitization

## 🐛 Troubleshooting

### Common Issues

**OpenAI API Errors**:
```bash
# Check API key configuration
python -c "from backend.config import settings; print(settings.OPENAI_API_KEY[:10])"
```

**PDF Generation Issues**:
- Ensure LibreOffice or Microsoft Word is installed
- Check file permissions in output directory

**S3 Access Issues**:
- Verify AWS credentials
- Check bucket permissions
- Confirm region configuration

### Debug Mode
```bash
# Run with verbose logging
python services_agreement_processor.py --template template.docx --config config.json --verbose
```

## 📚 API Documentation

### Key Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/health` | GET | System health check |
| `/templates/upload` | POST | Upload document template |
| `/templates` | GET | List available templates |
| `/documents/analyze` | POST | Analyze document structure |
| `/documents/process` | POST | Process any document type |
| `/documents/services-agreement` | POST | Process services agreement |
| `/content/enhance` | POST | Enhance specific content |

### Response Format
```json
{
  "processing_id": "uuid",
  "status": "completed",
  "summary": {
    "sections_identified": 8,
    "sections_processed": 8,
    "validation_score": "8/10"
  },
  "output_files": {
    "docx": "path/to/output.docx",
    "pdf": "path/to/output.pdf"
  },
  "validation_results": {...},
  "document_summary": "..."
}
```

## 🤝 Contributing

1. Run tests before submitting changes:
   ```bash
   python run_tests.py
   ```

2. Follow the existing code structure and documentation standards

3. Add tests for new functionality

## 📄 License

This enhanced legal document processing system is built for professional legal document automation. Please ensure compliance with your organization's policies and applicable laws when processing legal documents.

## 🆘 Support

For issues, questions, or feature requests:
1. Check the troubleshooting section
2. Run the test suite to identify issues
3. Review the API documentation
4. Check environment configuration

---

**Enhanced Legal Document Processing System v2.0**  
*AI-Powered Legal Document Generation with Advanced Section Processing*