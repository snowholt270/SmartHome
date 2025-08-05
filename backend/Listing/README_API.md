# Listing API Documentation

Here is the schema and help documentation for the provided API endpoint.

### **Home Listing Schema**

This schema outlines the structure of a single home listing object.

| Field | Type | Description |
| --- | --- | --- |
| **id** | integer | The unique identifier for the listing. |
| **address** | object | Contains the full address details of the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the address. |
| &nbsp;&nbsp;&nbsp;area | string | The larger area or region where the property is located. |
| &nbsp;&nbsp;&nbsp;city | string | The city where the property is located. |
| &nbsp;&nbsp;&nbsp;country | string | The country where the property is located. |
| &nbsp;&nbsp;&nbsp;district | string | The district or specific part of the city. |
| &nbsp;&nbsp;&nbsp;major_intersection | string | The nearest major intersection to the property. |
| &nbsp;&nbsp;&nbsp;neighborhood | string | The specific neighborhood of the property. |
| &nbsp;&nbsp;&nbsp;street_direction | string | The directional suffix of the street (e.g., S for South). |
| &nbsp;&nbsp;&nbsp;street_name | string | The name of the street. |
| &nbsp;&nbsp;&nbsp;street_number | string | The building or house number. |
| &nbsp;&nbsp;&nbsp;street_suffix | string | Additional street information (e.g., Villages). |
| &nbsp;&nbsp;&nbsp;unit_number | string | The apartment or unit number, if applicable. |
| &nbsp;&nbsp;&nbsp;zip_code | string | The postal or ZIP code. |
| &nbsp;&nbsp;&nbsp;state | string | The state or province. |
| &nbsp;&nbsp;&nbsp;community_code | string | A specific code for the community. |
| &nbsp;&nbsp;&nbsp;street_direction_prefix | string | The directional prefix of the street (e.g., N for North). |
| &nbsp;&nbsp;&nbsp;address_key | string | A unique key for the address. |
| **map_data** | object | Contains geographical data for the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the map data. |
| &nbsp;&nbsp;&nbsp;latitude | number | The latitude of the property. Can be null. |
| &nbsp;&nbsp;&nbsp;longitude | number | The longitude of the property. Can be null. |
| &nbsp;&nbsp;&nbsp;point | string | A geographical point representation. Can be null. |
| &nbsp;&nbsp;&nbsp;place_id | string | A unique identifier from a mapping service (e.g., Google Places). Can be null. |
| **office** | object | Information about the real estate office. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the office. |
| &nbsp;&nbsp;&nbsp;brokerage_name | string | The name of the brokerage firm. |
| **taxes** | object | Tax information for the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the tax information. |
| &nbsp;&nbsp;&nbsp;annual_amount | string | The annual tax amount. |
| &nbsp;&nbsp;&nbsp;assessment_year | integer | The year of the tax assessment. |
| **timestamps** | object | Various dates and times related to the listing's lifecycle. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the timestamps. |
| &nbsp;&nbsp;&nbsp;idx_updated | string (datetime) | The timestamp when the IDX data was last updated. |
| &nbsp;&nbsp;&nbsp;listing_updated | string (datetime) | The timestamp when the listing was last updated. |
| &nbsp;&nbsp;&nbsp;photos_updated | string (datetime) | The timestamp when the photos were last updated. |
| &nbsp;&nbsp;&nbsp;conditional_expiry_date | string (datetime) | The date when a conditional offer expires. Can be null. |
| &nbsp;&nbsp;&nbsp;terminated_date | string (datetime) | The date the listing was terminated. Can be null. |
| &nbsp;&nbsp;&nbsp;suspended_date | string (datetime) | The date the listing was suspended. Can be null. |
| &nbsp;&nbsp;&nbsp;listing_entry_date | string (datetime) | The date the listing was first entered. |
| &nbsp;&nbsp;&nbsp;closed_date | string (datetime) | The date the sale was closed. Can be null. |
| &nbsp;&nbsp;&nbsp;unavailable_date | string (datetime) | The date the property became unavailable. Can be null. |
| &nbsp;&nbsp;&nbsp;expiry_date | string (datetime) | The date the listing agreement expires. |
| &nbsp;&nbsp;&nbsp;extension_entry_date | string (datetime) | The date an extension to the listing was entered. Can be null. |
| &nbsp;&nbsp;&nbsp;possession_date | string (datetime) | The date the new owner takes possession. |
| &nbsp;&nbsp;&nbsp;repliers_updated_on | string (datetime) | The timestamp when repliers were updated. |
| **commercial** | object | Details specific to commercial properties. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the commercial details. |
| &nbsp;&nbsp;&nbsp;amps | string | The electrical amperage. Can be null. |
| &nbsp;&nbsp;&nbsp;area_influences | object | Factors influencing the area. |
| &nbsp;&nbsp;&nbsp;bay_size | object | The size of the bay(s). |
| &nbsp;&nbsp;&nbsp;expenses | object | Various expenses associated with the property. |
| &nbsp;&nbsp;&nbsp;business_type | string | The type of business the property is suited for. |
| &nbsp;&nbsp;&nbsp;ceiling_height_inches | string | The ceiling height in inches. |
| &nbsp;&nbsp;&nbsp;ceiling_height_feet | string | The ceiling height in feet. |
| &nbsp;&nbsp;&nbsp;freestanding | string | Indicates if the building is freestanding. |
| &nbsp;&nbsp;&nbsp;industrial_area_code | string | A code for the industrial area. |
| &nbsp;&nbsp;&nbsp;lot_code | string | A code for the lot. |
| &nbsp;&nbsp;&nbsp;list_price_code | string | A code for the list price. |
| &nbsp;&nbsp;&nbsp;min_lease_term_months | string | The minimum lease term in months. |
| &nbsp;&nbsp;&nbsp;retail_area | string | The area designated for retail. |
| &nbsp;&nbsp;&nbsp;retail_area_code | string | A code for the retail area. |
| &nbsp;&nbsp;&nbsp;shipping_doors | object | Information about shipping doors. |
| &nbsp;&nbsp;&nbsp;max_lease_term_months | string | The maximum lease term in months. |
| &nbsp;&nbsp;&nbsp;total_area_code | string | A code for the total area. |
| &nbsp;&nbsp;&nbsp;tax_type | string | The type of tax (e.g., Annual). |
| &nbsp;&nbsp;&nbsp;utilities | string | The available utilities. |
| &nbsp;&nbsp;&nbsp;seller_property_info_statement | string | Indicates if a seller property information statement is available. |
| &nbsp;&nbsp;&nbsp;water | string | The source of water. |
| &nbsp;&nbsp;&nbsp;zoning | string | The zoning classification. |
| **details** | object | Detailed information about the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the details. |
| &nbsp;&nbsp;&nbsp;air_conditioning | string | Indicates if there is air conditioning. |
| &nbsp;&nbsp;&nbsp;basement1 | string | The type of basement. |
| &nbsp;&nbsp;&nbsp;basement2 | string | Additional basement information. Can be null. |
| &nbsp;&nbsp;&nbsp;central_vac | string | Indicates if there is a central vacuum system. |
| &nbsp;&nbsp;&nbsp;den | string | Indicates if there is a den. |
| &nbsp;&nbsp;&nbsp;description | string | A description of the property. |
| &nbsp;&nbsp;&nbsp;garage | string | The number of garage spaces. |
| &nbsp;&nbsp;&nbsp;heating | string | The type of heating. |
| &nbsp;&nbsp;&nbsp;num_bathrooms | integer | The total number of bathrooms. |
| &nbsp;&nbsp;&nbsp;sqft | string | The total square footage of the property. |
| &nbsp;&nbsp;&nbsp;style | string | The architectural style of the property. |
| &nbsp;&nbsp;&nbsp;year_built | string | The year the property was built. |
| &nbsp;&nbsp;&nbsp;bathrooms | array | An array of objects detailing each bathroom. |
| &nbsp;&nbsp;&nbsp;elevator | boolean | Indicates if there is an elevator. |
| &nbsp;&nbsp;&nbsp;exterior_construction1 | string | The primary exterior construction material. |
| &nbsp;&nbsp;&nbsp;exterior_construction2 | string | The secondary exterior construction material. |
| &nbsp;&nbsp;&nbsp;extras | array | A list of extra features. |
| &nbsp;&nbsp;&nbsp;furnished | boolean | Indicates if the property is furnished. |
| &nbsp;&nbsp;&nbsp;numbath_rooms_Plus | integer | The number of additional partial bathrooms. |
| &nbsp;&nbsp;&nbsp;num_bedrooms | integer | The number of bedrooms. |
| &nbsp;&nbsp;&nbsp;num_bedrooms_plus | integer | The number of additional rooms that could be used as bedrooms. |
| &nbsp;&nbsp;&nbsp;num_fireplaces | integer | The number of fireplaces. |
| &nbsp;&nbsp;&nbsp;num_arage_spaces | integer | The number of garage spaces. |
| &nbsp;&nbsp;&nbsp;num_parking_spaces | integer | The total number of parking spaces. |
| &nbsp;&nbsp;&nbsp;num_rooms | integer | The total number of rooms. |
| &nbsp;&nbsp;&nbsp;num_rooms_plus | integer | The number of additional rooms. |
| &nbsp;&nbsp;&nbsp;patio | string | Information about the patio. |
| &nbsp;&nbsp;&nbsp;property_type | string | The type of property (e.g., Single Family). |
| &nbsp;&nbsp;&nbsp;swimming_pool | boolean | Indicates if there is a swimming pool. |
| &nbsp;&nbsp;&nbsp;virtual_tourUrl | string | A URL for a virtual tour. |
| &nbsp;&nbsp;&nbsp;land_access_type | string | The type of land access. |
| &nbsp;&nbsp;&nbsp;view_type | string | The type of view from the property. |
| &nbsp;&nbsp;&nbsp;zoning_description | string | A description of the zoning. |
| &nbsp;&nbsp;&nbsp;analytics_clicks | integer | The number of clicks on the listing for analytics purposes. |
| &nbsp;&nbsp;&nbsp;more_information_link | string | A link for more information. |
| &nbsp;&nbsp;&nbsp;alternate_URL_ideo_link | string | An alternate URL for a video. |
| &nbsp;&nbsp;&nbsp;flooring_type | array | A list of flooring types in the property. |
| &nbsp;&nbsp;&nbsp;foundation_type | string | The type of foundation. |
| &nbsp;&nbsp;&nbsp;landscape_features | array | A list of landscape features. |
| &nbsp;&nbsp;&nbsp;fire_protection | array | A list of fire protection features. |
| &nbsp;&nbsp;&nbsp;roof_materials | array | A list of roofing materials. |
| &nbsp;&nbsp;&nbsp;farm_type | string | The type of farm, if applicable. |
| &nbsp;&nbsp;&nbsp;zoning_type | string | The type of zoning. |
| &nbsp;&nbsp;&nbsp;business_type | string | The type of business. |
| &nbsp;&nbsp;&nbsp;business_sub_type | string | The sub-type of business. |
| &nbsp;&nbsp;&nbsp;land_disposition | string | Information about the land disposition. |
| &nbsp;&nbsp;&nbsp;storage_type | string | The type of storage available. |
| &nbsp;&nbsp;&nbsp;construction_style_splitLevel | string | Information about the split-level construction style. |
| &nbsp;&nbsp;&nbsp;construction_status | string | The current status of construction. |
| &nbsp;&nbsp;&nbsp;loading_type | string | The type of loading docks. |
| &nbsp;&nbsp;&nbsp;ceiling_type | string | The type of ceiling. |
| &nbsp;&nbsp;&nbsp;live_streamEventURL | string | A URL for a live stream event. |
| &nbsp;&nbsp;&nbsp;energuide_rating | string | The EnerGuide rating of the property. |
| &nbsp;&nbsp;&nbsp;amperage | string | The electrical amperage. |
| &nbsp;&nbsp;&nbsp;sewer_type | string | The type of sewer system. Can be null. |
| &nbsp;&nbsp;&nbsp;family_room | boolean | Indicates if there is a family room. |
| &nbsp;&nbsp;&nbsp;zoning | string | The zoning classification. |
| &nbsp;&nbsp;&nbsp;driveway | string | The type of driveway. |
| &nbsp;&nbsp;&nbsp;lease_terms | string | The terms of the lease. |
| &nbsp;&nbsp;&nbsp;central_airConditioning | boolean | Indicates if there is central air conditioning. |
| &nbsp;&nbsp;&nbsp;certification_level | string | The level of certification. |
| &nbsp;&nbsp;&nbsp;energy_certification | string | Information about energy certification. |
| &nbsp;&nbsp;&nbsp;park_costMonthly | string | The monthly cost for parking. |
| &nbsp;&nbsp;&nbsp;common_elements_included | boolean | Indicates if common elements are included. |
| &nbsp;&nbsp;&nbsp;green_property_information_statement | string | Information from a green property statement. |
| &nbsp;&nbsp;&nbsp;handicapped_equipped | boolean | Indicates if the property is handicapped equipped. |
| &nbsp;&nbsp;&nbsp;laundry_level | string | The level where the laundry is located. |
| &nbsp;&nbsp;&nbsp;numkitchens | integer | The number of kitchens. |
| &nbsp;&nbsp;&nbsp;num_kitchens_plus | integer | The number of additional kitchenettes. |
| &nbsp;&nbsp;&nbsp;sqft_range | string | The range of square footage. |
| &nbsp;&nbsp;&nbsp;num_driveway_spaces | integer | The number of driveway spaces. |
| &nbsp;&nbsp;&nbsp;HOAFee | string | The primary HOA fee. |
| &nbsp;&nbsp;&nbsp;HOAFee2 | string | A secondary HOA fee. |
| &nbsp;&nbsp;&nbsp;HOAFee3 | string | A tertiary HOA fee. |
| &nbsp;&nbsp;&nbsp;water_source | string | The source of water. |
| &nbsp;&nbsp;&nbsp;water_front | boolean | Indicates if the property is waterfront. |
| &nbsp;&nbsp;&nbsp;num_bathrooms_half | integer | The number of half bathrooms. |
| **lot** | object | Information about the property's lot. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the lot information. |
| &nbsp;&nbsp;&nbsp;acres | string | The size of the lot in acres. |
| &nbsp;&nbsp;&nbsp;depth | string | The depth of the lot. |
| &nbsp;&nbsp;&nbsp;legal_description | string | The legal description of the lot. |
| &nbsp;&nbsp;&nbsp;measurement | string | The unit of measurement for the lot dimensions. |
| &nbsp;&nbsp;&nbsp;width | string | The width of the lot. |
| &nbsp;&nbsp;&nbsp;size | string | The total size of the lot. |
| &nbsp;&nbsp;&nbsp;source | string | The source of the lot information. |
| &nbsp;&nbsp;&nbsp;irregular | boolean | Indicates if the lot has an irregular shape. |
| &nbsp;&nbsp;&nbsp;dimensions_source | string | The source of the lot dimensions. |
| &nbsp;&nbsp;&nbsp;dimensions | string | The dimensions of the lot. |
| &nbsp;&nbsp;&nbsp;square_feet | string | The size of the lot in square feet. |
| &nbsp;&nbsp;&nbsp;features | array | A list of lot features. |
| &nbsp;&nbsp;&nbsp;taxLot | string | The tax lot number. |
| **open_house** | object | Information about any scheduled open houses. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the open house information. |
| &nbsp;&nbsp;&nbsp;date | string (date) | The date of the open house. Can be null. |
| &nbsp;&nbsp;&nbsp;start_time | string (time) | The start time of the open house. Can be null. |
| &nbsp;&nbsp;&nbsp;end_time | string (time) | The end time of the open house. Can be null. |
| &nbsp;&nbsp;&nbsp;type | string | The type of open house. Can be null. |
| &nbsp;&nbsp;&nbsp;status | string | The status of the open house. Can be null. |
| &nbsp;&nbsp;&nbsp;timezone | string | The timezone for the open house times. |
| **rooms** | object | Information about the rooms in the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the room information. |
| &nbsp;&nbsp;&nbsp;rooms | array | A list of room objects. |
| **agents** | array | A list of agent objects associated with the listing. Can be null. |
| **images** | array | A list of image objects for the property. |
| &nbsp;&nbsp;&nbsp;id | integer | The unique identifier for the image. |
| &nbsp;&nbsp;&nbsp;image_url | string | The URL of the image. |
| &nbsp;&nbsp;&nbsp;listing | integer | The ID of the listing the image belongs to. |
| **mls_number** | string | The Multiple Listing Service number. |
| **resource** | string | A resource identifier. |
| **status** | string | The current status of the listing (e.g., Active). |
| **property_class** | string | The classification of the property (e.g., ResidentialProperty). |
| **type** | string | The type of listing (e.g., Lease). |
| **list_price** | string | The asking price for the property. |
| **list_date** | string (datetime) | The date the property was listed. |
| **last_status** | string | The previous status of the listing. |
| **sold_price** | string | The price the property was sold for. Can be null. |
| **sold_date** | string (datetime) | The date the property was sold. Can be null. |
| **original_price** | string | The original asking price. |
| **assignment** | string | Information about an assignment sale. Can be null. |
| **photo_count** | integer | The number of photos available for the listing. |
| **occupancy** | string | The occupancy status of the property. |
| **updated_on** | string (datetime) | The timestamp of the last update. |
| **coop_compensation** | string | The compensation offered to a cooperating broker. |
| **board_id** | integer | The identifier for the real estate board. |
| **simple_days_on_market** | integer | The number of days the property has been on the market. |
| **standard_status** | string | A standardized status of the listing. |
| **nearby_amenities** | string | A description of nearby amenities. |
| **permissions** | integer | A code representing permissions for the listing data. |

