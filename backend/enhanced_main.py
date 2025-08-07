"""
Enhanced FastAPI backend for legal document processing.
Includes template upload, section identification, AI processing, and document generation.
"""

import asyncio
import os
import uuid
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from utils.enhanced_document_processor import EnhancedDocumentProcessor, ServicesAgreementProcessor
from utils.enhanced_section_identifier import LegalSectionIdentifier
from utils.s3_helper import S3TemplateManager, ProcessedDocumentManager
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Enhanced LegalDoc AI - Document Generator API",
    description="Advanced legal document processing with AI-powered section identification and content generation",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global processors
document_processor = EnhancedDocumentProcessor(use_s3=True)
services_processor = ServicesAgreementProcessor(use_s3=True)
section_identifier = LegalSectionIdentifier()

# Output directory
OUTPUT_DIR = Path("../generated_v2")
OUTPUT_DIR.mkdir(exist_ok=True)

# Pydantic Models
class DocumentAnalysisResponse(BaseModel):
    """Response for document analysis."""
    sections_summary: Dict[str, Any]
    total_sections: int
    sections_by_type: Dict[str, int]
    processing_time: float

class TemplateUploadRequest(BaseModel):
    """Request for template upload."""
    template_name: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None

class DocumentProcessingRequest(BaseModel):
    """Request for document processing."""
    template_id: Optional[str] = None
    template_path: Optional[str] = None
    context_data: Dict[str, Any]
    generate_pdf: bool = True
    use_s3_template: bool = False

class ServicesAgreementRequest(BaseModel):
    """Request for services agreement processing."""
    template_id: Optional[str] = None
    template_path: Optional[str] = None
    client_info: Dict[str, str] = Field(..., example={
        "name": "Acme Corporation",
        "address": "123 Business St, City, State 12345",
        "contact_person": "John Doe",
        "email": "john@acme.com",
        "phone": "+1-555-0123"
    })
    service_details: Dict[str, str] = Field(..., example={
        "description": "Software development services",
        "scope": "Web application development and maintenance",
        "deliverables": "Completed web application with documentation",
        "timeline": "6 months"
    })
    terms: Dict[str, str] = Field(..., example={
        "payment_terms": "Net 30 days",
        "duration": "12 months",
        "termination_clause": "30 days written notice",
        "governing_law": "State of California"
    })
    generate_pdf: bool = True
    use_s3_template: bool = False

class ContentEnhancementRequest(BaseModel):
    """Request for content enhancement."""
    content: str
    section_type: str
    enhancement_instructions: Optional[str] = None

# API Endpoints

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0",
        "services": {
            "document_processor": "active",
            "s3_storage": document_processor.use_s3,
            "openai": bool(settings.OPENAI_API_KEY)
        }
    }

