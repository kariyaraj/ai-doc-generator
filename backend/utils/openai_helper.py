from typing import Dict, Optional, List
import openai
import asyncio
import json

from config import settings

# Set the API key globally for the openai SDK
openai.api_key = settings.OPENAI_API_KEY

def generate_section_content(section_title: str, intake_data: Dict) -> str:
    """Call OpenAI to produce the body text for a single Services Agreement section."""

    prompt = (
        "You are a legal assistant tasked with drafting a service agreement section. "
        f'Section: "{section_title}"\n'
        "Intake JSON:\n"
        f"{intake_data}\n\n"
        "Return ONLY the body text for this section (do not repeat the heading). "
        "Keep formatting as plain paragraphs suitable for a DOCX document."
    )

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful legal-writing assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )

    return response.choices[0].message["content"].strip()

async def chat_with_gpt(message: str, context: Optional[str] = None) -> str:
    """Chat with GPT for general conversation and document assistance."""
    
    system_prompt = """You are a helpful AI assistant specialized in legal document generation. 
    You can help users with:
    - Improving legal document content
    - Answering questions about legal documents
    - Providing guidance on document structure
    - Suggesting appropriate legal language
    
    Always be professional, accurate, and helpful. If you're not sure about legal advice, 
    recommend consulting with a qualified attorney."""
    
    messages = [
        {"role": "system", "content": system_prompt}
    ]
    
    if context:
        messages.append({
            "role": "user", 
            "content": f"Context: {context}\n\nUser message: {message}"
        })
    else:
        messages.append({"role": "user", "content": message})
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,
            max_tokens=500,
        )
        
        return response.choices[0].message["content"].strip()
    except Exception as e:
        return f"I apologize, but I encountered an error: {str(e)}. Please try again."

def enhance_legal_content(content: str, document_type: str) -> str:
    """Enhance legal content using ChatGPT."""
    
    prompt = f"""Please improve this legal content for a {document_type} document. 
    Make it more professional, clear, and legally appropriate while maintaining the original meaning:
    
    {content}
    
    Return only the improved content without any explanations."""
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a legal writing expert."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )
        
        return response.choices[0].message["content"].strip()
    except Exception as e:
        # Return original content if enhancement fails
        return content

def generate_legal_suggestions(user_input: str, document_context: str) -> str:
    """Generate legal suggestions based on user input and document context."""
    
    prompt = f"""Based on the following user input and document context, provide helpful legal suggestions:
    
    User Input: {user_input}
    Document Context: {document_context}
    
    Provide 2-3 specific, actionable suggestions that would improve the legal document."""
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a legal expert providing helpful suggestions."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
        )
        
        return response.choices[0].message["content"].strip()
    except Exception as e:
        return "I'm unable to provide suggestions at the moment. Please try again later."

