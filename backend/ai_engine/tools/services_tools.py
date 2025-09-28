"""
Service search tools for the SmartHome AI Engine.

This module exposes LangChain-compatible utilities for querying the
`/listing/services/` Django endpoint and returning normalized responses
that downstream LangGraph nodes can consume directly.

Author: Nariman Jafari (extended by GitHub Copilot)
Date: September 28, 2025
"""

from __future__ import annotations

import json
import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from config.settings import get_settings
from .property_tools import _make_api_request, _parse_pagination_request

logger = logging.getLogger(__name__)

settings = get_settings()

_SERVICE_CATEGORY_KEYS = {
    "transport_centers": "transport_centers_count",
    "commercial_centers": "commercial_centers_count",
    "education_centers": "education_centers_count",
    "leisure_centers": "leisure_centers_count",
    "healthcare_centers": "healthcare_centers_count",
}

_TOP_SERVICE_LIMIT = 5


class ServiceSearchParams(BaseModel):
    """Parameters for service search requests."""

    neighborhood: Optional[str] = Field(
        None, description="Neighborhood name filter"
    )
    street_name: Optional[str] = Field(None, description="Street name filter")
    city: Optional[str] = Field(None, description="City filter")
    state: Optional[str] = Field(None, description="State/Province filter")
    zip_code: Optional[str] = Field(None, description="ZIP/Postal code filter")
    latitude: Optional[float] = Field(
        None, description="Latitude for coordinate filtering"
    )
    longitude: Optional[float] = Field(
        None, description="Longitude for coordinate filtering"
    )
    radius_km: Optional[float] = Field(
        None, description="Search radius in kilometers"
    )
    max_distance: Optional[float] = Field(
        None, description="Maximum allowed distance from coordinate in kilometers"
    )
    service_type: Optional[str] = Field(
        None, description="Service type filter (e.g., hospital, bus, school)"
    )
    page_size: Optional[int] = Field(
        20, description="Number of results per page (default backend value)"
    )


def _build_query_params(params: ServiceSearchParams) -> Dict[str, Any]:
    """Convert validated params into query string values."""

    query: Dict[str, Any] = {}
    values = params.dict(exclude_none=True)

    for key, value in values.items():
        if key == "page_size" and value is not None:
            query["page_size"] = min(int(value), 100)
        elif isinstance(value, bool):
            query[key] = str(value).lower()
        else:
            query[key] = value

    return query


def _normalize_category(value: Optional[str]) -> str:
    if not value:
        return "unknown"
    normalized = value.strip().lower().replace(" ", "_").replace("-", "_")
    return normalized


def _extract_services(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Flatten services from either grouped or paginated response."""

    services: List[Dict[str, Any]] = []

    if "services" in data:
        grouped = data.get("services", {}) or {}
        for group, records in grouped.items():
            for record in records or []:
                enriched = dict(record)
                enriched.setdefault(
                    "service_category", group.replace("_", " ").title()
                )
                enriched.setdefault("service_group", group)
                services.append(enriched)

    results = data.get("results")
    if isinstance(results, list):
        for record in results:
            enriched = dict(record)
            if "service_group" not in enriched:
                normalized = _normalize_category(enriched.get("service_category"))
                enriched["service_group"] = normalized
            services.append(enriched)

    return services


def _group_services(services: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for service in services:
        group = service.get("service_group") or _normalize_category(
            service.get("service_category")
        )
        grouped[group].append(service)
    return dict(grouped)


def _calculate_summary(
    original_summary: Optional[Dict[str, Any]],
    grouped_services: Dict[str, List[Dict[str, Any]]],
    filters: Dict[str, Any],
) -> Dict[str, Any]:
    summary: Dict[str, Any] = dict(original_summary or {})

    total_services = sum(len(records) for records in grouped_services.values())
    summary["total_services"] = total_services

    for group_key, summary_key in _SERVICE_CATEGORY_KEYS.items():
        summary[summary_key] = len(grouped_services.get(group_key, []))

    filters_applied = (summary.get("filters_applied") or {}).copy()
    if not filters_applied:
        filters_applied = {
            key: ("" if value is None else str(value))
            for key, value in filters.items()
        }
    summary["filters_applied"] = filters_applied

    return summary


def _format_top_services(grouped_services: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    preview: Dict[str, List[Dict[str, Any]]] = {}
    for group, records in grouped_services.items():
        top_entries: List[Dict[str, Any]] = []
        for record in records[:_TOP_SERVICE_LIMIT]:
            top_entries.append(
                {
                    "name": record.get("name"),
                    "address": record.get("address", {}).get("city"),
                    "distance_km": record.get("distance_km"),
                    "service_type": record.get("service_type")
                    or record.get("transport_type")
                    or record.get("commercial_type")
                    or record.get("education_type")
                    or record.get("leisure_type")
                    or record.get("healthcare_type"),
                }
            )
        preview[group] = top_entries
    return preview


@tool
async def search_services(
    neighborhood: Optional[str] = None,
    street_name: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    zip_code: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    radius_km: Optional[float] = None,
    max_distance: Optional[float] = None,
    service_type: Optional[str] = None,
    page_size: Optional[int] = 20,
) -> str:
    """Search for nearby services using the Django service endpoint.

    Args:
        neighborhood: Optional neighborhood filter.
        street_name: Optional street name filter.
        city: Optional city filter.
        state: Optional state/province filter.
        zip_code: Optional ZIP/postal code filter.
        latitude: Latitude for coordinate filtering.
        longitude: Longitude for coordinate filtering.
        radius_km: Search radius in kilometers.
        max_distance: Maximum distance from the provided coordinates.
        service_type: Service type filter (e.g., hospital, bus, school).
        page_size: Page size limit (max 100) when pagination is enabled.

    Returns:
        JSON string containing normalized summary information and grouped
        services keyed by category.
    """

    params = ServiceSearchParams(
        neighborhood=neighborhood,
        street_name=street_name,
        city=city,
        state=state,
        zip_code=zip_code,
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        max_distance=max_distance,
        service_type=service_type,
        page_size=page_size,
    )

    query_params = _build_query_params(params)
    logger.info(
        "Searching services | filters=%s",
        {key: value for key, value in query_params.items() if value is not None},
    )

    data = await _make_api_request("/services/", query_params)

    services = _extract_services(data)
    next_url = data.get("next")
    visited_urls: List[str] = []

    while next_url:
        if next_url in visited_urls:
            logger.warning("Detected repeated pagination URL: %s", next_url)
            break

        visited_urls.append(next_url)
        pagination_request = _parse_pagination_request(next_url)
        if not pagination_request:
            logger.warning("Unable to parse pagination URL: %s", next_url)
            break

        next_endpoint, next_params = pagination_request
        if not next_endpoint:
            logger.warning("Pagination URL missing endpoint: %s", next_url)
            break

        next_data = await _make_api_request(next_endpoint, next_params)
        services.extend(_extract_services(next_data))
        next_url = next_data.get("next")

    grouped_services = _group_services(services)
    summary = _calculate_summary(data.get("summary"), grouped_services, query_params)
    top_services = _format_top_services(grouped_services)

    payload = {
        "summary": summary,
        "services": grouped_services,
        "top_services": top_services,
        "filters": query_params,
        "source": f"{settings.django_base_url}/listing/services/",
    }

    logger.info(
        "Service search completed | total=%s",
        summary.get("total_services", len(services)),
    )

    return json.dumps(payload, ensure_ascii=False)
