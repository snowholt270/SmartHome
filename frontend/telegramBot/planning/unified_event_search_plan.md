## Unified Event, Search Intelligence & Conversation Enrichment Plan

Status: DRAFT (initial scaffold) – will evolve as phases complete.



Important: No more Mock or Dummy. 

Always use: "gemma-3-27b-it"
API KEY: `frontend/telegramBot/.env`

```
import google.generativeai as genai


genai.configure(api_key=google_api_key)

# Initialize the Gemma 3 model
# You might need to specify a particular Gemma 3 model version, e.g., 'gemma-3-12b'
model = genai.GenerativeModel('gemma-3-27b-it') 

# Generate text from a text prompt
prompt = "Hi, How are you?"
response = model.generate_content(prompt)

# Print the generated text
print(response.text) 
```


---
### 0. Guiding Principles
1. Incremental delivery: each phase deployable & reversible.
2. Strict contracts: Events are append-only; enrichment never mutates originals.
3. Deterministic first, probabilistic second (LLM augments, never blocks core UX).
4. Observable from day one (structured logs + replay harness).
5. Cost-aware: local deterministic extractors before invoking LLM.
6. Privacy & compliance: redact PII pre-persist; LLM calls pass only minimal field set.

---
### 1. Current Baseline Snapshot
Already in place:
- Orchestrator emits message_in / message_out events (JSONL adapter).
- Session caching + pagination + Adjust Filters callback.
- Pydantic event models & storage interfaces (JSON adapters placeholder for future DB backend).

Gaps:
- No ingestion pipeline abstraction (direct write only).
- No replay / hydration service.
- No deterministic facet / keyword extractor.
- No dynamic facet suggestion engine.
- No engagement scoring signals captured beyond raw events.
- No migration path to Postgres event + snapshot tables.

---
### 2. Target Data Architecture (Hybrid)
Layers:
1. Raw Event Log (append-only JSONL → Postgres table later) – canonical source.
2. Session Snapshot Table – latest aggregate per user/session (fast read path).
3. Derived / Analytics Tables – engagement_summary, facet_popularity, search_intent_summary.
4. Offline Replay & Enrichment Jobs – rebuild snapshots, recompute features.

Event Categories (extensible):
- message_in, message_out, search_executed, pagination, filter_adjusted,
	facet_suggested, recommendation_shown, voice_transcribed, sentiment_extracted, sentiment_signal_updated, error, system_diagnostic.

---
### 3. Event Contract (Incremental Extensions)
Base Fields (all events):
`event_id, ts_utc, user_id, session_id, type, agent, version, payload(dict)`

Additions by type (examples):
- search_executed: filters_before, filters_after, result_count, latency_ms
- facet_suggested: suggestion_set_id, facets(list), strategy(det|llm|hybrid)
- voice_transcribed: audio_secs, stt_model, transcript_chars
- recommendation_shown: listing_ids, strategy, rank_features

Versioning Strategy:
- `version` in each event; schema evolution through additive payload keys.
- Breaking changes trigger new event type suffix (e.g., search_executed_v2) only if necessary.

---
### 4. Schema Linkage (How This Plan Maps to Physical Tables)
The file `schema_planning.md` is the authoritative low-level data schema reference (table & column design). This unified plan is the behavioral & phased delivery roadmap. They are linked as follows:

Concept → Physical Representation (from `schema_planning.md`):
- Raw Event Log (Section 2 here) → `interaction_events` table (hybrid model) – each event category here maps to an `event_type` enum/value.
- Session Snapshot Table → `session_state` table (fast lookup of current filters, pagination_state, last_agent_used, rolling sentiment, etc.).
- Engagement Signals (Phase 5) → Engagement metrics stored in `session_state` table as JSONB fields (no separate table).
- Derived Analytics (facet_popularity, search_intent_summary) → future materialized views or derived tables listed under “Aggregations / Analytics” in `schema_planning.md` (deferred until after Phase 6).
- Sentiment Signals (Phase 2B) → Columns `sentiment_label`, `sentiment_score` in `interaction_events` PLUS aggregated rolling values persisted in `session_state`.
- Facet Suggestions (Phase 3) → `interaction_events` rows with `event_type` = `facet_suggested` and user acceptance as `facet_chosen` (no separate table per schema decisions).
- LLM Enrichment (Phase 4) → Additional events (`llm_enrichment`) and additive JSON keys in `interaction_events.payload` (schema is additive; no new table).
- Replay Foundations (Phase 1) → Ability to rebuild `session_state` solely from ordered `interaction_events`.

