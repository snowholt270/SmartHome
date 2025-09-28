# Django /chat → AI Engine Interaction

The Django backend and the AI Engine are deployed as separate services. They talk to each other over authenticated HTTP calls: Django forwards chat requests to the AI Engine, and the AI Engine reaches back to Django only when it needs property data or user records.

```mermaid
sequenceDiagram
    autonumber
    participant User as Home Buyer (Client)
    box rgba(73,155,234,0.15) Django Backend
        participant DjangoAPI as Chat Endpoint<br/>(/chat/message/)
        participant ChatService as ChatService & Session Logic
    end
    box rgba(250,192,61,0.15) AI Engine (FastAPI)
        participant AIChat as AI Engine Endpoint<br/>(/ai/chat)
        participant Workflow as LangGraph Workflow & Tools
    end
    box rgba(120,200,120,0.15) Django Data APIs
        participant ListingsAPI as Listings Service<br/>(/listing/...)
        participant InternalAPI as Internal API<br/>(/internal-api/...)
    end

    User->>DjangoAPI: POST /chat/message<br/>user question
    DjangoAPI->>ChatService: Validate session<br/>build conversation context
    ChatService->>AIChat: POST /ai/chat<br/>message, history, context
    AIChat->>Workflow: Run parsing & intent detection
    Workflow-->>ListingsAPI: Fetch property data<br/>via property_tools
    Workflow-->>InternalAPI: Fetch preferences/history<br/>via database_tools
    Workflow-->>AIChat: Compose AI-friendly reply
    AIChat-->>ChatService: JSON response<br/>reply + suggestions
    ChatService-->>DjangoAPI: Persist message, format payload
    DjangoAPI-->>User: 200 OK<br/>AI answer returned
```

## Layer-by-layer breakdown

- **Presentation layer (Django view)**: `backend/django_app/chat/views.py` receives `/chat/message/`, authenticates the user, and delegates to the service layer.
- **Application/service layer (ChatService)**: `backend/django_app/chat/services.py` enriches the request with session context and posts it to the AI Engine’s `/ai/chat` endpoint using an internal service token.
- **Integration boundary (HTTP call)**: The services are isolated; they exchange JSON over HTTPS/HTTP. No shared database or code runtime.
- **AI Engine application layer**: FastAPI handler in `backend/ai_engine/server.py` orchestrates LangGraph workflow nodes.
- **Workflow/tool layer**: LangGraph nodes call helper tools (`property_tools`, `database_tools`) that reach back to Django’s public or internal APIs for listings and user data.
- **Response propagation**: The AI Engine returns a structured reply; Django persists it, augments analytics, and sends it to the user.

This interaction keeps each component focused: Django manages users/sessions, while the AI Engine generates conversational intelligence, communicating only through well-defined HTTP interfaces.
