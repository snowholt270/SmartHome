# Chat Frontend Integration Plan

## Objectives
- Align the Flutter chat experience with the Django `/chat` backend while preserving project stability and DRY principles.
- Keep the existing navigation shell (sidebar, header, footer) but modernize the main chat surface for a professional feel.
- Integrate chat functionality incrementally so that each step is testable and low risk.

## Step Breakdown
1. **Document Chat API Contract**  
   **Technical Description:** Capture request/response schemas, lifecycle expectations, rate limits, and AI-engine dependencies for `/chat/session/` and `/chat/message/` so frontend decisions stay consistent with backend behaviour and logs.  
   **Copilot Prompt:** `Generate a concise Markdown section describing how /chat/session/ and /chat/message/ work, including required payloads, success shapes, rate limits, and notable log warnings.`

2. **Implement Chat API Client**  
   **Technical Description:** Introduce a dedicated Flutter service that manages chat sessions (creation, reuse, error handling) and exposes typed methods for sending messages and retrieving history using `EnvironmentConfig` and shared preferences.  
   **Copilot Prompt:** `Create lib/services/chat_service.dart with a ChatService class that retrieves/persists a session token, calls /chat/session/ and /chat/message/, maps responses into typed Dart models, and surfaces meaningful exceptions for rate limits or backend errors.`

3. **Add Riverpod State Controller**  
   **Technical Description:** Build a Riverpod `StateNotifier` and immutable state models to coordinate chat lifecycle (lazy session init, message list, optimistic updates, loading/error states) while consuming the new chat service.  
   **Copilot Prompt:** `Implement lib/state/chat_controller.dart defining state models for messages/loading/error, a ChatController using ChatService, and register providers in app_providers.dart.`

4. **Redesign Home Page UI**  
   **Technical Description:** Replace the current placeholder content with a responsive two-pane chat layout that mirrors ChatGPT interactions, keeps the left navigation intact, and provides a polished composer and transcript using the new controller.  
   **Copilot Prompt:** `Refactor lib/pages/mobile_test_page.dart (or rename to home_chat_page.dart) to render a chat transcript ListView, a graceful empty state, and a message composer that sends through ChatController, ensuring the layout remains responsive within PageTemplate.`

5. **Validation & Polish**  
   **Technical Description:** Add unit tests (mocked HTTP) and manual validation steps to confirm service/controller behaviour, monitor relevant logs during interaction, and document any operational caveats.  
   **Copilot Prompt:** `Draft tests in test/services/chat_service_test.dart and test/state/chat_controller_test.dart using mocked HTTP clients, plus append a verification checklist to the planning file covering manual chat flow validation.`

## Step 1 Reference: Chat API Contract

### Session Lifecycle (`POST /chat/session/`)
- **Purpose:** Creates an anonymous or authenticated chat session with rate limiting on concurrent sessions per IP (max 5 active) and session inactivity timeout of 2 hours.
- **Request Body (optional):**
  ```json
  {
    "user_preferences": { "lang": "en" },
    "context": { "search_criteria": { "city": "Toronto" } }
  }
  ```
- **Response (201):**
  ```json
  {
    "session": {
      "session_token": "c9e2…",
      "expires_at": "2024-01-01T12:00:00Z",
      "created_at": "2024-01-01T10:00:00Z",
      "message_count": 0,
      "status": "active"
    }
  }
  ```
- **Notable Errors:** 400 for validation issues, 429 for rate limiting (e.g., too many sessions from same IP), 500 for unexpected failures.
- **Context Management:** Any `user_preferences` or `context` keys are stored via `session.update_context` for future AI context.

### Session Retrieval (`GET /chat/session/?session_token=`)
- **Response:** Returns session data (token, expiry, message count, status). 404 if token invalid or expired.

### Session Termination (`DELETE /chat/session/?session_token=`)
- **Response:** `{ "message": "Session deactivated" }` when successful; 404 if token not found.

### Messaging (`POST /chat/message/`)
- **Purpose:** Validates the message, stores it, forwards to AI engine, and returns both user and assistant messages.
- **Request Body:**
  ```json
  {
    "session_token": "c9e2…",
    "message": "Looking for 3-bedroom homes downtown"
  }
  ```