Why the schema details were not repeated here:
- Avoid duplication & drift. Behavioral plan references concepts; structural file handles concrete columns/indexes.
- Easier evolution: schema changes update one file; this plan remains stable unless a concept boundary changes.

When to edit which file:
- Adding a NEW EVENT TYPE → Update BOTH: list it under Event Categories here, then add its structural mapping / needed columns in `schema_planning.md` if new persisted attributes are required.
- Adding a NEW TABLE or INDEX → Update ONLY `schema_planning.md`; optionally add a brief pointer in Section 3A here if it’s part of a new concept stage.
- Adjusting delivery sequence or phases → Update THIS plan only.

Planned cross-reference maintenance:
- Each time a phase completes, append a short CHANGELOG note referencing any schema PR IDs that touched physical tables.

Upcoming additions (not yet in `schema_planning.md` explicitly):
- `sentiment_signal_updated` events (reuse existing sentiment columns; no new columns needed initially).
- `facet_suggested` / `facet_chosen` enumerated values (ensure they are present in event_type enum on migration when created).

Integrity Checks To Enforce (future CI):
1. Every event type declared in Section 2 / 3 is enumerated in backend enum / validation list.
2. No orphaned snapshot fields: each `session_state` JSON field must be derivable from replay.
3. Additive-only migration rule: removing a column requires deprecation window & replay compatibility review.

Summary: Think of `unified_event_search_plan.md` as the WHY/WHEN and `schema_planning.md` as the WHERE/WHAT (columns & tables). This section ties them so implementation can proceed without ambiguity.

---
### 5. Phased Implementation Roadmap

PHASE 1 – Infrastructure & Replay Foundations
1. Introduce EventIngestionService abstraction (fan-out sinks; current JSONL default).
2. Implement ReplayService: stream events → rebuild SessionSnapshot in memory.
3. Add minimal metrics counters (counts by type, errors) + health endpoint (internal).
4. Unit tests: ingestion, replay idempotence, snapshot reconstruction determinism.

Exit Criteria: Can delete snapshots and deterministically rebuild from raw log (<= O(n)).

PHASE 2 – Deterministic Extraction Layer
1. KeywordExtractor (rule-based):
	- Tokenize -> lowercase -> remove stopwords -> keep nouns/numbers.
2. FacetExtractor (deterministic):
	- Map tokens → known facet domains (city, property_type, price_range, bedrooms).
3. Emit new event types: facets_extracted (det), keywords_extracted.
4. Extend orchestrator pipeline to attach extracted facets to search executions.
5. Tests: precision on curated utterance fixtures; ensure no regression in latency budget (<15ms local).

Exit Criteria: 80%+ recall on controlled test set for core facets without LLM.

PHASE 2B – LLM Sentiment & Tone Signal (Gemma-3-27b-it)

**Important: No more Mock or Dummy. Always use "gemma-3-27b-it" API.**

1. SentimentExtractor (Gemma-3-27b-it via google.generativeai):
   - Direct API calls to gemma-3-27b-it model for sentiment analysis
   - Output: polarity_score, compound bucket (very_neg, neg, neutral, pos, very_pos)
   - Enhanced emotion detection (confused, urgent, delighted, frustrated) beyond basic polarity
2. Implementation using google.generativeai SDK:
   ```python
   import google.generativeai as genai
   genai.configure(api_key=google_api_key)
   model = genai.GenerativeModel('gemma-3-27b-it')
   ```
3. Emit sentiment_extracted events with LLM-derived scores + normalized bucket.
4. Snapshot updater aggregates rolling sentiment (EWMA) + emotion flags.
5. Emit sentiment_signal_updated when bucket shift magnitude > threshold.
6. Tests: API integration validation, response parsing, fallback handling.

Exit Criteria: Gemma-powered sentiment present in session snapshot; engagement tracking can consume LLM sentiment features.

PHASE 3 – Dynamic Facet Suggestion Engine (Baseline)
1. FacetSuggestionService (deterministic scoring): frequency + recency weighted.
2. Suggest top-N (configurable) unused but relevant facets after each search_executed.
3. Emit facet_suggested events + show inline buttons (batch under 6 for UX).
4. Feedback capture: button chosen vs ignored (implicit negative after timeout?).
5. Tests: ranking stability, no duplicate facet suggestions inside a session.

