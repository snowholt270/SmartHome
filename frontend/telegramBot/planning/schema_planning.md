FINALIZED SCHEMA & PHASE 1 EXECUTION PLAN (Hybrid Lea5. Engagement tracking (streaks, applied filter counts, interaction depth)
   Don't bake engagement logic into transa4. Results shown → event: message_out (payload: listing ids).
5. User taps "Next P- Add analytics/aggregation tables only when engagement logic lands (don't pre-maturely optimize).ge" → event: filter_applied (only if filters changed) or pagination event (you can decide).
6. Facet suggestion displayed → event: facet_suggestion.
7. User accepts suggestion → event: facet_chosen (applied_filters updated).
8. Engagement metrics computed → updated in session_state.

## 📊 Engagement Data Availability

You'll have:
- Frequency (messages_in count per day)
- Depth (number of filter refinements per search_session)
- Commitment (streak_day_count from engagement_daily)
- Exploration vs focus (diversity of cities / property types from extracted_facets)
- Interaction patterns (future: saved favorites, requests for agent contact)

All computable from interaction_events + search_sessions.Store raw behavioral events; compute engagement metrics and persist to `session_state` table as JSONB fields:
   - engagement_metrics JSONB (e.g. `{ "streak":5, "filter_depth":0.73, "refinements":12 }`), updated_at
   - No separate table needed; store as part of session snapshot for fast access.
   Applied filter usage: either
   - Aggregate incrementally in a `filter_usage_stats` table (user_id, filter_key, count, last_used_at)
   - Or derive from `interaction_events` with a nightly/materialized view.nt)

Cross-Reference: Behavioral / phased delivery roadmap lives in `unified_event_search_plan.md`.
This file = physical data layer (tables, columns, storage decisions).
That file = conceptual phases, event categories, enrichment pipeline.
See its Section 3A (Schema Linkage) for mapping between concepts here and implementation phases.

This file now reflects the CONFIRMED decisions:
 - Adopt HYBRID model (event log + minimal snapshots) ✔
 - Merge `users` + `user_profile` into single table ✔
 - No dedicated `facet_suggestion_events` table (capture as interaction event types) ✔
 - Defer `search_sessions` table (optional); can reconstruct from events; keep model for future enablement ➜ Deferred
 - Keep raw_text during MVP (no anonymization yet) ✔
 - Real-time engagement tracking (no separate table) ✔
 - Channel-based dashboards required (index (channel, created_at)) ✔
 - Multi-language not required now (normalization pipeline minimal) ✔
 - Reserve experiment_id column (nullable) ✔
 - Sentiment analysis stored inline in `interaction_events` ✔
 - STT regression data kept as artifacts only (no DB tables) ✔

Open future toggle points (not implemented now): retention/anonymization job, search_sessions persistence, experiment analysis, historical engagement metrics append-only history.

## ✅ Rationale Snapshot

1. Why store STT regression runs in PostgreSQL if they’re only for tests?
   You don’t have to. Putting them in the main product DB is only useful if:
   - You want longitudinal trend queries (WER improvements over time, model A vs B).
   - You plan dashboards or CI gating (fail build if WER regresses > X%).
   Otherwise better options:
   - File-based artifacts (JSON + Markdown report) in a `/metrics/stt/` folder.
   - A lightweight SQLite or DuckDB file just for ML QA.
   - Push to an external observability system (e.g., later).
   Recommendation: Defer adding `stt_regression_runs` and `stt_regression_samples` to the core schema; keep a simple artifact writer first. Only promote to DB when you have recurring automated evaluations that need querying.

2. Current schema overlap (search_queries, facet_suggestions, conversation_messages, user_sessions)
   Overlap pain points:
   - Repeated user_id & timestamps.
   - search_queries & facet_suggestions represent related stages of one conversation/search.
   - conversation_messages already could link to search & facet events.
   Core insight: All of these are “interaction events” with different payloads. You can model them either as:
   - (A) Separate tables (current approach) – clearer per-use-case, but more joins.
   - (B) Single polymorphic event table + typed payload JSONB + subtype index.
   - (C) Hybrid: event log + a few summary/optimised tables for active session & current search.

3. “Search history, suggestions, recommendation all are part of Conversation”
   Agreed: semantically they’re subtypes of conversation events. That argues in favor of at least a unified event log.

