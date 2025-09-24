# Service Enrichment Integration Plan
*Smart Property Search Enhancement with Location-Based Services*

## 🎯 Project Overview
Integrate the new Service Search API (`/listing/services/`) into the existing LangGraph-based property search system to provide intelligent location-based service information that enhances property recommendations based on user preferences.

## 🎪 User Experience Goals
- **Smart Defaults**: Automatically show relevant services based on user's location_priority preferences
- **Progressive Disclosure**: Compact summary line + detailed view on demand  
- **User Control**: Let users choose search radius and toggle service visibility
- **Enhanced Ranking**: Boost properties near preferred service types
- **Graceful Performance**: 3-second timeout with loading states

## 🏗️ Technical Architecture Strategy
- **Modular Design**: Add ServiceAPIService alongside PropertyAPIService
- **Non-Disruptive**: Enhance existing SearchAgent without breaking current workflows
- **Dual Storage**: Database persistence + session caching for performance
- **User-Driven**: Services only shown when user cares about location_priority
- **Scalable Structure**: Small, focused modules that integrate cleanly

---

## 📋 Implementation Steps

### **Step 1: Service API Client Foundation**
**Status**: ⏳ Pending
**Duration**: 1 hour
**Priority**: High

**Technical Description**: 
Create the ServiceAPIService client following the same patterns as PropertyAPIService. Build Pydantic models for service data and establish the basic API communication layer.

**Files to Create**:
- `src/services/service_api_client.py` - Main service API client
- `src/models/service.py` - Service data models and schemas  
- `tests/unit/test_service_api_client.py` - Unit tests for API client

**GitHub Copilot Prompt**:
```
Create a ServiceAPIService client for the SmartHome Telegram bot that mirrors the PropertyAPIService pattern. Include:

1. Create src/services/service_api_client.py with:
   - ServiceAPIService class following PropertyAPIService patterns
   - Async HTTP client using aiohttp
   - Error handling with APIServiceError, APIConnectionError
   - Methods: search_services(), get_nearby_services(), get_services_by_type()
   - URL: http://localhost:8000/listing/services/
   - Support filters: service_type, latitude, longitude, radius_km, city, state

2. Create src/models/service.py with:
   - Service model (id, name, service_type, latitude, longitude, address, etc.)
   - ServiceResponse model (count, results list)
   - ServiceSearchFilters model for query parameters
   - Integration with existing Address model

3. Create tests/unit/test_service_api_client.py with:
   - Mock API responses for all service types
   - Test error handling and timeouts
   - Test filter parameter conversion

Follow existing patterns: structured logging, type hints, async/await, proper error handling.
Use the existing Settings class for configuration and follow the project's coding standards.
```

**Integration Points**:
- Use existing `Settings` class for API base URL configuration
- Follow existing error handling patterns from `PropertyAPIService`
- Integrate with existing logging system using structlog

**Success Criteria**:
- ✅ ServiceAPIService can fetch all 5 service types successfully
- ✅ Error handling gracefully handles API failures
- ✅ Unit tests achieve 90%+ coverage
- ✅ Follows existing code patterns exactly

---

### **Step 2: Service Enrichment Core Logic**
**Status**: ⏳ Pending  
**Duration**: 1.5 hours
**Priority**: High

**Technical Description**:
Create the core service enrichment logic that analyzes user preferences and fetches relevant services. This module handles the business logic of determining which services to fetch based on user's location_priority preferences.

**Files to Create**:
- `src/agents/tools/service_enrichment_tool.py` - Core enrichment logic
- `src/agents/services/service_enrichment_manager.py` - Service coordination
- `tests/unit/test_service_enrichment.py` - Enrichment logic tests

**GitHub Copilot Prompt**:
```
Create service enrichment tools for the PropertySearchAgent. Include:

1. Create src/agents/tools/service_enrichment_tool.py with:
   - enrich_properties_with_services() function
   - User preference analysis (location_priority -> service_types mapping)
   - Batch service fetching for multiple properties
   - Service scoring and ranking logic
   - Compact summary generation ("🏫 2 schools, 🚇 1 station within 1km")

2. Create src/agents/services/service_enrichment_manager.py with:
   - ServiceEnrichmentManager class
   - Preference mapping: schools->education, transit->transport, amenities->commercial
   - Radius management with user defaults
   - Performance optimization (batch requests, timeouts)
   - Session caching integration

3. Create tests/unit/test_service_enrichment.py with:
   - Test preference mapping accuracy
   - Test service fetching and scoring
   - Test performance requirements (3-second timeout)
   - Test compact summary formatting

Mapping rules:
- location_priority="schools" -> service_type="education"  
- location_priority="transit" -> service_type="transport"
- location_priority="amenities" -> service_type="commercial"
- location_priority="quiet" -> service_type="leisure" (parks)

Default radius: 2km, user can override. Max 3-second processing time per enrichment.
```

