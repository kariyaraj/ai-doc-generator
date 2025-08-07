# LegalDoc AI - Professional Legal Document Generator

A modern, AI-powered legal document generation system with ChatGPT integration, beautiful UI, and seamless document preview capabilities.

## 🚀 Features

### ✨ Modern Frontend
- **Beautiful UI**: Modern, responsive design with Tailwind CSS and Framer Motion animations
- **Dashboard**: Overview with statistics, recent documents, and quick actions
- **Document Generator**: Template selection with AI enhancement options
- **Chat Assistant**: Conversational AI interface for document creation
- **Document Preview**: Real-time preview and download capabilities
- **Settings**: Configuration and system information

### 🔧 Enhanced Backend
- **FastAPI**: High-performance API with automatic documentation
- **ChatGPT Integration**: AI-powered document enhancement and chat
- **Document Processing**: Advanced DOCX manipulation with formatting preservation
- **Template System**: Extensible template registry with multiple document types
- **Chat Sessions**: Stateful conversation management for guided document creation

### 📄 Document Types
- **Services Agreement**: Professional client-provider contracts
- **Non-Disclosure Agreement**: Confidentiality agreements
- **Employment Contract**: Standard employment agreements
- **Consulting Agreement**: Professional consulting contracts
- **Lease Agreement**: Rental property contracts

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API Key

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
```

### Environment Configuration
Create a `.env` file in the backend directory:
```bash
echo "OPENAI_API_KEY=your_openai_api_key_here" > backend/.env
```

## 🚀 Running the Application

### Start Backend Server
```bash
cd backend
source venv/bin/activate
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend Server
```bash
cd frontend
npm run dev
```

The application will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 📖 Usage

### 1. Dashboard
- View system statistics and recent documents
- Quick access to document generation and chat features
- Template overview with descriptions

### 2. Document Generator
- Select from available templates
- Fill in required information
- Enable AI enhancement for improved content
- Generate and download documents

### 3. Chat Assistant
- Start a conversational document creation process
- Answer questions to build your document
- AI-guided completion with automatic generation
- Download the final document

### 4. Document Preview
- View generated documents before downloading
- Print and share capabilities
- Document metadata and history

## 🔧 API Endpoints

### Core Endpoints
- `GET /health` - Health check
- `GET /templates` - List available templates
- `POST /generate-from-template` - Generate document from template
- `POST /chat/start` - Start chat session
- `POST /chat/next` - Send message in chat session
- `POST /chat/gpt` - Direct ChatGPT integration
- `GET /download/{filename}` - Download generated document
- `GET /preview/{document_id}` - Get document preview

### Template Management
- `POST /upload-template` - Upload new template

## 🎨 Frontend Architecture

### Technologies Used
- **React 18** with TypeScript
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **React Router** for navigation
- **React Hot Toast** for notifications
- **Lucide React** for icons

### Key Components
- `Dashboard.tsx` - Main dashboard with statistics
- `DocumentGenerator.tsx` - Template-based document creation
- `ChatPage.tsx` - AI chat interface
- `DocumentPreview.tsx` - Document preview and download
- `SettingsPage.tsx` - Configuration and system info

## 🔧 Backend Architecture

### Technologies Used
- **FastAPI** for API framework
- **Pydantic** for data validation
- **python-docx** for document processing
- **OpenAI** for AI integration
- **Uvicorn** for ASGI server

### Key Modules
- `main.py` - FastAPI application and endpoints
- `utils/docx_helper.py` - Document processing utilities
- `utils/openai_helper.py` - ChatGPT integration
- `templates.py` - Template registry
- `chat_session.py` - Chat session management

## 📄 Document Processing

### Services Agreement Template
The system includes a specialized Services Agreement template with:
- Date placeholder replacement
- Client name customization
- Address field updates
- Signature block completion
- Formatting preservation

### AI Enhancement
- ChatGPT integration for content improvement
- Legal language optimization
- Professional tone enhancement
- Context-aware suggestions

## 🔒 Security & Configuration

### Environment Variables
- `OPENAI_API_KEY` - Required for AI features
- Additional configuration in `backend/config.py`

### CORS Configuration
- Configured for development and production
- Supports multiple origins
- Secure headers and methods

## 🚀 Deployment

### Development
```bash
# Backend
cd backend && source venv/bin/activate && python -m uvicorn main:app --reload

# Frontend
cd frontend && npm run dev
```

### Production
```bash
# Build frontend
cd frontend && npm run build

# Deploy backend with production server
cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the API documentation at http://localhost:8000/docs
2. Review the console logs for error details
3. Ensure all dependencies are installed
4. Verify OpenAI API key is configured

## 🎯 Roadmap

- [ ] Additional document templates
- [ ] PDF generation support
- [ ] User authentication
- [ ] Document versioning
- [ ] Advanced AI features
- [ ] Mobile app
- [ ] Multi-language support 