4. Roles expansion (Buyer, Seller, Tenant, Landlord, Agent)
   Best practice:
   - `users` table (core identity).
   - `user_roles` (many-to-many) OR a Postgres `roles text[]` if lightweight.
   - Role-specific profile tables only when domain attributes diverge significantly (e.g., Seller listing count, Agent license number). Start with one `user_profile` plus JSONB `role_data` and split later if access patterns justify it.

5. Engagement / lead scoring (streaks, applied filter counts, interaction depth)
   Don’t bake scoring logic into transactional tables. Store raw behavioral events; compute score periodically and persist to a `lead_scores` (or `user_engagement_snapshots`) table:
   - user_id, score, components JSONB (e.g. `{ "streak":5, "filter_depth":0.73, "refinements":12 }`), computed_at
   - Optionally keep only latest + daily history.
   Applied filter usage: either
   - Aggregate incrementally in a `filter_usage_stats` table (user_id, filter_key, count, last_used_at)
   - Or derive from `interaction_events` with a nightly/materialized view.

6. Different tables per role?
   Only if:
   - Different CRUD lifecycles.
   - Different security boundaries.
   - Many null columns if merged.
   Start simple: shared user + optional specialized profile tables later.

7. Aggregate all four (search_queries, user_sessions, conversation_messages, facet_suggestions) into one table?
   Pros:
   - Simplifies insertion path (always write one event).
   - Uniform auditing & chronological replay.
   - Easier multi-channel extension (add channel field).
   Cons:
   - Larger single hot table → indexing & partition strategy required earlier.
   - Access patterns (e.g. “fetch active session quickly”) need derived/materialized view or denormalized session table anyway.
   Recommendation: Use an Event Log (interaction_events) + Small Summary Tables (session_state, latest_search). Don’t force absolutely everything into one if you need O(1) lookups for “current active search”.

## 🧱 Revised Scalable Schema (Recommended Hybrid)

### Core Identity (Merged)
users
- id (UUID PK)
- external_platform_id TEXT (Telegram id)
- platform ENUM(telegram, web, fb)
- primary_role TEXT
- roles TEXT[] (future multi-role)
- locale TEXT
- timezone TEXT
- preferences JSONB DEFAULT '{}'
- metadata JSONB DEFAULT '{}'
- created_at, updated_at

### Session Snapshot (Fast Access)
session_state
- user_id (PK)
- active_search_id UUID NULL
- last_agent_used TEXT
- context_summary JSONB / TEXT
- current_filters JSONB
- pagination_state JSONB
- channel TEXT
- last_interaction_at timestamptz
- version INT

(Think of this as the quick snapshot you now keep in-memory—persisted.)

### Event Log (Single Source of Truth)
interaction_events
- id BIGSERIAL PK (DB phase) / UUID client-side (Phase 1 models)
- user_id UUID/FK (Phase 1: stored as string in JSON adapter)
- channel ENUM(telegram, web, fb)
- event_type ENUM(… as above …)
- agent_used TEXT NULL
- raw_text TEXT NULL
- normalized_text TEXT NULL
- sentiment_label TEXT NULL
- sentiment_score NUMERIC NULL
- extracted_keywords JSONB NULL
- extracted_facets JSONB NULL
- applied_filters JSONB NULL
- payload JSONB NULL
- related_search_id UUID NULL
- experiment_id TEXT NULL (reserved)
- created_at timestamptz DEFAULT now()
Indexes (DB phase): (user_id, created_at DESC), (channel, created_at DESC), (event_type, created_at DESC), GIN(extracted_facets)

### (Deferred) Search Sessions
Not persisted initially. Derivable from sequences of:
- search_query + filter_applied + recommendation_shown events scoped by `related_search_id`.
We keep a Pydantic `SearchSession` model (for future enablement) but do not create a storage adapter yet.

### Facet Suggestions
Captured ONLY as events (`facet_suggestion`, `facet_chosen`). No dedicated table.

### Aggregations / Analytics (Deferred Creation)
lead_scores (Phase 1: in-memory / JSON; DB later)
- user_id PK (latest only pattern) | score NUMERIC | components JSONB | updated_at

engagement_daily (Phase 2+ job derived)
- user_id, date PK | messages_in | searches | refinements | streak_day_count

filter_usage_stats (Only if ad-hoc queries become expensive) – derive initially.

### (Deferred) STT QA (Keep Out of Main Schema Initially)
Store artifacts as:
- /analytics/stt/YYYY-MM-DD/run_<hash>/summary.json
- Later (if needed) ml_test_runs table.

## 🎯 Mapping Old → New