Exit Criteria: Suggestions appear contextually and selecting one re-runs search with facet applied.

PHASE 4 – LLM Augmentation (Gemma-3-27b-it Direct)

**Important: No more Mock or Dummy. Always use "gemma-3-27b-it" API.**

1. LLMKeywordRefiner: uses gemma-3-27b-it to refine deterministic outputs, proposes adds/drops (bounded diff size).
2. LLMFacetAugmentor: gemma-3-27b-it proposes related facets (e.g., infers city from neighborhood mention).
3. Implementation using google.generativeai SDK:
   ```python
   import google.generativeai as genai
   genai.configure(api_key=google_api_key)  
   model = genai.GenerativeModel('gemma-3-27b-it')
   ```
4. Guardrails:
	- Temperature low, max tokens small.
	- Reject hallucinated facets not in allowed registry.
5. Emit llm_enrichment event with accepted vs rejected proposals.
6. Feature flag controls activation (enabled by default for production use).

LLMEmotionClassifier (Phase 4 Extension): 
- Gemma-3-27b-it adds nuanced emotions (confused, urgent, delighted) beyond polarity.
- Emits sentiment_extracted_v2 with emotion_labels (multi-label) + confidence.
- Strict allow-list of labels; uses gemma-3-27b-it for all emotion classification.

Exit Criteria: Gemma LLM path increases accepted facet coverage > deterministic baseline by measurable margin with <5% noise (false facet rate).

**PHASE 4 INTEGRATION NOTE**: 
Phase completion includes both:
- ✅ **Component Implementation**: Build and test LLM services in isolation
- ✅ **Orchestrator Integration**: Connect components to user request flow
- ✅ **Response Contract**: Include enrichment context in orchestrator responses  
- ✅ **Production Readiness**: Feature flags, graceful degradation, monitoring

*Lesson Learned: Future phases should explicitly separate "implementation" vs "integration" milestones.*

PHASE 5 – Engagement Score & Signals
1. Define engagement features: session_length, distinct_facets_applied, dwell_time_estimate, suggestion_accept_rate, voice_usage.
2. Compute incrementally in SnapshotUpdater; emit engagement_score_updated when material delta.
3. Persist engagement metrics to session_state (no separate lead scoring table needed).
4. Tests: feature calc correctness, engagement tracking behavior validation.

Exit Criteria: Engagement scores visible in session snapshots via debugging endpoint / CLI inspection.

PHASE 6 – Postgres Migration
1. Create migrations: event_log (partition-friendly), session_snapshot.
2. Dual write: JSONL + Postgres (shadow) → verification job comparing row counts & sample hashes.
3. Switch read path to Postgres after consistency threshold met.
4. Archive rotation policy for JSONL (cold storage) + retention config.

Exit Criteria: All consumers read from Postgres; JSONL only as cold append & replay fallback.

PHASE 7 – Advanced Analytics & Replay Tooling
1. CLI: replay range, recompute snapshots, emit diff report.
2. Export feature vectors for future ML (recommendations, churn, personalization).
3. Session anomaly detection (simple z-score on event rates) -> anomaly_detected events.
4. Data quality dashboards (counts, null/empty payload ratios).

Exit Criteria: One-command full rebuild + quality report < acceptable time (documented benchmark).

---
### 6. Component Ownership & Interfaces
Services (new):
- EventIngestionService: ingest(event) -> persists & fan-out.
- ReplayService: load(events_iter) -> snapshots.
- ExtractionPipeline: run(message_in|search_executed) -> extracted facets/keywords.
- FacetSuggestionService: suggest(session_state) -> list[FacetSuggestion].
- LLMEnrichmentService: refine(deterministic_output) -> augmented using gemma-3-27b-it.
- EngagementService: update(session_state, event) -> engagement_metrics.
- MigrationVerifier: compare(shadow, primary) -> report.
- SentimentService: analyze(message_text) -> SentimentAnalysisResult using gemma-3-27b-it API (no fallback to deterministic).

**Important: All LLM services use "gemma-3-27b-it" via google.generativeai API.**

Registry / DI: lightweight service locator or constructor injection pattern (avoid globals).

---
### 7. Data Models (Pydantic – Incremental)
Additional Models:
- KeywordExtractionResult
- FacetExtractionResult { facets: list[FacetValue], strategy }
- FacetSuggestion { name, value, score, source }
- EngagementSnapshot { user_id, session_id, metrics, components }
 - SentimentAnalysisResult { polarity_compound, bucket, tone_flags(list[str]), model_version, source }