**Integration Points**:
- Integrate with existing `UserPreferences` model 
- Use existing `PropertyAPIService` patterns for consistency
- Connect to the new `ServiceAPIService` from Step 1

**Success Criteria**:
- ✅ Correctly maps user preferences to service types
- ✅ Fetches services within 3-second timeout
- ✅ Generates accurate compact summaries
- ✅ Handles missing location data gracefully

---

### **Step 3: SearchAgent Integration**
**Status**: ⏳ Pending
**Duration**: 1 hour  
**Priority**: High

**Technical Description**:
Integrate service enrichment into the existing PropertySearchAgent workflow. Add optional service enrichment step after property search that respects user preferences and provides enhanced results.

**Files to Modify**:
- `src/agents/search_agent.py` - Add enrichment workflow step
- `src/agents/schemas/search_schemas.py` - Extend with service data

**GitHub Copilot Prompt**:
```
Integrate service enrichment into the existing PropertySearchAgent. Include:

1. Modify src/agents/search_agent.py:
   - Add _enrich_with_services() workflow node after _execute_property_search
   - Add conditional edge: only enrich if user has location_priority preference
   - Integrate ServiceEnrichmentManager
   - Update _format_search_response to include service summaries
   - Add "Show nearby services" button to response
   - Maintain existing workflow performance

2. Update src/agents/schemas/search_schemas.py:
   - Add service_enrichment field to SearchResponse
   - Add ServiceEnrichmentData model  
   - Add enrichment metadata (processing_time, service_count, radius_used)
   - Maintain backward compatibility

Implementation rules:
- Only enrich when user has location_priority in preferences
- Add enrichment as optional workflow node (can be skipped)
- Include compact service summary in formatted_message
- Add inline keyboard button for detailed service view
- Respect 3-second timeout, skip on failure
- Log enrichment performance metrics

Follow existing LangGraph patterns and maintain all current functionality.
```

**Integration Points**:
- Preserve existing SearchAgent workflow completely
- Use existing `UserPreferences` for preference detection
- Integrate with existing response formatting patterns

**Success Criteria**:
- ✅ Enrichment only runs when user cares about location
- ✅ Existing search workflow unchanged and unbroken
- ✅ Service summaries appear in property results naturally  
- ✅ Performance impact under 200ms when services cached

---

### **Step 4: Interactive Service Details**
**Status**: ⏳ Pending
**Duration**: 1 hour
**Priority**: Medium

**Technical Description**:
Create detailed service view functionality activated by user button clicks. Build the callback handler and detailed formatting for when users want to see full service information.

**Files to Create**:
- `src/handlers/callbacks/service_details_handler.py` - Service detail callbacks
- `src/agents/tools/service_formatting_tools.py` - Service display formatting

**Files to Modify**:
- `src/handlers/callbacks/navigation.py` - Register service detail callbacks

**GitHub Copilot Prompt**:
```
Create interactive service details system for property results. Include:

1. Create src/handlers/callbacks/service_details_handler.py:
   - ServiceDetailsHandler class
   - handle_service_details_callback() method
   - Parse callback data: service_details:<property_id>:<radius>
   - Fetch and format detailed service information
   - Generate response with service list and distances
   - Add "Back to properties" navigation button

2. Create src/agents/tools/service_formatting_tools.py:
   - format_detailed_services() function
   - Service distance calculations and sorting
   - Rich formatting with service type icons
   - Category grouping (🏫 Schools, 🚇 Transit, etc.)
   - Add Google Maps links for service locations

3. Update src/handlers/callbacks/navigation.py:
   - Register service_details_ callback pattern
   - Route to ServiceDetailsHandler
   - Maintain existing callback routing structure

Format example:
🏫 **Schools within 2km:**
• Lincoln Elementary - 0.8km
• Roosevelt High School - 1.2km

🚇 **Transit within 2km:**  
• Main St Station - 0.5km

Include navigation back to property results and error handling for API failures.
```

**Integration Points**:
- Follow existing callback handler patterns
- Use existing navigation routing system
- Integrate with session caching from Step 2

**Success Criteria**:
- ✅ Detailed view accessible from property results
- ✅ Services grouped by type with accurate distances
- ✅ Navigation maintains conversation context
- ✅ Graceful handling of API errors

---

### **Step 5: Enhanced Property Ranking**
**Status**: ⏳ Pending
**Duration**: 1 hour
**Priority**: Medium

**Technical Description**:
Implement property ranking enhancement based on service proximity. Create scoring algorithms that boost properties near user's preferred service types while maintaining existing ranking factors.

**Files to Create**:
- `src/agents/ranking/service_scoring.py` - Service proximity scoring
- `src/agents/ranking/ranking_manager.py` - Combined ranking orchestrator

