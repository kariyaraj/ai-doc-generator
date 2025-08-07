import uuid
from typing import Dict, List, Optional
import asyncio

from templates import TEMPLATE_REGISTRY
from utils.openai_helper import get_next_question_for_services_agreement, is_services_agreement_complete


class ChatSessionStore:
    def __init__(self):
        self._store: Dict[str, Dict] = {}

    def create(self, template_id: str) -> str:
        session_id = uuid.uuid4().hex
        template_meta = TEMPLATE_REGISTRY[template_id]
        self._store[session_id] = {
            "template_id": template_id,
            "answers": {},
            "current_question": None,
            "is_complete": False,
            "generated_sections": {},
        }
        print(f"Created session {session_id} for template {template_id}")
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get a session by ID, return None if not found."""
        if not session_id:
            return None
        return self._store.get(session_id)

    def session_exists(self, session_id: str) -> bool:
        """Check if a session exists."""
        return session_id in self._store

    async def get_next_question(self, session_id: str) -> str:
        """Get the next question to ask the user."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        if session["template_id"] == "services_agreement":
            # Use the new Services Agreement question system
            question = await get_next_question_for_services_agreement(session["answers"])
            session["current_question"] = question
            return question
        else:
            # Fallback to the old system for other templates
            template_meta = TEMPLATE_REGISTRY[session["template_id"]]
            questions = template_meta["questions"]
            current_idx = len(session["answers"])
            
            if current_idx >= len(questions):
                return None
            
            question = questions[current_idx]
            session["current_question"] = question
            return question

    async def record_answer(self, session_id: str, answer: str) -> bool:
        """Record the user's answer and check if we're complete."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        if session["template_id"] == "services_agreement":
            # For Services Agreement, we need to determine what field this answer is for
            current_question = session.get("current_question", "")
            print(f"Current question: '{current_question}'")
            print(f"Current answers: {session['answers']}")
            
            # If no current question, get the first question
            if not current_question:
                print("No current question, getting first question...")
                try:
                    current_question = await get_next_question_for_services_agreement(session["answers"])
                    session["current_question"] = current_question
                    print(f"Set current question to: '{current_question}'")
                except Exception as e:
                    print(f"Error getting first question: {e}")
                    current_question = "What is the client's full legal name?"
                    session["current_question"] = current_question
            
            # Map the question to the appropriate field - more flexible matching
            field_mapping = {
                "client's full legal name": "client_name",
                "client's business address": "client_address", 
                "service provider's full legal name": "service_provider_name",
                "services to be provided": "service_description",
                "effective date": "effective_date",
                "duration of this agreement": "agreement_duration",
                "total payment amount": "payment_amount",
                "payment schedule": "payment_schedule",
                "special terms": "special_terms",
                "special requirements": "special_requirements"
            }
            
            # Find the matching field
            field_name = "additional_info"  # default
            for key_phrase, field in field_mapping.items():
                if key_phrase.lower() in current_question.lower():
                    field_name = field
                    break
            
            session["answers"][field_name] = answer
            print(f"Recorded answer for {field_name}: {answer}")
            print(f"Updated answers: {session['answers']}")
            
            # Check if we have enough information
            session["is_complete"] = is_services_agreement_complete(session["answers"])
            print(f"Session complete: {session['is_complete']}")
            return session["is_complete"]
        else:
            # Old system for other templates
            template_meta = TEMPLATE_REGISTRY[session["template_id"]]
            questions = template_meta["questions"]
            current_idx = len(session["answers"])
            
            if current_idx < len(questions):
                question = questions[current_idx]
                session["answers"][question] = answer
                current_idx += 1
                return current_idx >= len(questions)
            
            return True

    def get_answers(self, session_id: str) -> Dict[str, str]:
        """Get all recorded answers for a session."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        return session["answers"]

    def get_generated_sections(self, session_id: str) -> Dict[str, str]:
        """Get generated sections for a session."""
        session = self.get_session(session_id)
        if not session:
            return {}
        return session.get("generated_sections", {})

    def set_generated_sections(self, session_id: str, sections: Dict[str, str]):
        """Set generated sections for a session."""
        session = self.get_session(session_id)
        if session:
            session["generated_sections"] = sections

    def is_session_complete(self, session_id: str) -> bool:
        """Check if a session is complete."""
        session = self.get_session(session_id)
        if not session:
            return False
        return session.get("is_complete", False)

    def list_sessions(self) -> List[str]:
        """List all active session IDs for debugging."""
        return list(self._store.keys())


chat_sessions = ChatSessionStore() 