Keep models additive; never remove fields—deprecate via docstring.

---
### 8. Telemetry & Observability
Metrics (initial):
- events_ingested_total{type}
- extractor_latency_ms_bucket
- facet_suggestions_shown_total
- facet_suggestion_accept_rate
- llm_tokens_total / llm_calls_failed_total
- engagement_updates_total
 - sentiment_events_total{bucket}
 - sentiment_shift_magnitude_histogram
 - frustration_flag_sessions_total

Logging: structured JSON lines; correlate with event_id.

---
### 9. Performance Budgets
- Deterministic extraction < 15ms p95.
- Facet suggestion < 10ms p95.
- LLM enrichment (async) – never on critical synchronous path; results applied next turn.
- Snapshot update < 5ms incremental.

---
### 10. Testing Strategy Overview
Test Pyramid:
1. Unit: extractors, suggestion ranking, scoring.
2. Contract: event model validation, ingestion idempotence.
3. Integration: orchestrator -> event -> replay -> snapshot.
4. Replay determinism: golden dataset fixture hashed output.
5. A/B instrumentation: feature flag toggles, metric assertions.

Fixture Sets:
- Utterances: price-focused, location-focused, mixed constraints, noisy input.
- Edge: empty message, emoji only, long numeric sequences, ambiguous synonyms.

---
### 11. Risk & Mitigation
| Risk | Mitigation |
| ---- | ---------- |
| Event schema drift | Version + CI contract tests comparing sample payloads |
| LLM hallucinations | Allow-list facets; diff bound; reject unknown keys |
| Performance regression | Budget tests + profiling guardrail in CI |
| Duplicate events on replay | Idempotent snapshot rebuild using event_id set |
| Partial writes (crash mid-ingest) | Write-ahead temp file then atomic rename |
| Data skew / heavy user | Per-user shard or partition, enforce max session length window |
| Sentiment misclassification drives wrong UX | Use conservative thresholds; require multi-message confirmation for high-impact actions |
| Privacy leakage via raw text to LLM | Redact PII + optional hashing before LLM; local deterministic pass first |

---
### 12. Execution Queue (Immediate Next Tasks)
T0 (Today):
- Implement EventIngestionService abstraction & refactor orchestrator to use it.
- Add ReplayService (in-memory) + basic unit test.
- Add simple CLI (script) to rebuild snapshots from JSONL.

T1 (Next):
- Deterministic Keyword & Facet extractors + tests.
- Emit facets_extracted / keywords_extracted events.

T2:
- FacetSuggestionService + integrate with message_out pipeline.

T3:
- LLM augmentation scaffolding behind feature flag (no-op default).

---
### 13. Acceptance Criteria (Per Phase High-Level)
Defined inline above; summary table to be appended once Phase 1 lands.

---
### 14. Open Questions (Track & Resolve)
1. Session lifetime for analytics vs UX TTL – align or decouple? (Default: decouple; analytics can stitch sessions split by inactivity >30m.)
2. Should voice events be collapsed if transcript empty? (Likely yes, drop silent.)
3. Storage partition key – date vs user_id? (Proposal: date daily partitions + composite index user_id).
4. Engagement calculation window – real-time or periodic batch? (Initial: real-time incremental.)
5. Sentiment bucket granularity – 3 (neg/neu/pos) vs 5 (very_neg..very_pos)? (Default: 5 for analytics, collapse to 3 for UX decisions.)
6. Emotion taxonomy worth LLM cost? (Gather baseline accuracy delta first.)
7. Frustration escalation path – proactive human handoff threshold?

---
### 15. Documentation To Produce
- EVENT_TYPES.md (living reference)
- REPLAY.md (how to rebuild state)
- ENGAGEMENT.md (feature formulae & calculation notes)
- FACET_PIPELINE.md (deterministic + LLM augment flow)

---
### 16. Deferred / Future Enhancements
- Graph-based facet co-occurrence model.
- Personalized ranking model for suggestions.
- Real-time streaming to analytics warehouse.
- Multi-language facet normalization.
- Privacy redaction service (mask detected PII tokens).

---
### 17. Completion Definition (Full Plan)
All phases 1–7 shipped, metrics stable ≥2 weeks, replay rebuild < 10 min for 30-day horizon, engagement scoring driving at least one adaptive UX element (e.g., proactive suggestion threshold adjustment).

---
END OF PLAN (v0.1)