**Files to Modify**:
- `src/agents/search_agent.py` - Integrate ranking enhancement

**GitHub Copilot Prompt**:
```
Create property ranking enhancement based on service proximity. Include:

1. Create src/agents/ranking/service_scoring.py:
   - ServiceProximityScorer class
   - calculate_service_score() method based on user preferences
   - Distance-based scoring (closer = higher score)
   - Service type weighting based on location_priority
   - Normalize scores to 0-1 range for consistency

2. Create src/agents/ranking/ranking_manager.py:
   - RankingManager class to coordinate all ranking factors
   - combine_rankings() method (property score + service score)
   - Configurable weights: base_property_weight=0.7, service_weight=0.3
   - re_rank_properties() method for SearchAgent integration

3. Update src/agents/search_agent.py:
   - Add optional _enhance_ranking() workflow node
   - Integrate RankingManager after service enrichment
   - Maintain original ranking when user has no location preferences
   - Add ranking explanation to response metadata

Scoring rules:
- location_priority="schools": education services get 2x weight
- location_priority="transit": transport services get 2x weight  
- Base distance scoring: score = max(0, 1 - (distance_km / max_radius))
- Final property score = (original_score * 0.7) + (service_score * 0.3)

Only apply service ranking when user has location_priority preferences.
```

**Integration Points**:
- Work with existing property scoring systems
- Integrate with service enrichment from previous steps
- Use existing UserPreferences for weight determination

**Success Criteria**:
- ✅ Properties near preferred services rank higher
- ✅ Ranking enhancement only when user cares about location
- ✅ Original ranking preserved when no location preferences
- ✅ Ranking explanation available in response metadata

---

### **Step 6: Database Integration & Caching**
**Status**: ⏳ Pending
**Duration**: 1 hour  
**Priority**: Medium

**Technical Description**:
Implement dual storage strategy with database persistence for services data and session-based caching for performance. Create database models and caching layer for optimal performance.

**Files to Create**:
- `src/models/service_cache.py` - Service caching models
- `database/migrations/add_service_cache_table.py` - Database migration

**Files to Modify**:
- `src/services/service_api_client.py` - Add caching layer
- `src/agents/services/service_enrichment_manager.py` - Integrate caching

**GitHub Copilot Prompt**:
```
Create dual storage strategy for service data with database + session caching. Include:

1. Create src/models/service_cache.py:
   - ServiceCache SQLAlchemy model
   - Fields: id, property_id, latitude, longitude, radius_km, service_data (JSON), created_at, expires_at
   - SessionServiceCache in-memory model for per-conversation caching
   - Cache key generation based on location + radius + service_types

2. Create database/migrations/add_service_cache_table.py:
   - Migration to create service_cache table
   - Indexes on property_id, latitude/longitude, expires_at
   - JSON column for service_data storage

3. Update src/services/service_api_client.py:
   - Add check_cache() and store_cache() methods
   - Cache TTL: 6 hours for database, 30 minutes for session
   - Cache invalidation strategies

4. Update src/agents/services/service_enrichment_manager.py:
   - Integrate session-based caching
   - Cache management (clear on session end)
   - Performance monitoring and cache hit metrics

Cache strategy:
- Session cache: Fast lookup for same conversation
- Database cache: Persistent across conversations  
- TTL: 6 hours DB, 30 minutes session
- Cache key: f"{lat:.3f}_{lon:.3f}_{radius}_{service_types_hash}"

Follow existing database patterns and use SQLAlchemy models.
```

**Integration Points**:
- Use existing database connection patterns
- Follow existing SQLAlchemy model conventions  
- Integrate with existing session management

**Success Criteria**:
- ✅ Service data cached efficiently in database
- ✅ Session cache provides sub-100ms lookups
- ✅ Cache invalidation works correctly
- ✅ Database migration runs successfully

---

### **Step 7: User Control & Settings**
**Status**: ⏳ Pending
**Duration**: 1 hour
**Priority**: Low

**Technical Description**:
Add user control interface for service enrichment settings. Allow users to customize radius, toggle service visibility, and set service type preferences through interactive commands and settings.

**Files to Create**:
- `src/handlers/commands/service_settings_handler.py` - Service settings commands
- `src/agents/conversation/service_preferences_manager.py` - Preference management

**Files to Modify**:
- `src/models/user_profile.py` - Add service preference fields