async def generate_services_agreement_section(section_name: str, user_answers: Dict[str, str]) -> str:
    """Generate content for a specific section of the Services Agreement based on user answers."""
    
    system_prompt = """You are a legal expert specializing in Services Agreement drafting. 
    Your task is to generate professional, legally sound content for specific sections of a Services Agreement.
    
    Guidelines:
    1. Use formal, professional legal language
    2. Be specific and clear about obligations and rights
    3. Include standard legal protections and clauses
    4. Make the content practical and enforceable
    5. Return ONLY the section content, no explanations or formatting
    
    Format your response as clean, professional legal text suitable for a DOCX document."""
    
    # Create a context-specific prompt based on the section
    section_prompts = {
        "Services": f"""Generate the Services section content for a Services Agreement.
        
        Client Information: {user_answers.get('client_name', 'Client')}
        Service Description: {user_answers.get('service_description', 'Professional services')}
        Effective Date: {user_answers.get('effective_date', 'Current date')}
        
        Include:
        - Detailed description of services to be provided
        - Service provider obligations
        - Quality standards and deliverables
        - Timeline and milestones
        - Service provider's right to subcontract (if applicable)""",
        
        "Payment Terms": f"""Generate the Payment Terms section content for a Services Agreement.
        
        Client: {user_answers.get('client_name', 'Client')}
        Service Provider: {user_answers.get('service_provider_name', 'Service Provider')}
        Payment Amount: {user_answers.get('payment_amount', 'To be determined')}
        Payment Schedule: {user_answers.get('payment_schedule', 'Monthly')}
        
        Include:
        - Payment amounts and schedule
        - Invoicing procedures
        - Late payment penalties
        - Tax obligations
        - Currency and payment method""",
        
        "Term and Termination": f"""Generate the Term and Termination section content for a Services Agreement.
        
        Start Date: {user_answers.get('effective_date', 'Current date')}
        Duration: {user_answers.get('agreement_duration', '12 months')}
        
        Include:
        - Agreement term and renewal provisions
        - Termination notice requirements
        - Grounds for termination
        - Post-termination obligations
        - Survival of key provisions""",
        
        "Confidentiality": f"""Generate the Confidentiality section content for a Services Agreement.
        
        Parties: {user_answers.get('client_name', 'Client')} and {user_answers.get('service_provider_name', 'Service Provider')}
        
        Include:
        - Definition of confidential information
        - Obligations to maintain confidentiality
        - Permitted disclosures
        - Return of confidential materials
        - Duration of confidentiality obligations""",
        
        "Intellectual Property": f"""Generate the Intellectual Property section content for a Services Agreement.
        
        Service Provider: {user_answers.get('service_provider_name', 'Service Provider')}
        Client: {user_answers.get('client_name', 'Client')}
        
        Include:
        - Ownership of pre-existing IP
        - Ownership of work product
        - License grants
        - Moral rights and attribution
        - Third-party IP considerations""",
        
        "Limitation of Liability": f"""Generate the Limitation of Liability section content for a Services Agreement.
        
        Include:
        - Exclusion of consequential damages
        - Limitation of liability amounts
        - Exceptions to limitations
        - Indemnification provisions
        - Insurance requirements""",
        
        "General Provisions": f"""Generate the General Provisions section content for a Services Agreement.
        
        Include:
        - Entire agreement clause
        - Amendment procedures
        - Governing law and jurisdiction
        - Force majeure provisions
        - Severability clause
        - Notices and communications
        - Counterparts and electronic signatures"""
    }
    
    prompt = section_prompts.get(section_name, f"""Generate content for the {section_name} section of a Services Agreement.
    
    User provided information: {user_answers}
    
    Create professional, legally sound content for this section.""")
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=800,
        )
        
        return response.choices[0].message["content"].strip()
    except Exception as e:
        return f"Error generating content for {section_name}: {str(e)}"

async def get_next_question_for_services_agreement(current_answers: Dict[str, str]) -> str:
    """Get the next question to ask the user for Services Agreement generation."""
    
    system_prompt = """You are a legal assistant helping to gather information for a Services Agreement.
    Ask one specific question at a time to collect all necessary information.
    Be professional, clear, and specific in your questions.
    
    Questions should cover:
    1. Client name and contact information
    2. Service provider details
    3. Service description and scope
    4. Payment terms and amounts
    5. Agreement duration and dates
    6. Special requirements or terms
    
    Ask only ONE question per response. Be conversational but professional."""
    
    # Determine what information we still need
    required_info = {
        "client_name": "What is the client's full legal name?",
        "client_address": "What is the client's business address?",
        "service_provider_name": "What is the service provider's full legal name?",
        "service_description": "Please describe the services to be provided in detail.",
        "effective_date": "What is the effective date of this agreement? (e.g., January 15, 2024)",
        "agreement_duration": "What is the duration of this agreement? (e.g., 12 months, 6 months)",
        "payment_amount": "What is the total payment amount for the services?",
        "payment_schedule": "What is the payment schedule? (e.g., monthly, weekly, upon completion)",
        "special_terms": "Are there any special terms or conditions that should be included?"
    }
    
    # Find the first missing piece of information
    for key, question in required_info.items():
        if key not in current_answers or not current_answers[key].strip():
            return question
    
    # If we have all basic info, ask about special requirements
    if "special_requirements" not in current_answers:
        return "Do you have any special requirements or additional terms that should be included in the agreement?"
    
    return "Thank you! I have all the information needed to generate your Services Agreement. Let me create the document for you."

def is_services_agreement_complete(answers: Dict[str, str]) -> bool:
    """Check if we have enough information to generate a complete Services Agreement."""
    
    required_fields = [
        "client_name", "service_provider_name", "service_description", 
        "effective_date", "payment_amount"
    ]
    
    return all(field in answers and answers[field].strip() for field in required_fields) 