### **API Endpoint Help**

This document provides guidance on how to use the filters and ordering options for the `/listing/listings/` endpoint.

#### **Filtering**

You can filter the list of listings by appending query parameters to the URL.

**Field Filters:**

*   **`status__contains`**: Filters for listings where the status contains the specified string.
    *   Example: `/listing/listings/?status__contains=Act`
*   **`status__in`**: Filters for listings where the status is one of the specified comma-separated values.
    *   Example: `/listing/listings/?status__in=Active,Pending`
*   **`property_class`**: Filters for listings with a specific property class.
    *   Example: `/listing/listings/?property_class=ResidentialProperty`
*   **`property_class__in`**: Filters for listings where the property class is one of the specified comma-separated values.
    *   Example: `/listing/listings/?property_class__in=ResidentialProperty,CommercialProperty`
*   **`type`**: Filters for listings of a specific type.
    *   Example: `/listing/listings/?type=Lease`
*   **`type__in`**: Filters for listings where the type is one of the specified comma-separated values.
    *   Example: `/listing/listings/?type__in=Lease,Sale`
*   **`list_price`**: Filters for listings with a specific list price.
    *   Example: `/listing/listings/?list_price=250000.00`
*   **`list_price__gte`**: Filters for listings with a list price greater than or equal to the specified value.
    *   Example: `/listing/listings/?list_price__gte=500000.00`
