# Step 2 Report – Chat Service Client

## What was implemented
- Added immutable chat models (`chat_message.dart`, `chat_session.dart`, `chat_exchange.dart`) to normalise backend payloads and keep presentation logic decoupled from raw JSON.
- Created `lib/services/chat_service.dart`, providing methods for session lifecycle, message send, history retrieval, and session token persistence.
- Introduced structured exceptions (`ChatServiceException`, `ChatRateLimitException`, `ChatSessionExpiredException`) so the upcoming controller can differentiate between transient errors and expired sessions.
- Documented the new service interface within `planning/chat_frontend_integration_plan.md` for ongoing alignment.

## Key observations
- Session persistence keys now distinguish anonymous from authenticated use cases, enabling the controller to honour the product rule (fresh start for guests, resume for logged-in users).
- HTTP responses frequently include helpful `error` messages; surfacing these directly to the UI will improve user feedback, especially for rate-limit and AI outage scenarios.
- The service stays lightweight by deferring authentication awareness to higher layers—Step 3’s controller will decide when to reuse tokens versus creating fresh sessions.

## Next steps
1. Implement the Riverpod `ChatController` that orchestrates session initialisation and ties the service to UI state.
2. Update `app_providers.dart` with the new controller and expose ready-to-use providers.
3. Prepare UI layer refactor (Step 4) to consume the controller, streamlining the chat experience.
