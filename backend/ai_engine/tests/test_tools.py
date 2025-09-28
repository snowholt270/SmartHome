"""
Comprehensive test suite for SmartHome AI Engine tools.

This module contains unit tests and integration tests for all AI Engine tools,
ensuring proper functionality, error handling, and API integration.

Author: Nariman Jafari
Date: September 14, 2025
"""

import pytest
import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, List

# Import tools to test
from backend.ai_engine.tools.property_tools import (
    search_properties,
    get_property_details,
    search_properties_by_location,
    calculate_affordability,
    get_property_market_summary,
)

from backend.ai_engine.nodes.property_search import (
    search_properties_node,
    _parse_property_text_response,
)
from backend.ai_engine.graphs.state import create_initial_state

from backend.ai_engine.tools.database_tools import (
    fetch_user_preferences,
    save_search_history,
    get_user_profile,
    update_user_preferences,
    get_search_history,
)

from backend.ai_engine.tools.recommendation_tools import (
    generate_recommendations,
    analyze_user_behavior,
    calculate_property_score,
    _calculate_price_score,
    _calculate_location_score,
    _calculate_feature_score,
    _calculate_behavior_score,
)


class TestPropertyTools:
    """Test suite for property search and analysis tools."""

    @pytest.fixture
    def mock_api_response(self):
        """Mock API response for property search."""
        return {
            "results": [
                {
                    "mls_number": "123456",
                    "list_price": 450000,
                    "address": {
                        "street_number": "123",
                        "street_name": "Main St",
                        "city": "Austin",
                        "state": "TX",
                        "zip_code": "78701",
                    },
                    "details": {
                        "num_bedrooms": 3,
                        "num_bathrooms_half": 2.5,
                        "sqft": 2500,
                        "property_type": "Single Family",
                        "year_built": 2020,
                        "swimming_pool": True,
                        "garage": True,
                    },
                }
            ],
            "count": 1,
            "next": None,
            "previous": None,
        }

    @pytest.fixture
    def sample_search_params(self):
        """Sample search parameters for testing."""
        return {
            "city": "Austin",
            "min_price": 300000,
            "max_price": 500000,
            "min_bedrooms": 2,
            "max_bedrooms": 4,
            "property_type": "Single Family",
        }

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_search_properties_success(
        self, mock_client, mock_api_response, sample_search_params
    ):
        """Test successful property search."""
        # Setup mock
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_api_response
        mock_client.return_value.__aenter__.return_value.get.return_value = (
            mock_response
        )

        # Call function
        result = await search_properties(**sample_search_params)

        # Assertions
        assert "🏠 **Property Search Results**" in result
        assert "(1 of 1 total)" in result
        assert "MLS #123456" in result
        assert "$450,000" in result
        assert "Austin" in result
        assert "🏡 **Details:** 3 bed" in result

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_search_properties_no_results(self, mock_client):
        """Test property search with no results."""
        # Setup mock for empty results
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"results": [], "count": 0}
        mock_client.return_value.__aenter__.return_value.get.return_value = (
            mock_response
        )

        # Call function
        result = await search_properties(city="NonexistentCity")

        # Assertions
        assert "🔍 No properties found matching your criteria" in result
        assert "Try adjusting your search filters" in result

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_search_properties_api_error(self, mock_client):
        """Test property search with API error."""
        # Setup mock for API error
        mock_client.return_value.__aenter__.return_value.get.side_effect = Exception(
            "API Error"
        )

        # Call function
        result = await search_properties(city="Austin")

        # Assertions
        assert "❌ **Search Error:**" in result
        assert "API Error" in result

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_search_properties_uses_property_type_in(self, mock_client, mock_api_response):
        """Ensure property_type__in filter is sent when multiple types provided."""
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_api_response
        client_instance = mock_client.return_value.__aenter__.return_value
        client_instance.get.return_value = mock_response

        result = await search_properties(property_types=["Detached", "Townhouse", "Detached"])

        assert "property_type__in" in client_instance.get.call_args.kwargs["params"]
        assert (
            client_instance.get.call_args.kwargs["params"]["property_type__in"]
            == "Detached,Townhouse"
        )
        assert "property_type" not in client_instance.get.call_args.kwargs["params"]
        assert "🏠 **Property Search Results**" in result

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_search_properties_fetches_all_pages(self, mock_client):
        """Ensure property search follows pagination and aggregates results."""
        first_page = {
            "results": [
                {
                    "mls_number": "MLS-001",
                    "list_price": 300000,
                    "address": {
                        "street_number": "10",
                        "street_name": "Oak St",
                        "city": "Austin",
                        "state": "TX",
                        "zip_code": "78701",
                    },
                    "details": {
                        "num_bedrooms": 3,
                        "num_bathrooms": 2,
                        "sqft": 1800,
                        "property_type": "Detached",
                    },
                },
                {
                    "mls_number": "MLS-002",
                    "list_price": 320000,
                    "address": {
                        "street_number": "22",
                        "street_name": "Pine Ave",
                        "city": "Austin",
                        "state": "TX",
                        "zip_code": "78702",
                    },
                    "details": {
                        "num_bedrooms": 4,
                        "num_bathrooms": 3,
                        "sqft": 2000,
                        "property_type": "Detached",
                    },
                },
            ],
            "count": 3,
            "next": "http://localhost:8000/listing/listings/?page=2",
            "previous": None,
        }
        second_page = {
            "results": [
                {
                    "mls_number": "MLS-003",
                    "list_price": 340000,
                    "address": {
                        "street_number": "35",
                        "street_name": "Maple Rd",
                        "city": "Austin",
                        "state": "TX",
                        "zip_code": "78703",
                    },
                    "details": {
                        "num_bedrooms": 3,
                        "num_bathrooms": 2,
                        "sqft": 1900,
                        "property_type": "Detached",
                    },
                }
            ],
            "count": 3,
            "next": None,
            "previous": "http://localhost:8000/listing/listings/?page=1",
        }

        first_response = AsyncMock()
        first_response.status_code = 200
        first_response.json.return_value = first_page
        second_response = AsyncMock()
        second_response.status_code = 200
        second_response.json.return_value = second_page

        client_instance = mock_client.return_value.__aenter__.return_value
        client_instance.get.side_effect = [first_response, second_response]

        result = await search_properties(city="Austin", page_size=2)

        assert "(3 of 3 total)" in result
        assert "**3.**" in result
        assert "MLS-003" in result
        assert "✅ **Showing all 3 matching properties collected across all pages.**" in result
        assert client_instance.get.call_count == 2

    def test_parse_property_text_response_handles_non_zero_results(self):
        """Ensure parser does not treat '20 results' as zero results."""
        sample_text = (
            "🏠 **Property Search Results** (20 of 35 total)\n"
            "📊 **Search Criteria:** city=Toronto, min_bedrooms=3\n\n"
            "**Matching Properties:**\n\n"
            "**1.** 🏠 **Detached** - MLS #MLS-ON-000001\n"
            "💰 **Price:** $999,000\n"
            "📍 **Location:** 123 Sample St, Toronto, Ontario\n"
            "🏡 **Details:** 3 bed | 2 bath | 1500 sqft\n"
        )

        parsed = _parse_property_text_response(sample_text)

        assert len(parsed) == 1
        assert parsed[0]["mls_number"] == "MLS-ON-000001"

    @patch("backend.ai_engine.tools.property_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_get_property_details_success(self, mock_client, mock_api_response):
        """Test successful property details retrieval."""
        # Setup mock
        property_detail = mock_api_response["results"][0]
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = property_detail
        mock_client.return_value.__aenter__.return_value.get.return_value = (
            mock_response
        )

        # Call function
        result = await get_property_details("123456")

        # Assertions
        assert "🏠 **Property Details**" in result
        assert "MLS #123456" in result
        assert "$450,000" in result
        assert "Swimming Pool: ✅ Yes" in result
        assert "Garage: ✅ Yes" in result

    @pytest.mark.asyncio
    async def test_calculate_affordability_success(self):
        """Test affordability calculation."""
        result = await calculate_affordability(
            property_price=400000,
            annual_income=80000,
            down_payment=80000,
            interest_rate=6.5,
            loan_term=30,
        )

        # Assertions
        assert "💰 **Affordability Analysis**" in result
        assert "Property Price: $400,000" in result
        assert "Monthly Payment:" in result
        assert "Down Payment: $80,000" in result
        assert "Loan Amount: $320,000" in result

    @pytest.mark.asyncio
    async def test_calculate_affordability_not_affordable(self):
        """Test affordability calculation when not affordable."""
        result = await calculate_affordability(
            property_price=800000,
            annual_income=50000,
            down_payment=20000,
            interest_rate=7.0,
            loan_term=30,
        )

        # Assertions
        assert "❌ **Not Affordable**" in result
        assert "exceeds the recommended" in result


class TestDatabaseTools:
    """Test suite for database integration tools."""

    @pytest.fixture
    def sample_user_preferences(self):
        """Sample user preferences for testing."""
        return {
            "budget": {"min": 300000, "max": 500000, "preferred": 400000},
            "favorite_neighborhoods": ["Downtown", "Westlake"],
            "favorite_cities": ["Austin", "San Antonio"],
            "bedrooms": {"min": 2, "max": 4, "preferred": 3},
            "bathrooms": {"min": 2},
            "property_types": ["Single Family", "Townhouse"],
            "features": {"pool": True, "garage": True},
        }

    @patch("backend.ai_engine.tools.database_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_fetch_user_preferences_success(
        self, mock_client, sample_user_preferences
    ):
        """Test successful user preferences retrieval."""
        # Setup mock
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = sample_user_preferences
        mock_client.return_value.__aenter__.return_value.get.return_value = (
            mock_response
        )

        # Call function
        result = await fetch_user_preferences("user123")

        # Assertions
        assert "👤 **User Preferences Retrieved**" in result
        assert "Budget Range: $300,000 - $500,000" in result
        assert "Preferred Areas: Downtown, Westlake" in result
        assert "Preferred Types: Single Family, Townhouse" in result

    @patch("backend.ai_engine.tools.database_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_save_search_history_success(self, mock_client):
        """Test successful search history saving."""
        # Setup mock
        mock_response = AsyncMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": 1, "message": "Search saved"}
        mock_client.return_value.__aenter__.return_value.post.return_value = (
            mock_response
        )

        # Call function
        search_data = {
            "user_id": "user123",
            "search_filters": {"city": "Austin", "min_price": 300000},
            "results_count": 25,
        }
        result = await save_search_history(**search_data)

        # Assertions
        assert "✅ **Search History Saved**" in result
        assert "Search ID: 1" in result

    @patch("backend.ai_engine.tools.database_tools.httpx.AsyncClient")
    @pytest.mark.asyncio
    async def test_get_user_profile_success(self, mock_client):
        """Test successful user profile retrieval."""
        # Setup mock
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "user_id": "user123",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@example.com",
            "total_searches": 15,
            "properties_viewed": 8,
            "last_activity": "2025-09-14T10:30:00Z",
        }
        mock_client.return_value.__aenter__.return_value.get.return_value = (
            mock_response
        )

        # Call function
        result = await get_user_profile("user123")

        # Assertions
        assert "👤 **User Profile**" in result
        assert "Jane Smith" in result
        assert "jane.smith@example.com" in result
        assert "15 searches" in result
        assert "8 properties viewed" in result


class TestRecommendationTools:
    """Test suite for AI recommendation tools."""

    @pytest.fixture
    def sample_properties(self):
        """Sample properties for testing recommendations."""
        return [
            {
                "mls_number": "123456",
                "list_price": 450000,
                "address": {
                    "city": "Austin",
                    "neighborhood": "Downtown",
                    "state": "TX",
                },
                "details": {
                    "num_bedrooms": 3,
                    "num_bathrooms_half": 2.5,
                    "sqft": 2500,
                    "property_type": "Single Family",
                    "year_built": 2020,
                    "swimming_pool": True,
                    "garage": True,
                },
            },
            {
                "mls_number": "789012",
                "list_price": 380000,
                "address": {
                    "city": "Austin",
                    "neighborhood": "Westlake",
                    "state": "TX",
                },
                "details": {
                    "num_bedrooms": 2,
                    "num_bathrooms_half": 2,
                    "sqft": 1800,
                    "property_type": "Townhouse",
                    "year_built": 2018,
                    "swimming_pool": False,
                    "garage": True,
                },
            },
        ]

    @pytest.fixture
    def sample_user_preferences(self):
        """Sample user preferences for testing."""
        return {
            "budget": {"min": 350000, "max": 500000, "preferred": 425000},
            "favorite_neighborhoods": ["Downtown", "Westlake"],
            "favorite_cities": ["Austin"],
            "bedrooms": {"min": 2, "max": 4, "preferred": 3},
            "bathrooms": {"min": 2},
            "property_types": ["Single Family", "Townhouse"],
            "pool": True,
            "garage": True,
        }

    @pytest.fixture
    def sample_user_behavior(self):
        """Sample user behavior data for testing."""
        return {
            "search_patterns": {
                "frequent_cities": ["Austin", "Dallas"],
                "frequent_property_types": ["Single Family"],
            },
            "viewed_properties": [
                {"property_type": "Single Family", "price": 440000, "city": "Austin"},
                {"property_type": "Townhouse", "price": 375000, "city": "Austin"},
            ],
            "time_preferences": {"preferred_search_times": ["morning", "evening"]},
        }

    def test_calculate_price_score_perfect_match(self):
        """Test price score calculation with perfect match."""
        user_budget = {"min": 400000, "max": 500000, "preferred": 450000}
        property_price = 450000

        score, reasons = _calculate_price_score(property_price, user_budget, weight=1.0)

        assert score >= 90.0
        assert "Very close to preferred price" in reasons[0]

    def test_calculate_price_score_over_budget(self):
        """Test price score calculation when over budget."""
        user_budget = {"min": 300000, "max": 400000}
        property_price = 450000  # 12.5% over budget

        score, reasons = _calculate_price_score(property_price, user_budget, weight=1.0)

        assert score < 50.0
        assert "over budget" in reasons[0].lower()

    def test_calculate_location_score_favorite_neighborhood(self):
        """Test location score with favorite neighborhood match."""
        property_location = {
            "city": "austin",
            "neighborhood": "downtown",
            "state": "tx",
        }
        user_preferences = {"favorite_neighborhoods": ["Downtown", "Westlake"]}

        score, reasons = _calculate_location_score(
            property_location, user_preferences, weight=1.0
        )

        assert score >= 85.0
        assert "favorite neighborhood" in reasons[0].lower()

    def test_calculate_feature_score_good_match(self):
        """Test feature score calculation with good feature match."""
        property_features = {
            "num_bedrooms": 3,
            "num_bathrooms_half": 2.5,
            "sqft": 2500,
            "property_type": "Single Family",
            "swimming_pool": True,
            "garage": True,
        }
        user_preferences = {
            "bedrooms": {"min": 2, "max": 4, "preferred": 3},
            "bathrooms": {"min": 2},
            "property_types": ["Single Family"],
            "pool": True,
            "garage": True,
        }

        score, reasons = _calculate_feature_score(
            property_features, user_preferences, weight=1.0
        )

        assert score >= 60.0
        assert len(reasons) > 0

    @pytest.mark.asyncio
    async def test_generate_recommendations_success(
        self, sample_properties, sample_user_preferences, sample_user_behavior
    ):
        """Test successful recommendation generation."""
        result = await generate_recommendations(
            user_preferences=sample_user_preferences,
            properties=sample_properties,
            user_behavior=sample_user_behavior,
            max_recommendations=5,
        )

        # Assertions
        assert "🎯 **Personalized Property Recommendations**" in result
        assert "📊 **Analyzed:** 2 properties" in result
        assert "MLS #123456" in result or "MLS #789012" in result
        assert "Match Score:" in result
        assert "Why recommended:" in result

    @pytest.mark.asyncio
    async def test_generate_recommendations_no_properties(
        self, sample_user_preferences
    ):
        """Test recommendation generation with no properties."""
        result = await generate_recommendations(
            user_preferences=sample_user_preferences,
            properties=[],
            max_recommendations=5,
        )

        assert "❌ **No Properties Available:**" in result

    @pytest.mark.asyncio
    async def test_generate_recommendations_no_preferences(self, sample_properties):
        """Test recommendation generation with no preferences."""
        result = await generate_recommendations(
            user_preferences={}, properties=sample_properties, max_recommendations=5
        )

        assert "❌ **No Preferences:**" in result

    @pytest.mark.asyncio
    async def test_analyze_user_behavior_success(self):
        """Test successful user behavior analysis."""
        search_history = [
            {
                "search_filters": {
                    "city": "Austin",
                    "min_price": 300000,
                    "max_price": 500000,
                    "property_type": "Single Family",
                    "min_bedrooms": 3,
                    "has_pool": True,
                },
                "created_at": "2025-09-14T10:00:00Z",
            },
            {
                "search_filters": {
                    "city": "Austin",
                    "min_price": 350000,
                    "max_price": 450000,
                    "property_type": "Single Family",
                    "min_bedrooms": 2,
                    "has_garage": True,
                },
                "created_at": "2025-09-13T15:30:00Z",
            },
        ]

        viewed_properties = [
            {"city": "Austin", "property_type": "Single Family", "price": 425000},
            {"city": "Austin", "property_type": "Townhouse", "price": 375000},
        ]

        result = await analyze_user_behavior(search_history, viewed_properties)

        # Assertions
        assert "📊 **User Behavior Analysis**" in result
        assert "🔍 **Total Searches Analyzed:** 2" in result
        assert "📍 **Location Preferences:**" in result
        assert "Austin" in result
        assert "🏠 **Property Type Preferences:**" in result
        assert "Single Family" in result
        assert "💡 **Behavioral Insights:**" in result

    @pytest.mark.asyncio
    async def test_analyze_user_behavior_no_data(self):
        """Test behavior analysis with no data."""
        result = await analyze_user_behavior([])

        assert "📊 **No Search History:**" in result

    @pytest.mark.asyncio
    async def test_calculate_property_score_success(
        self, sample_properties, sample_user_preferences
    ):
        """Test successful property score calculation."""
        property_data = sample_properties[0]

        result = await calculate_property_score(property_data, sample_user_preferences)

        # Assertions
        assert "📊 **Property Compatibility Analysis**" in result
        assert "MLS #123456" in result
        assert "🎯 **Overall Compatibility Score**" in result
        assert "📈 **Score Breakdown:**" in result
        assert "💰 **Price Compatibility:**" in result
        assert "📍 **Location Match:**" in result
        assert "✨ **Feature Match:**" in result
        assert "🎯 **Recommendation:**" in result


class TestIntegration:
    """Integration tests for tool combinations."""

    @pytest.mark.asyncio
    async def test_full_workflow_simulation(self):
        """Test a complete workflow simulation."""
        # This would be a more complex integration test
        # simulating the full AI agent workflow

        # 1. Search for properties
        # 2. Get user preferences
        # 3. Generate recommendations
        # 4. Analyze behavior
        # 5. Calculate individual scores

        # For now, just verify that all tools can be imported
        # and basic instantiation works

        from backend.ai_engine.tools import (
            search_properties,
            fetch_user_preferences,
            generate_recommendations,
        )

        # If we reach here without import errors, basic integration works
        assert search_properties is not None
        assert fetch_user_preferences is not None
        assert generate_recommendations is not None


class TestErrorHandling:
    """Test error handling scenarios."""

    @pytest.mark.asyncio
    async def test_network_timeout_handling(self):
        """Test handling of network timeouts."""
        with patch(
            "backend.ai_engine.tools.property_tools.httpx.AsyncClient"
        ) as mock_client:
            mock_client.return_value.__aenter__.return_value.get.side_effect = (
                asyncio.TimeoutError()
            )

            result = await search_properties(city="Austin")

            assert "❌ **Search Error:**" in result

    @pytest.mark.asyncio
    async def test_invalid_input_handling(self):
        """Test handling of invalid input parameters."""
        # Test with invalid property price (negative)
        result = await calculate_affordability(
            property_price=-100000,
            annual_income=80000,
            down_payment=20000,
            interest_rate=6.5,
            loan_term=30,
        )

        assert "❌ **Calculation Error:**" in result

    @pytest.mark.asyncio
    async def test_malformed_api_response_handling(self):
        """Test handling of malformed API responses."""
        with patch(
            "backend.ai_engine.tools.property_tools.httpx.AsyncClient"
        ) as mock_client:
            mock_response = AsyncMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "invalid": "response"
            }  # Missing expected fields
            mock_client.return_value.__aenter__.return_value.get.return_value = (
                mock_response
            )

            result = await search_properties(city="Austin")

            # Should handle gracefully
            assert isinstance(result, str)


class TestPropertySearchNode:
    """Tests for property search workflow node."""

    @pytest.mark.asyncio
    async def test_property_search_node_normalizes_property_types(self, monkeypatch):
        """Ensure property search node maps generic types to dataset canonical list."""

        captured_params: Dict[str, Any] = {}

        async def fake_ainvoke(params: Dict[str, Any]) -> str:
            nonlocal captured_params
            captured_params = params
            return "🔍 No properties found matching your criteria. Try adjusting your search filters."

        monkeypatch.setattr(
            search_properties,
            "ainvoke",
            AsyncMock(side_effect=fake_ainvoke),
        )

        state = create_initial_state("Find me a house in Toronto", platform="test")
        state["intent"] = "search"
        state["search_params"] = {"city": "Toronto", "property_type": "house"}

        updated_state = await search_properties_node(state)

        assert captured_params["property_types"] == ["Detached", "Semi-Detached"]
        assert updated_state["search_params"]["property_types"] == [
            "Detached",
            "Semi-Detached",
        ]
        assert captured_params["city"] == "Toronto"


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