*   **`list_price__lte`**: Filters for listings with a list price less than or equal to the specified value.
    *   Example: `/listing/listings/?list_price__lte=1000000.00`
*   **`sold_price`**: Filters for listings with a specific sold price.
    *   Example: `/listing/listings/?sold_price=240000.00`
*   **`sold_price__gte`**: Filters for listings with a sold price greater than or equal to the specified value.
    *   Example: `/listing/listings/?sold_price__gte=480000.00`
*   **`sold_price__lte`**: Filters for listings with a sold price less than or equal to the specified value.
    *   Example: `/listing/listings/?sold_price__lte=950000.00`
*   **`photo_count`**: Filters for listings with a specific number of photos.
    *   Example: `/listing/listings/?photo_count=10`
*   **`photo_count__gte`**: Filters for listings with a photo count greater than or equal to the specified value.
    *   Example: `/listing/listings/?photo_count__gte=5`
*   **`photo_count__lte`**: Filters for listings with a photo count less than or equal to the specified value.
    *   Example: `/listing/listings/?photo_count__lte=20`
*   **`simple_days_on_market`**: Filters for listings with a specific number of days on the market.
    *   Example: `/listing/listings/?simple_days_on_market=30`
*   **`simple_days_on_market__gte`**: Filters for listings with days on market greater than or equal to the specified value.
    *   Example: `/listing/listings/?simple_days_on_market__gte=15`
