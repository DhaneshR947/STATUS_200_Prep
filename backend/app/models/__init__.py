"""Import every model so they register on `Base.metadata`."""
from app.models.analysis import Analysis
from app.models.chat_message import ChatMessage
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.incident import Incident
from app.models.user import User

__all__ = [
    "User",
    "Incident",
    "Analysis",
    "Conversation",
    "ChatMessage",
    "Document",
]
