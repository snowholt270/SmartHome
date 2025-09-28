
Got it—here’s the plan I followed: review the `core_details` schema, run a grouped query against the live Postgres DB, and compile the property-type breakdown.

- **Property Type Totals**
  - Detached — 220
  - Townhouse — 212
  - Condo Apt — 197
  - Condo Townhouse — 186
  - Semi-Detached — 185

- **Distinct count:** 5 unique property types.
- **Data quality check:** no rows in `core_details` have a `NULL` or empty `property_type`.

I used `python manage.py inspectdb core_details` to confirm the schema and a short Django shell script to execute:
`SELECT property_type, COUNT(*) FROM core_details GROUP BY property_type ORDER BY COUNT(*) DESC;`.

Next step (optional): rerun that command if the dataset changes or if you need to drill into a specific type. Let me know how you’d like to proceed.






Thanks for the follow-up—here’s the path I took: reviewed the FastAPI routes in server.py, traced the property-search flow through the LangGraph nodes and tools, inspected how property types are handled, manually tested the `property_type__in` filter, and looked for any existing /listing/services integration.

- **AI Engine Endpoints**
  - All AI Engine APIs live in server.py, implemented with FastAPI decorators such as `@app.get("/health")`, `@app.post("/ai/generate")`, `/api/search-properties`, etc. (see roughly lines 315–1340).
  - To add a new endpoint you extend this module: import any dependencies, define a Pydantic request/response model if needed, and decorate an async function with the desired path. Existing routes show patterns for synchronous responses, streaming responses, dependency injection (`Depends(get_request_id)`), and error handling.

- **Property Search Flow**
  - External callers hit `/workflow`, `/workflow/v2`, or `/api/search-properties`; the request is converted into a `ConversationState` and passed into the LangGraph workflow defined in main_workflow.py.
  - The pipeline runs `parse_user_input` (LLM-based intent parsing) -> conditional enhancement -> `search_properties_node` in property_search.py.
  - That node maps state fields into `tool_params` and invokes `search_properties` from property_tools.py. The tool issues an async HTTP GET to the Django backend (`{settings.django_base_url}/listing/listings/`), aggregates the paginated response, and returns formatted Markdown.
  - The node parses that Markdown back into structured dictionaries, stores them on `state["properties"]`, then subsequent nodes (`filter_and_sort_properties`, recommendation nodes, response formatting) finalize the reply.

- **Mapping User Terms to Realtor Property Types**
  - No normalization layer currently exists: both the parser (input_parser.py) and `search_properties_node` pass through whatever `search_params["property_type"]` the LLM extracted.
  - To map colloquial terms to the five Realtor.ca types you observed (`Detached`, `Semi-Detached`, `Townhouse`, `Condo Apt`, `Condo Townhouse`), you’d need a mapping dictionary applied before `tool_params["property_type"]` is set. For example: `"house" → {"Detached","Semi-Detached"}`, `"apartment" → {"Condo Apt","Condo Townhouse"}`, `"townhome" → {"Townhouse","Condo Townhouse"}`. Implementing this could happen either in the parser (normalize `search_params`) or in `property_tools` before dispatching to Django.
  - Because `search_properties` only accepts a single `property_type` string today, supporting multi-target mappings would also require either a loop of multiple API calls or adding first-class support for `_in` style filters (see next bullet).

- **`property_type__in` Filtering**
  - Current AI Engine code never uses `property_type__in`; only `property_type` is appended to the query string (property_tools.py, around params assembly).
  - The Django filter set (filters.py) defines `property_type`/`property_type_exact` but not an `__in` lookup. When I tested with  
    ```bash
    curl "http://127.0.0.1:8000/listing/listings/?city=Toronto&min_bedrooms=3&property_type__in=House,Detached&page_size=1" | jq '.results[0].details.property_type'
    ```  
    the API still returned `"Townhouse"`, meaning the filter is ignored. Using the supported field (`property_type=Detached`) did work.
  - To make `_in` useful you’d add a custom filter (e.g., `django_filters.BaseInFilter` targeting `details__property_type`) and have the AI Engine send `property_type__in` once that backend support exists.

- **/listing/services Usage**
  - There’s no current tool or node in ai_engine that calls `/listing/services/`; __init__.py exposes only property, database, and recommendation tools. The historical log (server.log) references `tools.services_tools`, but that module isn’t present in the repo.
  - The endpoint itself is active via `ServiceSearchViewSet` in views.py. You can trigger it directly, for example:  
    ```bash
    curl "http://localhost:8000/listing/services/?city=Toronto&service_type=hospital&radius_km=3"
    ```  
    It returns categorized service lists plus summary counts. Integrating it into the AI Engine would mean adding a new async LangChain tool that mirrors the pattern used in property_tools.py, then invoking it from a new node or extending `property_search_node` to handle a `services` intent.

Let me know if you’d like me to sketch the property-type normalization or draft a services tool.