| Old Table Idea | New Placement |
|----------------|---------------|
| search_queries | search_sessions (or derived from interaction_events) |
| user_sessions  | session_state |
| conversation_messages | interaction_events (event_type=message_in/message_out) |
| facet_suggestions | facet_suggestion_events OR interaction_events (facet_suggestion / facet_chosen) |
| stt_* | External artifacts (defer DB) |

## 🔄 Data Flow (Simplified)

1. User sends message → event: message_in.
2. Orchestrator classifies → event: intent_routed (optional).
3. Search executed → event: search_query (with extracted_facets, applied_filters) + create/attach search_session row.
4. Results shown → event: message_out (payload: listing ids).
5. User taps “Next Page” → event: filter_applied (only if filters changed) or pagination event (you can decide).
6. Facet suggestion displayed → event: facet_suggestion.
7. User accepts suggestion → event: facet_chosen (applied_filters updated).
8. Nightly job computes lead score → row in lead_scores.

## 📊 Lead Scoring Data Availability

You’ll have:
- Frequency (messages_in count per day)
- Depth (number of filter refinements per search_session)
- Commitment (streak_day_count from engagement_daily)
- Exploration vs focus (diversity of cities / property types from extracted_facets)
- Conversion proxies (future: saved favorites, requests for agent contact)

All computable from interaction_events + search_sessions.

## 🧪 Keyword / Facet Strategy Alignment
Since the goal is “record only meaningful data,” the event log stores:
- normalized text
- extracted keywords & facets
You can enforce a retention policy: raw_text nullable after N days (set to NULL or hashed) once extraction is validated.

## 🧵 Multi-Channel Readiness
Add `channel` to interaction_events & session_state now → future Web UI or FB integration requires only a new adapter.

## ⚖️ Single Table vs Many — Decision Guidance

| Strategy | Pros | Cons | When to Choose |
|----------|------|------|----------------|
| Separate tables (original) | Simpler mental model per feature | More joins, redundancy | Small scope, low complexity |
| Unified event log only | Flexible, time-ordered, easy replay | Query complexity for “current state” | Event-sourced mindset, analytics heavy |
| Hybrid (Recommended) | Best of both: clean active lookups + full history | Slightly more code (write event + maybe update snapshot) | You want performance + analytics + future ML features |

## 🚀 Phase 1 Scope – IMPLEMENTED / IN PROGRESS
Status legend: ✔ done, 🔄 in-progress, ⏳ pending

1. Ports defined (`interfaces.py`) ✔
2. JSON/JSONL adapters (`json_adapters.py`) ✔
3. Orchestrator emits `message_in` / `message_out` (minimal) ✔
4. Event / session / engagement Pydantic models ✔
5. Deterministic extractor hook ⏳ (next – to populate normalized_text & extracted_*)
6. Real-time engagement service (JSON adapter) 🔄 (port ready; tracking logic to add)
7. Sentiment placeholder (rule-based or stub) ⏳
8. Pagination refinements recorded (partial via message events) 🔄
9. Replay / dev script (generate engagement tallies) ⏳

NEXT MICRO-STEPS:
- Add `EventIngestionService` to centralise enrichment (normalisation + sentiment + engagement update + write events + update session snapshot).
- Extend orchestrator to emit `search_query` / `filter_applied` once search agent produces structured output (requires minor agent contract tweak).
- Add unit tests for JSON adapters (append & retrieval, lead score upsert, session upsert).

## 📌 Decisions Log
- DAU < 1000 → no partitioning in Phase 1.
- Retention: keep raw_text until post-MVP (no anonymization yet).
- Lead score: real-time (latest only snapshot).
- Future roles: separate authenticated web portal (channel field future-proofs correlation).
- Multi-language: not required now.
- Channel filtering: required → composite index planned for DB phase.
- experiment_id reserved (nullable) for future A/B.

## 🧭 Recommendation Summary

- Drop STT tables for now → use artifact storage; revisit if recurring automated evaluation emerges.
- Move toward a Hybrid Event Model:
  - Add `interaction_events`, `session_state`, `search_sessions`.
  - Defer facet_suggestion_events unless suggestion payload becomes heavy or frequently queried separately.
- Add analytics/aggregation tables only when scoring logic lands (don’t pre-maturely optimize).
- Support roles via `users.roles` + optional profile expansion later.
- Enforce structured enrichment early (extracted_facets mandatory for search_query events) to reduce future migration churn.

This document is now authoritative for Phase 1 implementation. Further changes: append under a new heading `CHANGELOG` with date + rationale.

END OF FILE