*   **`simple_days_on_market__lte`**: Filters for listings with days on market less than or equal to the specified value.
    *   Example: `/listing/listings/?simple_days_on_market__lte=60`
*   **`standard_status`**: Filters for listings with a specific standard status.
    *   Example: `/listing/listings/?standard_status=Conditional`
*   **`standard_status__in`**: Filters for listings where the standard status is one of the specified comma-separated values.
    *   Example: `/listing/listings/?standard_status__in=Conditional,Pending`
*   **`occupancy`**: Filters for listings with a specific occupancy status.
    *   Example: `/listing/listings/?occupancy=Flexible`
*   **`occupancy__in`**: Filters for listings where the occupancy is one of the specified comma-separated values.
    *   Example: `/listing/listings/?occupancy__in=Flexible,Vacant`
*   **`board_id`**: Filters for listings with a specific board ID.
    *   Example: `/listing/listings/?board_id=5`
*   **`address__city`**: Filters for listings in a specific city.
    *   Example: `/listing/listings/?address__city=Williamsville`
*   **`address__city__contains`**: Filters for listings where the city name contains the specified string.
    *   Example: `/listing/listings/?address__city__contains=ville`
*   **`address__state`**: Filters for listings in a specific state.
    *   Example: `/listing/listings/?address__state=Ontario`
