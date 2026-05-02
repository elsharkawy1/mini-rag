from enum import Enum

class LLMEnums(Enum):
    OPENAI = "OPENAI"
    COHERE = "COHERE"

class OpenAIEnums(Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    
class CoHereEnums(Enum):
    SYSTEM = "SYSTEM"
    USER = "USER"
    ASSISTANT = "CHATBOT"
    DOCUMENT = "search_document" ##حاصة بكوهير
    QUERY = "search_query"


class DocumentTypeEnum(Enum):
    DOCUMENT = "document" #جينيرال علشان في موديلز بتتعامل مع اكتر من دوكيومنت تايب في الامبيدينج
    QUERY = "query"