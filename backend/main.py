import subprocess
import uuid
from pathlib import Path
from typing import Dict, Optional
import json
import sys
import os

# Add the parent directory to the path so we can import from scripts
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from fastapi import Body, FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from utils.docx_helper import extract_sections, fill_sections, replace_services_agreement_placeholders, generate_services_agreement_with_sections
from utils.openai_helper import generate_section_content, chat_with_gpt, generate_services_agreement_section
from scripts.generate_generalized_doc import build_generated_doc
from templates import TEMPLATE_REGISTRY
from chat_session import chat_sessions

# Fix the template file path
TEMPLATE_FILE = "../Services Agreement (Kumar Development) TI 06192023.docx"
OUTPUT_DIR = Path("generated")

app = FastAPI(title="LegalDoc AI - Document Generator API")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class GenerateDocumentRequest(BaseModel):
    template_id: str
    answers: Dict[str, str]
    use_chatgpt: Optional[bool] = False

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatGPTRequest(BaseModel):
    message: str
    context: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"

# Health check endpoint
@app.get("/health")
async def health_check():
    return HealthResponse(status="healthy")

# Debug endpoint for session management
@app.get("/debug/sessions")
async def debug_sessions():
    """Debug endpoint to list all active sessions."""
    sessions = chat_sessions.list_sessions()
    session_details = {}
    for session_id in sessions:
        session = chat_sessions.get_session(session_id)
        if session:
            session_details[session_id] = {
                "template_id": session["template_id"],
                "answers_count": len(session["answers"]),
                "is_complete": session.get("is_complete", False),
                "current_question": session.get("current_question", None)
            }
    return {
        "active_sessions": len(sessions),
        "session_ids": sessions,
        "session_details": session_details
    }

# Template Management
@app.get("/templates")
async def list_templates():
    """Get all available templates with enhanced metadata."""
    enhanced_templates = []
    for template_id, template in TEMPLATE_REGISTRY.items():
        enhanced_template = {
            "id": template_id,
            "name": template["name"],
            "description": f"Generate a professional {template['name'].lower()} document",
            "category": "agreements",
            "icon": "file-text",
            "questions": template["questions"]
        }
        enhanced_templates.append(enhanced_template)
    return enhanced_templates