*   **`address__state__contains`**: Filters for listings where the state name contains the specified string.
    *   Example: `/listing/listings/?address__state__contains=Ont`
*   **`address__zip_code`**: Filters for listings with a specific zip code.
    *   Example: `/listing/listings/?address__zip_code=84058`
*   **`address__zip_code__contains`**: Filters for listings where the zip code contains the specified string.
    *   Example: `/listing/listings/?address__zip_code__contains=840`
*   **`details__num_bedrooms`**: Filters for listings with a specific number of bedrooms.
    *   Example: `/listing/listings/?details__num_bedrooms=3`
*   **`details__num_bedrooms__gte`**: Filters for listings with a number of bedrooms greater than or equal to the specified value.
    *   Example: `/listing/listings/?details__num_bedrooms__gte=2`
*   **`details__num_bedrooms__lte`**: Filters for listings with a number of bedrooms less than or equal to the specified value.
    *   Example: `/listing/listings/?details__num_bedrooms__lte=4`
*   **`details__num_bathrooms_half`**: Filters for listings with a specific number of half bathrooms.
    *   Example: `/listing/listings/?details__num_bathrooms_half=1`
*   **`details__num_bathrooms_half__gte`**: Filters for listings with a number of half bathrooms greater than or equal to the specified value.
    *   Example: `/listing/listings/?details__num_bathrooms_half__gte=1`