- **Successful Response (200):**
  ```json
  {
    "user_message": { "id": 101, "content": "Looking for 3-bedroom homes downtown", "message_type": "user", "created_at": "…" },
    "assistant_message": { "id": 102, "content": "I'd be happy to help…", "message_type": "ai", "intent": "property_search", "metadata": {"confidence": 0.95} },
    "session": { "session_token": "c9e2…", "message_count": 2 }
  }
  ```
- **Rate Limits:** Guard enforces 5 messages/minute and 50/hour per session; responses may return 429 with guidance.
- **Fallback Behaviour:** If AI engine is unreachable or response validation fails, an apologetic fallback message is generated with status `failed` but still returned to keep conversation flowing.
- **Notable Errors:** 400 for invalid payload, 404 for expired/invalid session, 429 for rate limits, 500 for unhandled errors.

### Conversation History (`GET /chat/message/?session_token=&limit=`)
- **Default Limit:** 20 (capped at 100). Returns chronological array of messages plus `total_count`.

### Operational Notes from Logs
- **Django Log (`logs/django_app.log`):** Shows active usage of listing/internal endpoints with normal 200 responses; no chat traffic logged yet, implying integration still pending.
- **AI Engine Log (`logs/ai_engine.log`):** Recent restarts stemmed from workflow node mismatches but the current run completes startup successfully. Expect occasional `AI service error` responses if the engine restarts, so frontend should surface friendly retry messaging.

### Frontend Session Expectations
- Anonymous users: start fresh every launch (generate a new session when visiting chat).  
- Authenticated users: reuse stored session token to continue conversation.
- Initial transcript: show an empty conversation until the user sends the first message; only then should chat history requests be issued.

## Step 2 Reference: Chat Service Interface

- Introduced `ChatService` (`lib/services/chat_service.dart`) to encapsulate `/chat/session/` and `/chat/message/` calls with consistent error handling and typed models.
- Added chat models under `lib/models/chat/` for sessions, messages, and send responses; they normalise backend payloads and shield the UI from raw JSON.
- Persisted session tokens in `SharedPreferences` with separate keys for anonymous and authenticated flows, enabling the controller to honour the persistence rules defined in Step 1.
- Exposed helpers for creating, fetching, deactivating sessions, sending messages, retrieving history, and managing stored tokens, ready for Riverpod orchestration in Step 3.

## Step 3 Reference: Chat State Management

- Created `ChatController` (`lib/state/chat_controller.dart`) that coordinates lazy session creation, message sending, history retrieval, and reacts to authentication changes to honour the persistence policy (fresh anonymous sessions, reusable authenticated sessions).
- Defined `ChatState` with explicit flags (`isLoading`, `isSending`, `isHistoryLoading`, `isRateLimited`) and immutable message collections to simplify UI rendering and avoid repeated JSON handling.
- Added structured error pathways for rate limiting and session expiry, allowing the UI to surface actionable feedback and reset flow when tokens are invalidated.
- Wired providers in `lib/providers/app_providers.dart`, including `chatServiceProvider` and `chatControllerProvider`, and registered a listener so the controller responds immediately to auth transitions without duplicating logic in widgets.

## Step 4 Reference: Chat Experience UI

- Replaced the placeholder page with `HomeChatPage` (`lib/pages/home_chat_page.dart`) delivering a ChatGPT-style interface: conversation header, scrollable transcript, contextual banners, and action chips for quick prompts while keeping the existing sidebar/header framework from `PageTemplate`.
- Introduced reusable widgets `ChatMessageBubble` and `ChatMessageComposer` under `lib/widgets/` to avoid duplicating styling logic for message rendering and composer behaviour.
- Added empty-state guidance that keeps the transcript blank until the first user message, aligning with the clarified requirement while still encouraging engagement through suggestion chips.
- Hooked the page into Riverpod by consuming `chatControllerProvider`, reflecting live status flags (loading, sending, rate limit) and providing a "start new conversation" affordance that resets both session tokens and local history.
