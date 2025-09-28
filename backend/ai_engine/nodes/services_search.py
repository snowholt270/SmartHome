"""
Services search node for the SmartHome AI Engine LangGraph workflow.

This module orchestrates calls to the Django `/listing/services/` endpoint via
our LangChain tool, capturing the summarized results in the conversation state
for downstream formatting.

Author: Nariman Jafari (extended by GitHub Copilot)
Date: September 28, 2025
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional

from graphs.state import (
    ConversationState,
    add_processing_step,
    add_warning,
    add_workflow_node,
    set_error,
)
from tools import search_services

logger = logging.getLogger(__name__)

_FLOAT_KEYS = ("latitude", "longitude", "radius_km", "max_distance")
_ALLOWED_KEYS = {
    "neighborhood",
    "street_name",
    "city",
    "state",
    "zip_code",
    "latitude",
    "longitude",
    "radius_km",
    "max_distance",
    "service_type",
}


def _normalize_service_type(search_params: Dict[str, Any]) -> Optional[str]:
    """Derive a single service type string from search params."""

    service_type = search_params.get("service_type")
    if isinstance(service_type, str) and service_type.strip():
        return service_type.strip()

    service_types = search_params.get("service_types")
    if isinstance(service_types, (list, tuple)):
        for item in service_types:
            if isinstance(item, str) and item.strip() and item.lower() != "all":
                return item.strip()
    return None


def _prepare_service_filters(
    state: ConversationState, search_params: Dict[str, Any]
) -> Dict[str, Any]:
    """Translate parsed search params into tool-ready filters."""

    filters: Dict[str, Any] = {}

    for key in _ALLOWED_KEYS:
        raw_value = search_params.get(key)
        if raw_value in (None, "", []):
            continue
        if key in _FLOAT_KEYS:
            try:
                filters[key] = float(raw_value)
            except (TypeError, ValueError):
                add_warning(state, f"Ignoring invalid {key} value: {raw_value}")
        else:
            filters[key] = raw_value

    derived_service_type = _normalize_service_type(search_params)
    if derived_service_type and "service_type" not in filters:
        filters["service_type"] = derived_service_type

    return filters


def _parse_tool_response(result: Any) -> Optional[Dict[str, Any]]:
    """Parse tool output into a dictionary."""

    if isinstance(result, dict):
        return result

    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            logger.error("Service tool returned non-JSON string response")
            return None

    logger.error("Unexpected result type from service tool: %s", type(result))
    return None


def _summarize_results(data: Dict[str, Any]) -> int:
    """Extract total result count with fallback logic."""

    summary = data.get("summary", {})
    total = summary.get("total_services")
    if isinstance(total, (int, float)):
        return int(total)

    services = data.get("services", {})
    if isinstance(services, dict):
        return sum(len(items or []) for items in services.values())

    results = data.get("results")
    if isinstance(results, list):
        return len(results)

    return 0


async def services_search_node(state: ConversationState) -> ConversationState:
    """Execute a service search and persist results in the conversation state."""

    add_workflow_node(state, "services_search")

    try:
        search_params = state.get("search_params") or {}
        filters = _prepare_service_filters(state, search_params)

        logger.info("Executing service search with filters: %s", filters)
        add_processing_step(state, "🔎 Searching for nearby services")

        result = await search_services.ainvoke(filters)
        parsed = _parse_tool_response(result)

        if not parsed:
            error_message = "Service search returned no usable data"
            logger.error(error_message)
            set_error(state, error_message)
            return state

        state["services"] = parsed

        total_results = _summarize_results(parsed)
        add_processing_step(
            state,
            f"✅ Service search completed - Found {total_results} matching services",
        )
        logger.info("Service search completed with %s results", total_results)

        return state

    except Exception as exc:
        error_msg = f"Error in services search: {exc}"
        logger.error(error_msg, exc_info=True)
        set_error(state, error_msg)
        return state