*   **`details__num_bathrooms_half__lte`**: Filters for listings with a number of half bathrooms less than or equal to the specified value.
    *   Example: `/listing/listings/?details__num_bathrooms_half__lte=2`
*   **`details__sqft`**: Filters for listings with a specific square footage.
    *   Example: `/listing/listings/?details__sqft=2000`
*   **`details__sqft__gte`**: Filters for listings with a square footage greater than or equal to the specified value.
    *   Example: `/listing/listings/?details__sqft__gte=1500`
*   **`details__sqft__lte`**: Filters for listings with a square footage less than or equal to the specified value.
    *   Example: `/listing/listings/?details__sqft__lte=2500`
*   **`details__year_built`**: Filters for listings built in a specific year.
    *   Example: `/listing/listings/?details__year_built=2005`
*   **`details__year_built__gte`**: Filters for listings built in or after the specified year.
    *   Example: `/listing/listings/?details__year_built__gte=2000`
*   **`details__year_built__lte`**: Filters for listings built in or before the specified year.
    *   Example: `/listing/listings/?details__year_built__lte=2010`
*   **`details__property_type`**: Filters for listings of a specific property type.
    *   Example: `/listing/listings/?details__property_type=there`
*   **`details__property_type__contains`**: Filters for listings where the property type contains the specified string.
    *   Example: `/listing/listings/?details__property_type__contains=the`
*   **`agents__first_name__contains`**: Filters for listings where at least one agent's first name contains the specified string.
    *   Example: `/listing/listings/?agents__first_name__contains=Jo`
*   **`agents__last_name__contains`**: Filters for listings where at least one agent's last name contains the specified string.
    *   Example: `/listing/listings/?agents__last_name__contains=Smi`
*   **`office__brokerage_name__contains`**: Filters for listings where the brokerage name contains the specified string.
    *   Example: `/listing/listings/?office__brokerage_name__contains=Blevins`
*   **`list_date__gte`**: Filters for listings with a list date on or after the specified date (YYYY-MM-DD).
    *   Example: `/listing/listings/?list_date__gte=2025-07-01`
*   **`list_date__lte`**: Filters for listings with a list date on or before the specified date (YYYY-MM-DD).
    *   Example: `/listing/listings/?list_date__lte=2025-07-31`
