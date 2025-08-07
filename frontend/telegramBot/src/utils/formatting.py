"""
Property formatting utilities for Telegram messages.

This module provides functions to format property data into user-friendly
Telegram messages with proper markdown formatting and inline keyboards.
"""

import logging
from typing import List, Optional, Any
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from ..models.property import Listing, ListingSimple


logger = logging.getLogger(__name__)


class PropertyFormatter:
    """Utility class for formatting property data for Telegram."""
    
    def __init__(self):
        """Initialize the property formatter."""
        pass
    
    async def format_search_results(
        self, 
        properties: List[Any], 
        current_page: int = 1, 
        total_count: int = 0
    ) -> str:
        """
        Format property search results for display.
        
        Args:
            properties: List of property listings
            current_page: Current page number
            total_count: Total number of properties
            
        Returns:
            Formatted message string
        """
        if not properties:
            return "🔍 No properties found matching your criteria.\n\nTry adjusting your search parameters or contact me for assistance!"
        
        # Header
        message_parts = [
            f"🏠 **Property Search Results**",
            f"📊 Found {total_count} properties (Page {current_page})",
            ""
        ]
        
        # Format each property
        for i, property in enumerate(properties[:5], 1):  # Limit to 5 per page
            property_text = await self._format_property_summary(property, i)
            message_parts.append(property_text)
            message_parts.append("")  # Empty line between properties
        
        # Footer
        if total_count > len(properties):
            message_parts.append("📄 Use the buttons below to navigate through results")
        
        message_parts.append("💡 Tap 'Details' to see full property information")
        message_parts.append("❤️ Tap 'Interested' to save or inquire about a property")
        
        return "\n".join(message_parts)
    
    async def _format_property_summary(self, property: Any, index: int) -> str:
        """Format a single property summary."""
        
        # Handle both Listing and ListingSimple objects
        if hasattr(property, 'price_display'):
            price = property.price_display
        else:
            price = self._format_price(getattr(property, 'list_price', None))
        
        # Basic info
        parts = [
            f"**{index}. 🏡 Property #{getattr(property, 'id', 'N/A')}**",
            f"💰 **Price:** {price}"
        ]
        
        # Status and type
        if hasattr(property, 'status') and property.status:
            status_emoji = "🟢" if property.status == "Active" else "🔴" if property.status == "Sold" else "🟡"
            parts.append(f"{status_emoji} **Status:** {property.status}")
        
        if hasattr(property, 'property_class') and property.property_class:
            parts.append(f"🏠 **Type:** {property.property_class}")
        
        # Property details (if available)
        if hasattr(property, 'details') and property.details:
            details = property.details
            detail_parts = []
            
            if details.num_bedrooms:
                detail_parts.append(f"{details.num_bedrooms} bed")
            if details.num_bathrooms:
                detail_parts.append(f"{details.num_bathrooms} bath")
            if details.sqft_int:
                detail_parts.append(f"{details.sqft_int:,} sqft")
            
            if detail_parts:
                parts.append(f"📐 **Features:** {' • '.join(detail_parts)}")
        
        # Address (if available)
        if hasattr(property, 'address') and property.address:
            address = property.address
            location_parts = []
            
            if address.city:
                location_parts.append(address.city)
            if address.state:
                location_parts.append(address.state)
            
            if location_parts:
                parts.append(f"📍 **Location:** {', '.join(location_parts)}")
        
        # Days on market
        if hasattr(property, 'simple_days_on_market') and property.simple_days_on_market:
            parts.append(f"⏰ **Days on Market:** {property.simple_days_on_market}")
        
        # MLS number
        if hasattr(property, 'mls_number') and property.mls_number:
            parts.append(f"🏷️ **MLS:** {property.mls_number}")
        
        return "\n".join(parts)
    
    async def format_property_details(self, property: Listing) -> str:
        """
        Format detailed property information.
        
        Args:
            property: Complete property listing
            
        Returns:
            Formatted detailed message
        """
        message_parts = [
            f"🏠 **Property Details - #{property.id}**",
            ""
        ]
        
        # Price and basic info
        message_parts.extend([
            f"💰 **Price:** {property.price_display}",
            f"🏷️ **MLS Number:** {property.mls_number or 'N/A'}",
            f"📊 **Status:** {property.status or 'N/A'}",
            f"🏠 **Class:** {property.property_class or 'N/A'}",
            f"📋 **Type:** {property.type or 'N/A'}",
            ""
        ])
        
        # Property details
        if property.details:
            details = property.details
            message_parts.append("🏡 **Property Features:**")
            
            if details.num_bedrooms:
                message_parts.append(f"🛏️ Bedrooms: {details.num_bedrooms}")
            if details.num_bathrooms:
                message_parts.append(f"🛁 Bathrooms: {details.num_bathrooms}")
            if details.sqft_int:
                message_parts.append(f"📐 Square Feet: {details.sqft_int:,}")
            if details.year_built_int:
                message_parts.append(f"🏗️ Year Built: {details.year_built_int}")
            if details.style:
                message_parts.append(f"🎨 Style: {details.style}")
            if details.garage:
                message_parts.append(f"🚗 Garage: {details.garage}")
            
            # Amenities
            amenities = []
            if details.air_conditioning and details.air_conditioning.lower() == 'true':
                amenities.append("❄️ A/C")
            if details.swimming_pool:
                amenities.append("🏊 Pool")
            if details.family_room:
                amenities.append("👨‍👩‍👧‍👦 Family Room")
            if details.den and details.den.lower() == 'true':
                amenities.append("📚 Den")
            
            if amenities:
                message_parts.append(f"✨ **Amenities:** {', '.join(amenities)}")
            
            if details.description:
                message_parts.extend([
                    "",
                    "📝 **Description:**",
                    details.description
                ])
            
            message_parts.append("")
        
        # Address
        if property.address:
            address = property.address
            message_parts.append("📍 **Address:**")
            
            full_address = address.full_address()
            if full_address:
                message_parts.append(full_address)
            
            if address.neighborhood:
                message_parts.append(f"🏘️ Neighborhood: {address.neighborhood}")
            
            message_parts.append("")
        
        # Financial details
        if property.taxes and property.taxes.annual_amount_decimal:
            message_parts.append(f"🏛️ **Annual Taxes:** ${property.taxes.annual_amount_decimal:,.2f}")
        
        if property.coop_compensation:
            message_parts.append(f"🤝 **Co-op Compensation:** {property.coop_compensation}")
        
        if property.simple_days_on_market:
            message_parts.append(f"⏰ **Days on Market:** {property.simple_days_on_market}")
        
        # Lot information
        if property.lot:
            lot = property.lot
            lot_info = []
            
            if lot.size:
                lot_info.append(f"Size: {lot.size}")
            if lot.acres:
                lot_info.append(f"Acres: {lot.acres}")
            if lot.width and lot.depth:
                lot_info.append(f"Dimensions: {lot.width} x {lot.depth}")
            
            if lot_info:
                message_parts.extend([
                    "",
                    f"🌿 **Lot:** {', '.join(lot_info)}"
                ])
        
        # Agent information
        if property.agents:
            agent = property.agents
            message_parts.extend([
                "",
                f"👤 **Agent:** {agent.full_name}",
            ])
            
            if agent.phone:
                message_parts.append(f"📞 {agent.phone}")
            if agent.email:
                message_parts.append(f"📧 {agent.email}")
        
        # Office information
        if property.office and property.office.brokerage_name:
            message_parts.append(f"🏢 **Brokerage:** {property.office.brokerage_name}")
        
        # Images count
        if property.images:
            message_parts.append(f"📷 **Photos Available:** {len(property.images)}")
        
        # Timestamps
        if property.list_date:
            message_parts.append(f"📅 **Listed:** {property.list_date.strftime('%B %d, %Y')}")
        
        if property.updated_on:
            message_parts.append(f"🔄 **Updated:** {property.updated_on.strftime('%B %d, %Y')}")
        
        return "\n".join(message_parts)
    
    async def create_search_results_keyboard(
        self, 
        properties: List[Any], 
        current_page: int, 
        has_next: bool, 
        has_previous: bool
    ) -> InlineKeyboardMarkup:
        """
        Create inline keyboard for search results.
        
        Args:
            properties: List of properties
            current_page: Current page number
            has_next: Whether there's a next page
            has_previous: Whether there's a previous page
            
        Returns:
            InlineKeyboardMarkup object
        """
        keyboard = []
        
        # Property action buttons (2 per row for first few properties)
        for i, property in enumerate(properties[:5]):
            property_id = getattr(property, 'id', None)
            if property_id:
                row = [
                    InlineKeyboardButton(
                        f"📋 Details #{i+1}", 
                        callback_data=f"property_details_{property_id}"
                    ),
                    InlineKeyboardButton(
                        f"❤️ Interested #{i+1}", 
                        callback_data=f"property_interested_{property_id}"
                    )
                ]
                keyboard.append(row)
        
        # Pagination controls
        pagination_row = []
        
        if has_previous:
            pagination_row.append(
                InlineKeyboardButton("◀️ Previous", callback_data=f"page_{current_page - 1}")
            )
        
        pagination_row.append(
            InlineKeyboardButton(f"📄 Page {current_page}", callback_data="current_page")
        )
        
        if has_next:
            pagination_row.append(
                InlineKeyboardButton("Next ▶️", callback_data=f"page_{current_page + 1}")
            )
        
        if pagination_row:
            keyboard.append(pagination_row)
        
        # Action buttons
        action_row = [
            InlineKeyboardButton("🔍 New Search", callback_data="new_search"),
            InlineKeyboardButton("🔧 Filters", callback_data="modify_filters")
        ]
        keyboard.append(action_row)
        
        return InlineKeyboardMarkup(keyboard)
    
    async def create_property_details_keyboard(self, property: Listing) -> InlineKeyboardMarkup:
        """
        Create inline keyboard for property details.
        
        Args:
            property: Property listing
            
        Returns:
            InlineKeyboardMarkup object
        """
        keyboard = []
        
        # Main action buttons
        action_row = [
            InlineKeyboardButton("❤️ I'm Interested", callback_data=f"interested_{property.id}"),
            InlineKeyboardButton("📷 View Photos", callback_data=f"photos_{property.id}")
        ]
        keyboard.append(action_row)
        
        # Contact buttons
        contact_row = []
        if property.agents:
            contact_row.append(
                InlineKeyboardButton("📞 Contact Agent", callback_data=f"contact_agent_{property.id}")
            )
        
        contact_row.append(
            InlineKeyboardButton("📧 Request Info", callback_data=f"request_info_{property.id}")
        )
        keyboard.append(contact_row)
        
        # Navigation buttons
        nav_row = [
            InlineKeyboardButton("◀️ Back to Results", callback_data="back_to_results"),
            InlineKeyboardButton("🔍 New Search", callback_data="new_search")
        ]
        keyboard.append(nav_row)
        
        return InlineKeyboardMarkup(keyboard)
    
    def _format_price(self, price_str: Optional[str]) -> str:
        """Format price string for display."""
        if not price_str:
            return "Price not available"
        
        try:
            price = float(price_str)
            return f"${price:,.2f}"
        except (ValueError, TypeError):
            return str(price_str)
    
    def _get_status_emoji(self, status: Optional[str]) -> str:
        """Get emoji for property status."""
        if not status:
            return "❓"
        
        status_lower = status.lower()
        if status_lower == "active":
            return "🟢"
        elif status_lower == "sold":
            return "🔴"
        elif status_lower == "new":
            return "🆕"
        elif status_lower == "conditional":
            return "🟡"
        else:
            return "❓"