@app.post("/upload-template")
async def upload_template(file: UploadFile = File(...)):
    """Upload a new template file."""
    if not file.filename.endswith('.docx'):
        raise HTTPException(status_code=400, detail="Only .docx files are supported")
    
    # Save the uploaded file
    template_path = Path("templates") / file.filename
    template_path.parent.mkdir(exist_ok=True)
    
    with open(template_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return {"message": "Template uploaded successfully", "filename": file.filename}

# Document Generation
@app.post("/generate-from-template")
async def generate_from_template(request: GenerateDocumentRequest):
    """Generate document based on template_id and provided answers with optional ChatGPT enhancement."""
    
    if request.template_id not in TEMPLATE_REGISTRY:
        raise HTTPException(status_code=400, detail="Unknown template_id")

    template_meta = TEMPLATE_REGISTRY[request.template_id]
    
    # Process answers with ChatGPT if requested
    processed_answers = request.answers
    if request.use_chatgpt:
        for question, answer in request.answers.items():
            try:
                enhanced_answer = await chat_with_gpt(
                    f"Improve this answer for a legal document: {answer}",
                    f"Context: {question}"
                )
                processed_answers[question] = enhanced_answer
            except Exception as e:
                print(f"ChatGPT enhancement failed for {question}: {e}")
                # Keep original answer if enhancement fails

    # Build docx using the Services Agreement specific function
    OUTPUT_DIR.mkdir(exist_ok=True)
    output_filename = f"{request.template_id}_{uuid.uuid4().hex}.docx"
    output_path = OUTPUT_DIR / output_filename
    
    # Extract the specific values for the Services Agreement
    effective_date = processed_answers.get("Effective date (e.g., 20 July 2025)", "")
    client_name = processed_answers.get("Client name", "")
    client_address = processed_answers.get("Client address", "")
    signature_name = processed_answers.get("Signature name", "")
    
    # Generate the document using the specific function
    replace_services_agreement_placeholders(
        template_path=TEMPLATE_FILE,
        output_path=str(output_path),
        effective_date=effective_date,
        client_name=client_name,
        client_address=client_address,
        signature_name=signature_name
    )

    return FileResponse(
        path=output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"{request.template_id}.docx",
    )

# Chat Session Management
@app.post("/chat/start")
async def chat_start(data: Dict = Body(...)):
    """Start a new chat session for document generation."""
    template_id = data.get("template_id")
    if template_id not in TEMPLATE_REGISTRY:
        raise HTTPException(status_code=400, detail="Unknown template")

    session_id = chat_sessions.create(template_id)
    first_q = await chat_sessions.get_next_question(session_id)
    
    print(f"Started chat session {session_id} for template {template_id}")
    return {
        "session_id": session_id, 
        "assistant": first_q,
        "template_id": template_id
    }

# Global persistent session for chat
PERSISTENT_CHAT_SESSION = None

@app.post("/chat/next")
async def chat_next(data: Dict = Body(...)):
    """Send a message in an existing chat session."""
    session_id = data.get("session_id")
    message = data.get("message")
    
    print(f"Processing chat message for session {session_id}: {message}")
    
    # Create a new session if none exists
    if not session_id:
        print("Creating new session for chat")
        session_id = chat_sessions.create("services_agreement")
        print(f"Created new session: {session_id}")
    
    if not chat_sessions.session_exists(session_id):
        print(f"Session {session_id} not found. Available sessions: {chat_sessions.list_sessions()}")
        # Create a new session if the provided one doesn't exist
        session_id = chat_sessions.create("services_agreement")
        print(f"Created new session: {session_id}")

    try:
        finished = await chat_sessions.record_answer(session_id, message)
        print(f"Finished recording answer. Session complete: {finished}")
        
        if finished:
            print("Document generation complete, creating document...")
            # For Services Agreement, generate section content and create the document
            session = chat_sessions.get_session(session_id)
            if session and session["template_id"] == "services_agreement":
                answers = chat_sessions.get_answers(session_id)
                print(f"Answers for document generation: {answers}")
                
                # Generate content for each section
                sections_to_generate = [
                    "Services",
                    "Payment Terms", 
                    "Term and Termination",
                    "Confidentiality",
                    "Intellectual Property",
                    "Limitation of Liability",
                    "General Provisions"
                ]
                
                generated_sections = {}
                for section_name in sections_to_generate:
                    try:
                        section_content = await generate_services_agreement_section(section_name, answers)
                        generated_sections[f"{section_name}."] = section_content
                    except Exception as e:
                        print(f"Error generating {section_name}: {e}")
                        generated_sections[f"{section_name}."] = f"Error generating content for {section_name}."
                
                # Store the generated sections
                chat_sessions.set_generated_sections(session_id, generated_sections)
                
                # Generate the document
                OUTPUT_DIR.mkdir(exist_ok=True)
                output_filename = f"services_agreement_{session_id}.docx"
                output_path = OUTPUT_DIR / output_filename
                
                await generate_services_agreement_with_sections(
                    template_path=TEMPLATE_FILE,
                    output_path=str(output_path),
                    user_answers=answers,
                    generated_sections=generated_sections
                )
                
                download_url = f"/download/{output_filename}"
                
                return {
                    "assistant": "Perfect! Your Services Agreement has been generated with AI-powered content for each section. You can now download the complete document.",
                    "done": True, 
                    "download_url": download_url,
                    "document_id": output_path.stem
                }
            else:
                # Handle other templates with the old system
                answers = chat_sessions.get_answers(session_id)
                session = chat_sessions.get_session(session_id)
                template_id = session["template_id"]
                template_meta = TEMPLATE_REGISTRY[template_id]
                
                # Create placeholder values in the correct order
                placeholder_values = []
                for question in template_meta["questions"]:
                    placeholder_values.append(answers.get(question, ""))
                
                output_filename = f"{template_id}_{session_id}.docx"
                output_doc = build_generated_doc(
                    placeholder_values=placeholder_values,
                    output_filename=output_filename,
                )
                
                download_url = f"/download/{output_doc.name}"
                
                return {
                    "assistant": "Perfect! Your document has been generated successfully. You can now download it.",
                    "done": True, 
                    "download_url": download_url,
                    "document_id": output_doc.stem
                }

        next_q = await chat_sessions.get_next_question(session_id)
        return {"assistant": next_q, "done": False}
        
    except Exception as e:
        print(f"Unexpected error in chat_next: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

# ChatGPT Integration
@app.post("/chat/gpt")
async def chat_with_gpt_endpoint(request: ChatGPTRequest):
    """Direct ChatGPT integration for free-form conversation."""
    try:
        response = await chat_with_gpt(request.message, request.context)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ChatGPT error: {str(e)}")

# Document Preview
@app.get("/preview/{document_id}")
async def get_document_preview(document_id: str):
    """Get document preview information."""
    # In a real implementation, you'd store document metadata in a database
    # For now, we'll return mock data
    return {
        "id": document_id,
        "name": f"Generated Document - {document_id}",
        "content": "Document content preview...",
        "download_url": f"/download/{document_id}.docx",
        "created_at": "2024-01-15T10:30:00Z"
    }

# File Download
@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download a generated document."""
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=file_path, filename=filename)

# Legacy endpoint for backward compatibility
@app.post("/generate-services-agreement")
async def generate_services_agreement(
    intake_data: dict = Body(..., examples={"client_name": "ACME Inc.", "service_description": "Web development services"})
):
    """Generate a customised Services Agreement using the predefined DOCX template and OpenAI."""

    if not Path(TEMPLATE_FILE).exists():
        raise HTTPException(status_code=500, detail="Template DOCX not found in workspace.")

    OUTPUT_DIR.mkdir(exist_ok=True)

    # 1. Identify section headings in the template
    section_titles = [title for title, *_ in extract_sections(TEMPLATE_FILE)]

    # 2. Use OpenAI to craft the body for each section
    generated_sections = {title: generate_section_content(title, intake_data) for title in section_titles}

    # 3. Merge generated text back into a fresh copy of the template
    output_docx = OUTPUT_DIR / f"services_agreement_{uuid.uuid4().hex}.docx"
    fill_sections(TEMPLATE_FILE, str(output_docx), generated_sections)

    # 4. Attempt to create a matching PDF (optional, best-effort)
    output_pdf = output_docx.with_suffix(".pdf")
    try:
        subprocess.run(
            [
                "libreoffice",
                "--headless",
                "--convert-to",
                "pdf",
                str(output_docx),
                "--outdir",
                str(OUTPUT_DIR),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:
        # Log but continue – DOCX generation succeeded even if PDF failed.
        print("[PDF] conversion failed:", exc)

    return FileResponse(
        path=output_docx,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="Services_Agreement.docx",
    ) 