*   **`sold_date__gte`**: Filters for listings with a sold date on or after the specified date (YYYY-MM-DD).
    *   Example: `/listing/listings/?sold_date__gte=2025-07-01`
*   **`sold_date__lte`**: Filters for listings with a sold date on or before the specified date (YYYY-MM-DD).
    *   Example: `/listing/listings/?sold_date__lte=2025-07-31`
*   **`mls_number__contains`**: Filters for listings where the MLS number contains the specified string.
    *   Example: `/listing/listings/?mls_number__contains=inv689`
*   **`exclude_details_air_conditioning_is_null`**: Set to `true` to exclude listings where air conditioning information is not available.
    *   Example: `/listing/listings/?exclude_details_air_conditioning_is_null=true`
*   **`exclude_details_garage_is_null`**: Set to `true` to exclude listings where garage information is not available.
    *   Example: `/listing/listings/?exclude_details_garage_is_null=true`
*   **`details__swimming_pool`**: Set to `true` or `false` to filter for listings with or without a swimming pool.
    *   Example: `/listing/listings/?details__swimming_pool=true`
*   **`details__num_fireplaces__gte`**: Filters for listings with a number of fireplaces greater than or equal to the specified value.
    *   Example: `/listing/listings/?details__num_fireplaces__gte=1`

**Search:**

*   **`search`**: A general search parameter that typically searches across multiple fields.
    *   Example: `/listing/listings/?search=beautiful`

#### **Ordering**

You can sort the results by appending the `ordering` parameter to the URL. To sort in descending order, prefix the field name with a hyphen (`-`).

*   **`list_price`**: Sort by list price in ascending order.
    *   Example: `/listing/listings/?ordering=list_price`
*   **`-list_price`**: Sort by list price in descending order.
    *   Example: `/listing/listings/?ordering=-list_price`
*   **`sold_price`**: Sort by sold price in ascending order.
    *   Example: `/listing/listings/?ordering=sold_price`
*   **`-sold_price`**: Sort by sold price in descending order.
    *   Example: `/listing/listings/?ordering=-sold_price`
*   **`list_date`**: Sort by list date in ascending order.
    *   Example: `/listing/listings/?ordering=list_date`
*   **`-list_date`**: Sort by list date in descending order.
    *   Example: `/listing/listings/?ordering=-list_date`
*   **`sold_date`**: Sort by sold date in ascending order.
    *   Example: `/listing/listings/?ordering=sold_date`
*   **`-sold_date`**: Sort by sold date in descending order.
    *   Example: `/listing/listings/?ordering=-sold_date`
*   **`photo_count`**: Sort by photo count in ascending order.
    *   Example: `/listing/listings/?ordering=photo_count`
*   **`-photo_count`**: Sort by photo count in descending order.
    *   Example: `/listing/listings/?ordering=-photo_count`
*   **`simple_days_on_market`**: Sort by days on market in ascending order.
    *   Example: `/listing/listings/?ordering=simple_days_on_market`
*   **`-simple_days_on_market`**: Sort by days on market in descending order.
    *   Example: `/listing/listings/?ordering=-simple_days_on_market`
*   **`updated_on`**: Sort by the last updated timestamp in ascending order.
    *   Example: `/listing/listings/?ordering=updated_on`
*   **`-updated_on`**: Sort by the last updated timestamp in descending order.
    *   Example: `/listing/listings/?ordering=-updated_on`
*   **`address__city`**: Sort by city name in ascending order.
    *   Example: `/listing/listings/?ordering=address__city`
*   **`-address__city`**: Sort by city name in descending order.
    *   Example: `/listing/listings/?ordering=-address__city`
*   **`details__num_bedrooms`**: Sort by the number of bedrooms in ascending order.
    *   Example: `/listing/listings/?ordering=details__num_bedrooms`
*   **`-details__num_bedrooms`**: Sort by the number of bedrooms in descending order.
    *   Example: `/listing/listings/?ordering=-details__num_bedrooms`
*   **`details__sqft`**: Sort by square footage in ascending order.
    *   Example: `/listing/listings/?ordering=details__sqft`
*   **`-details__sqft`**: Sort by square footage in descending order.
    *   Example: `/listing/listings/?ordering=-details__sqft` 