**GitHub Copilot Prompt**:
```
Create user control interface for service enrichment settings. Include:

1. Create src/handlers/commands/service_settings_handler.py:
   - ServiceSettingsHandler class
   - /services command to show current settings
   - /set_radius command with distance options (1km, 2km, 3km, 5km)
   - /toggle_services command to enable/disable enrichment
   - Interactive buttons for quick settings changes

2. Create src/agents/conversation/service_preferences_manager.py:
   - ServicePreferencesManager class
   - update_service_radius() method
   - toggle_service_enrichment() method
   - get_user_service_preferences() method
   - Preference validation and defaults

3. Update src/models/user_profile.py:
   - Add service_enrichment_enabled (default: True)
   - Add preferred_service_radius_km (default: 2)
   - Add custom_service_types (JSON list)
   - Migration for new fields

Commands:
/services - Show current service settings
/set_radius - Choose search radius (1-5km)
/toggle_services - Enable/disable service enrichment

Settings stored per user, applied to all future searches.
Follow existing command handler patterns and user profile structure.
```

**Integration Points**:
- Follow existing command handler patterns
- Use existing UserProfile model structure
- Integrate with existing preference management

**Success Criteria**:
- ✅ Users can control service enrichment settings
- ✅ Settings persist across conversations
- ✅ Commands follow existing bot command patterns
- ✅ Default settings work well for most users

---

### **Step 8: Performance Optimization & Monitoring**
**Status**: ⏳ Pending
**Duration**: 45 minutes
**Priority**: Low

**Technical Description**:
Add performance monitoring, logging, and optimization for the service enrichment system. Ensure the feature enhancement doesn't impact existing bot performance.

**Files to Create**:
- `src/monitoring/service_performance_monitor.py` - Performance tracking
- `tests/performance/test_service_enrichment_performance.py` - Performance tests

**Files to Modify**:
- `src/agents/services/service_enrichment_manager.py` - Add monitoring

**GitHub Copilot Prompt**:
```
Add performance monitoring and optimization for service enrichment. Include:

1. Create src/monitoring/service_performance_monitor.py:
   - ServicePerformanceMonitor class
   - Track enrichment processing time, cache hits, API calls
   - Monitor service API response times
   - Alert on performance degradation (>3 second processing)
   - Generate performance reports and metrics

2. Create tests/performance/test_service_enrichment_performance.py:
   - Benchmark service API calls under load
   - Test cache performance with various scenarios
   - Validate 3-second timeout enforcement
   - Test concurrent service enrichment requests

3. Update src/agents/services/service_enrichment_manager.py:
   - Add performance monitoring integration
   - Log timing metrics for all operations
   - Implement graceful degradation on slow API
   - Add circuit breaker pattern for service API failures

Performance targets:
- Service enrichment: <300ms when cached, <3s when not
- Cache hit rate: >80% after initial warmup
- API timeout: 3 seconds maximum
- No impact on existing search performance

Follow existing monitoring patterns and use structured logging.
```

**Integration Points**:
- Use existing structured logging system
- Follow existing performance testing patterns
- Integrate with existing monitoring infrastructure

**Success Criteria**:
- ✅ Performance metrics tracked and logged
- ✅ Service enrichment doesn't slow existing features
- ✅ Graceful degradation when services are slow
- ✅ Performance tests validate requirements

---

## 🎯 Success Criteria & Validation

### **Phase 1 Complete (Steps 1-4)**:
- ✅ Service enrichment works for users with location preferences
- ✅ Compact service summaries appear in property results
- ✅ Detailed service view accessible via button
- ✅ Zero impact on existing search functionality
- ✅ 3-second timeout respected consistently

### **Phase 2 Complete (Steps 5-8)**:
- ✅ Properties ranked based on service proximity
- ✅ Database caching reduces API calls by 80%+
- ✅ User control over enrichment settings
- ✅ Performance monitoring shows no degradation

### **User Experience Validation**:
- 🏠 User with "schools" preference sees school counts automatically
- 🚇 User with "transit" preference sees transport summaries
- 🔍 "Show nearby services" button provides detailed view
- ⚙️ Users can customize radius and toggle features
- ⚡ Service enrichment feels instant (<300ms cached)

---

## 📝 Commit Strategy

Each step includes specific commit points:
- **Step 1-2**: `feat: add service API client and enrichment foundation`
- **Step 3-4**: `feat: integrate service enrichment into search workflow`  
- **Step 5-6**: `feat: add service-based ranking and caching`
- **Step 7-8**: `feat: add user controls and performance monitoring`

**Recommended Approach**: Complete 2 steps per session, test thoroughly before proceeding
**Testing Strategy**: Unit tests for each component + integration tests for workflow
**Rollback Safety**: Each step is independently revertible

---

## 🚀 Future Enhancement Opportunities

- **Service Reviews**: Integrate service ratings and reviews
- **Route Planning**: Walking/driving time to services
- **Service Notifications**: Alert when new services open nearby
- **ML Recommendations**: Learn user service preferences over time
- **Map Integration**: Visual service display on property maps

---

*This plan provides a complete roadmap for intelligently integrating location-based services into the property search experience while maintaining system performance and user control.*