@app.post("/templates/upload")
async def upload_template(
    file: UploadFile = File(...),
    template_name: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None)
):
    """Upload a template file to storage."""
    try:
        # Validate file type
        if not file.filename.endswith(('.docx', '.doc')):
            raise HTTPException(status_code=400, detail="Only DOCX and DOC files are supported")
        
        # Generate unique filename
        unique_filename = f"template_{uuid.uuid4().hex}_{file.filename}"
        temp_path = f"/tmp/{unique_filename}"
        
        # Save uploaded file temporarily
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Parse metadata if provided
        metadata_dict = {}
        if metadata:
            try:
                metadata_dict = json.loads(metadata)
            except json.JSONDecodeError:
                pass
        
        # Add upload metadata
        metadata_dict.update({
            "original_filename": file.filename,
            "uploaded_by": "api",
            "content_type": file.content_type or "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        })
        
        # Upload to S3 if available
        if document_processor.use_s3:
            result = document_processor.upload_template_to_s3(
                temp_path, 
                template_name or unique_filename,
                metadata_dict
            )
            
            # Clean up temporary file
            os.remove(temp_path)
            
            return {
                "message": "Template uploaded successfully",
                "template_id": result["template_id"],
                "s3_url": result["url"],
                "metadata": result["metadata"]
            }
        else:
            # Store locally
            local_path = OUTPUT_DIR / "templates" / unique_filename
            local_path.parent.mkdir(exist_ok=True)
            os.rename(temp_path, local_path)
            
            return {
                "message": "Template uploaded successfully (local storage)",
                "template_id": unique_filename,
                "local_path": str(local_path),
                "metadata": metadata_dict
            }
    
    except Exception as e:
        logger.error(f"Template upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/templates")
async def list_templates():
    """List all available templates."""
    try:
        if document_processor.use_s3:
            templates = document_processor.list_s3_templates()
            return {
                "templates": templates,
                "total": len(templates),
                "storage": "s3"
            }
        else:
            # List local templates
            templates_dir = OUTPUT_DIR / "templates"
            if templates_dir.exists():
                templates = []
                for file_path in templates_dir.glob("*.docx"):
                    templates.append({
                        "template_id": file_path.name,
                        "local_path": str(file_path),
                        "size": file_path.stat().st_size,
                        "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                    })
                return {
                    "templates": templates,
                    "total": len(templates),
                    "storage": "local"
                }
            else:
                return {"templates": [], "total": 0, "storage": "local"}
    
    except Exception as e:
        logger.error(f"Failed to list templates: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list templates: {str(e)}")

@app.post("/documents/analyze")
async def analyze_document(
    file: UploadFile = File(None),
    template_id: Optional[str] = Form(None)
):
    """Analyze a document to identify sections and structure."""
    try:
        start_time = asyncio.get_event_loop().time()
        
        # Determine source file
        if file:
            # Analyze uploaded file
            if not file.filename.endswith(('.docx', '.doc')):
                raise HTTPException(status_code=400, detail="Only DOCX and DOC files are supported")
            
            temp_path = f"/tmp/analyze_{uuid.uuid4().hex}_{file.filename}"
            with open(temp_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            source_path = temp_path
        
        elif template_id:
            # Analyze template from storage
            if document_processor.use_s3:
                temp_path = f"/tmp/analyze_{template_id}"
                source_path = document_processor.download_template_from_s3(template_id, temp_path)
            else:
                source_path = str(OUTPUT_DIR / "templates" / template_id)
                if not os.path.exists(source_path):
                    raise HTTPException(status_code=404, detail="Template not found")
        else:
            raise HTTPException(status_code=400, detail="Either file or template_id must be provided")
        
        # Identify sections
        sections = section_identifier.identify_sections(source_path)
        sections_summary = section_identifier.get_sections_summary()
        
        # Clean up temporary file if created
        if file and os.path.exists(temp_path):
            os.remove(temp_path)
        
        processing_time = asyncio.get_event_loop().time() - start_time
        
        return DocumentAnalysisResponse(
            sections_summary=sections_summary,
            total_sections=len(sections),
            sections_by_type=sections_summary["sections_by_type"],
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Document analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/documents/process")
async def process_document(request: DocumentProcessingRequest, background_tasks: BackgroundTasks):
    """Process a document through the complete AI pipeline."""
    try:
        processing_id = str(uuid.uuid4())
        logger.info(f"Starting document processing: {processing_id}")
        
        # Determine source template
        if request.use_s3_template and request.template_id:
            # Process from S3
            result = await document_processor.process_template_from_s3(
                request.template_id,
                request.context_data,
                str(OUTPUT_DIR)
            )
        elif request.template_path:
            # Process local file
            result = await document_processor.process_template(
                request.template_path,
                request.context_data,
                str(OUTPUT_DIR),
                request.generate_pdf
            )
        else:
            raise HTTPException(status_code=400, detail="Either template_id (with use_s3_template=true) or template_path must be provided")
        
        # Generate processing summary
        summary = document_processor.get_processing_summary(result)
        
        return {
            "processing_id": processing_id,
            "status": "completed",
            "summary": summary,
            "output_files": result.output_files,
            "validation_results": result.validation_results,
            "document_summary": result.document_summary
        }
    
    except Exception as e:
        logger.error(f"Document processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/documents/services-agreement")
async def process_services_agreement(request: ServicesAgreementRequest):
    """Process a services agreement with specialized workflow."""
    try:
        processing_id = str(uuid.uuid4())
        logger.info(f"Starting services agreement processing: {processing_id}")
        
        # Validate inputs
        errors = services_processor.validate_services_agreement_inputs(
            request.client_info,
            request.service_details,
            request.terms
        )
        
        if errors:
            raise HTTPException(status_code=400, detail={"validation_errors": errors})
        
        # Determine source template
        if request.use_s3_template and request.template_id:
            # Download template from S3
            temp_path = f"/tmp/services_template_{processing_id}.docx"
            template_path = document_processor.download_template_from_s3(request.template_id, temp_path)
        elif request.template_path:
            template_path = request.template_path
        else:
            # Use default services agreement template
            template_path = "../Services Agreement (Kumar Development) TI 06192023.docx"
            if not os.path.exists(template_path):
                raise HTTPException(status_code=404, detail="Default services agreement template not found")
        
        # Process services agreement
        result = await services_processor.process_services_agreement(
            template_path,
            request.client_info,
            request.service_details,
            request.terms,
            str(OUTPUT_DIR)
        )
        
        # Clean up temporary file if downloaded
        if request.use_s3_template and request.template_id and os.path.exists(temp_path):
            os.remove(temp_path)
        
        # Generate summary
        summary = services_processor.get_processing_summary(result)
        
        return {
            "processing_id": processing_id,
            "status": "completed",
            "document_type": "services_agreement",
            "summary": summary,
            "output_files": result.output_files,
            "validation_results": result.validation_results,
            "document_summary": result.document_summary
        }
    
    except Exception as e:
        logger.error(f"Services agreement processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/content/enhance")
async def enhance_content(request: ContentEnhancementRequest):
    """Enhance existing content using AI."""
    try:
        enhanced_content = await document_processor.ai_processor.enhance_existing_content(
            request.content,
            request.section_type,
            request.enhancement_instructions
        )
        
        return {
            "original_content": request.content,
            "enhanced_content": enhanced_content,
            "section_type": request.section_type,
            "enhancement_applied": True
        }
    
    except Exception as e:
        logger.error(f"Content enhancement failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Enhancement failed: {str(e)}")

@app.get("/documents/{processing_id}/download/{file_type}")
async def download_processed_document(processing_id: str, file_type: str):
    """Download a processed document."""
    try:
        # Look for the file in output directory
        possible_files = list(OUTPUT_DIR.glob(f"*{processing_id}*.{file_type}"))
        
        if not possible_files:
            raise HTTPException(status_code=404, detail="Document not found")
        
        file_path = possible_files[0]
        
        return FileResponse(
            path=str(file_path),
            filename=file_path.name,
            media_type="application/octet-stream"
        )
    
    except Exception as e:
        logger.error(f"Document download failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")

@app.get("/processing/{processing_id}/status")
async def get_processing_status(processing_id: str):
    """Get the status of a processing job."""
    try:
        # Look for processing results
        result_files = list(OUTPUT_DIR.glob(f"*{processing_id}*"))
        
        if not result_files:
            return {
                "processing_id": processing_id,
                "status": "not_found",
                "message": "No processing results found for this ID"
            }
        
        # Check what files exist
        files_found = {}
        for file_path in result_files:
            if file_path.suffix == '.docx':
                files_found['docx'] = str(file_path)
            elif file_path.suffix == '.pdf':
                files_found['pdf'] = str(file_path)
            elif file_path.suffix == '.json':
                files_found['report'] = str(file_path)
        
        return {
            "processing_id": processing_id,
            "status": "completed",
            "files_available": list(files_found.keys()),
            "files": files_found
        }
    
    except Exception as e:
        logger.error(f"Status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")

@app.delete("/templates/{template_id}")
async def delete_template(template_id: str):
    """Delete a template from storage."""
    try:
        if document_processor.use_s3:
            success = document_processor.s3_manager.delete_template(template_id)
            if success:
                return {"message": "Template deleted successfully", "template_id": template_id}
            else:
                raise HTTPException(status_code=500, detail="Failed to delete template")
        else:
            # Delete local template
            template_path = OUTPUT_DIR / "templates" / template_id
            if template_path.exists():
                template_path.unlink()
                return {"message": "Template deleted successfully", "template_id": template_id}
            else:
                raise HTTPException(status_code=404, detail="Template not found")
    
    except Exception as e:
        logger.error(f"Template deletion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")

@app.get("/system/info")
async def get_system_info():
    """Get system information and configuration."""
    return {
        "version": "2.0.0",
        "features": {
            "section_identification": True,
            "ai_processing": True,
            "s3_storage": document_processor.use_s3,
            "pdf_generation": True,
            "services_agreement_specialization": True
        },
        "configuration": {
            "output_directory": str(OUTPUT_DIR),
            "s3_bucket": getattr(document_processor.s3_manager, 'bucket_name', None) if document_processor.use_s3 else None,
            "supported_formats": ["docx", "pdf"],
            "max_file_size": "50MB"
        },
        "statistics": {
            "templates_available": len(document_processor.list_s3_templates()) if document_processor.use_s3 else len(list((OUTPUT_DIR / "templates").glob("*.docx"))) if (OUTPUT_DIR / "templates").exists() else 0
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)