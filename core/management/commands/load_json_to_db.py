from django.core.management.base import BaseCommand
import json
from decimal import Decimal
from django.utils.dateparse import parse_datetime
from core.models import Listing, Office, Taxes, Timestamps, Commercial, OpenHouse, Rooms, Agents, Address, MapData, Permissions, Images, Details, Lot



def safe_datetime(value):
    return parse_datetime(value) if value else None

def safe_decimal(value):
    try:
        return Decimal(value)
    except:
        return None

def import_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        listings = json.load(f)[0]["listings"]

    for item in listings:
        # Commercial
        c = item["commercial"]
        commercial_obj = Commercial.objects.create(
            amps=c.get("amps"),
            area_influences=c.get("areaInfluences", {}),
            bay_size=c.get("baySize", {}),
            expenses=c.get("expenses", {}),
            business_type=c.get("businessType"),
            ceiling_height_inches=c.get("ceilingHeightInches"),
            ceiling_height_feet=c.get("ceilingHeightFeet"),
            freestanding=c.get("freestanding"),
            industrial_area_code=c.get("industrialAreaCode"),
            lot_code=c.get("lotCode"),
            list_price_code=c.get("listPriceCode"),
            min_lease_term_months=c.get("minLeaseTermMonths"),
            retail_area=c.get("retailArea"),
            retail_area_code=c.get("retailAreaCode"),
            shipping_doors=c.get("shippingDoors", {}),
            max_lease_term_months=c.get("maxLeaseTermMonths"),
            total_area_code=c.get("totalAreaCode"),
            tax_type=c.get("taxType"),
            utilities=c.get("utilities"),
            seller_property_info_statement=c.get("sellerPropertyInfoStatement"),
            water=c.get("water"),
            zoning=c.get("zoning"),
        )

        # address
        address_obj = Address.objects.create(
            area=item.get("address", {}).get("area", ""),
            city=item.get("address", {}).get("city", ""),
            country=item.get("address", {}).get("country", ""),
            district=item.get("address", {}).get("district", ""),
            major_intersection=item.get("address", {}).get("majorIntersection", ""),
            neighborhood=item.get("address", {}).get("neighborhood", ""),
            street_direction=item.get("address", {}).get("streetDirection", ""),
            street_name=item.get("address", {}).get("streetName", ""),
            street_number=item.get("address", {}).get("streetNumber", ""),
            street_suffix=item.get("address", {}).get("streetSuffix", ""),
            unit_number=item.get("address", {}).get("unitNumber", ""),
            zip_code=item.get("address", {}).get("zip", ""),
            state=item.get("address", {}).get("state", ""),
            community_code=item.get("address", {}).get("communityCode", ""),
            street_direction_prefix=item.get("address", {}).get("streetDirectionPrefix", ""),
            address_key=item.get("address", {}).get("addressKey", ""),

        )

        # MapData
        map_data_obj = MapData.objects.create(
            latitude=item.get("mapData", {}).get("latitude"),
            longitude=item.get("mapData", {}).get("longitude"),
            point =item.get("mapData", {}).get("point"),
            place_id=item.get("mapData", {}).get("placeId"),
        )
        # Permissions

        permissions_obj = Permissions.objects.create(
            display_address_on_internet=item.get("permissions", {}).get("displayAddressOnInternet", False),
            display_public=item.get("permissions", {}).get("displayPublic", False),
            display_internet_entire_listing=item.get("permissions", {}).get("displayInternetEntireListing", False),
            
        )
        
        #details
        details_obj = Details.objects.create(
            air_conditioning=item.get("details", {}).get("airConditioning", ""),
            basement1=item.get("details", {}).get("basement1", ""),
            basement2=item.get("details", {}).get("basement2", ""),
            # appliances=item.get("details", {}).get("appliances", []),
            central_vac =item.get("details", {}).get("centralVac", False),
            den=item.get("details", {}).get("den", False),
            description=item.get("details", {}).get("description", ""),
            garage=item.get("details", {}).get("garage", ""),
            heating=item.get("details", {}).get("heatingType", ""),
            num_bathrooms=item.get("details", {}).get("numBathrooms", 0),
            property_type=item.get("details", {}).get("propertyType", ""),
            sqft=item.get("details", {}).get("sqft", 0),
            style=item.get("details", {}).get("style", ""),
            year_built=item.get("details", {}).get("yearBuilt", 0),
            zoning =item.get("details", {}).get("zoning", ""),
            water_source=item.get("details", {}).get("waterSource", ""),
            bathrooms=item.get("details", {}).get("bathrooms", []),
            elevator=item.get("details", {}).get("elevator", False),
            exterior_construction1=item.get("details", {}).get("exteriorConstruction1", ""),
            exterior_construction2=item.get("details", {}).get("exteriorConstruction2", ""),
            extras=item.get("details", {}).get("extras", []),
            furnished=item.get("details", {}).get("furnished", False),
            numbath_rooms_Plus=item.get("details", {}).get("numBathroomsPlus", 0),
            num_bedrooms=item.get("details", {}).get("numBedrooms", 0),
            num_bedrooms_plus=item.get("details", {}).get("numBedroomsPlus", 0),
            num_fireplaces=item.get("details", {}).get("numFireplaces", 0),
            num_arage_spaces=item.get("details", {}).get("numGarageSpaces", 0),
            num_parking_spaces=item.get("details", {}).get("numParkingSpaces", 0),
            num_rooms=item.get("details", {}).get("numRooms", 0),
            num_rooms_plus =item.get("details", {}).get("numRoomsPlus", 0),
            patio=item.get("details", {}).get("patio", ""),
           
            swimming_pool=item.get("details", {}).get("swimmingPool", False),
            virtual_tourUrl=item.get("details", {}).get("virtualTourUrl", ""),
            land_access_type=item.get("details", {}).get("landAccessType", ""),
            # land_sewer_type =item.get("details", {}).get("landSewer", ""),
            view_type=item.get("details", {}).get("viewType", ""),
            zoning_description=item.get("details", {}).get("zoningDescription", ""),
            analytics_clicks=item.get("details", {}).get("analyticsClicks", 0),
            more_information_link=item.get("details", {}).get("moreInformationLink", ""),
            alternate_URL_ideo_link=item.get("details", {}).get("alternateURLVideoLink", ""),
            flooring_type=item.get("details", {}).get("flooringType", []),
            foundation_type=item.get("details", {}).get("foundationType", ""),
            landscape_features=item.get("details", {}).get("landscapeFeatures", []),
            fire_protection=item.get("details", {}).get("fireProtection", []),
            roof_materials=item.get("details", {}).get("roofMaterials", []),
            farm_type=item.get("details", {}).get("farmType", ""),
            zoning_type=item.get("details", {}).get("zoningType", ""),
            business_type=item.get("details", {}).get("businessType", ""),
            business_sub_type=item.get("details", {}).get("businessSubType", ""),
            land_disposition=item.get("details", {}).get("landDisposition", ""),
            storage_type=item.get("details", {}).get("storageType", ""),
            construction_style_splitLevel =item.get("details", {}).get("constructionStyleSplitLevel", ""),
            construction_status=item.get("details", {}).get("constructionStatus", ""),
            loading_type=item.get("details", {}).get("loadingType", ""),
            ceiling_type=item.get("details", {}).get("ceilingType", ""),
            live_streamEventURL=item.get("details", {}).get("liveStreamEventURL", ""),
            energuide_rating=item.get("details", {}).get("energuideRating", ""),
            amperage = item.get("details", {}).get("amperage", 0),
            # sewer=item.get("details", {}).get("sewer", ""),
            family_room=item.get("details", {}).get("familyRoom", False),
          
            driveway=item.get("details", {}).get("driveway", ""),
            lease_terms=item.get("details", {}).get("leaseTerms", ""),
            central_airConditioning=item.get("details", {}).get("centralAirConditioning", False),
            certification_level=item.get("details", {}).get("certificationLevel", ""),
            energy_certification=item.get("details", {}).get("energyCertification", ""),
            park_costMonthly=item.get("details", {}).get("parkCostMonthly", 0),
            common_elements_included=item.get("details", {}).get("commonElementsIncluded", False),
            green_property_information_statement=item.get("details", {}).get("greenPropertyInformationStatement", ""),
            handicapped_equipped =item.get("details", {}).get("handicappedEquipped", False),
            laundry_level=item.get("details", {}).get("laundryLevel", ""),
            numkitchens=item.get("details", {}).get("numKitchens", 0),
            num_kitchens_plus=item.get("details", {}).get("numKitchensPlus", 0),
            sqft_range=item.get("details", {}).get("sqftRange", ""),
            num_driveway_spaces=item.get("details", {}).get("numDrivewaySpaces", 0),
            HOAFee=item.get("details", {}).get("HOAFee", 0),
            HOAFee2=item.get("details", {}).get("HOAFee2", 0),
            HOAFee3=item.get("details", {}).get("HOAFee3", 0),
           
            water_front=item.get("details", {}).get("waterfront", False),
            num_bathrooms_half=item.get("details", {}).get("numBathroomsHalf", 0),
            
            
        )
        
        #LOT
        lot_obj = Lot.objects.create(
            acres=item.get("lot", {}).get("acres", 0),
            depth=item.get("lot", {}).get("depth", 0),
            irregular=item.get("lot", {}).get("irregular", False),
            legal_description=item.get("lot", {}).get("legalDescription", ""),
            measurement=item.get("lot", {}).get("measurementType", ""),
            width=item.get("lot", {}).get("width", 0),
            size=item.get("lot", {}).get("size", ""),
            source=item.get("lot", {}).get("source", ""),
            dimensions_source =item.get("lot", {}).get("dimensionsSource", ""),
            dimensions=item.get("lot", {}).get("dimensions", ""),
            square_feet=item.get("lot", {}).get("squareFeet", 0),
            features=item.get("lot", {}).get("features", []),
            taxLot=item.get("lot", {}).get("taxLot", ""),

        )

        # Office
        office_obj, _ = Office.objects.get_or_create(
            brokerage_name=item.get("office", {}).get("brokerageName", "")
        )

        # OpenHouse
        oh = item.get("openHouse", [])
        open_house_obj = None
        if oh:
            o = oh[0]
            open_house_obj = OpenHouse.objects.create(
                date=safe_datetime(o.get("date")),
                start_time = safe_datetime(o.get("startTime")),
                end_time=safe_datetime(o.get("endTime")),
                type=o.get("type"),
                status=o.get("status"),
                timezone=o.get("TZ")
            )

        # Rooms
        rooms_obj = Rooms.objects.create(rooms=item.get("rooms", []))


        # Taxes
        taxes_obj = Taxes.objects.create(
            annual_amount=safe_decimal(item["taxes"]["annualAmount"]),
            assessment_year=int(item["taxes"]["assessmentYear"])
        )

        # Timestamps
        t = item["timestamps"]
        timestamps_obj = Timestamps.objects.create(
            idx_updated=safe_datetime(t.get("idxUpdated")),
            listing_updated=safe_datetime(t.get("listingUpdated")),
            photos_updated=safe_datetime(t.get("photosUpdated") or t.get("listingUpdated")),
            conditional_expiry_date=safe_datetime(t.get("conditionalExpiryDate")),
            terminated_date=safe_datetime(t.get("terminatedDate")),
            suspended_date=safe_datetime(t.get("suspendedDate")),
            listing_entry_date=safe_datetime(t.get("listingEntryDate") or t.get("listingUpdated")),
            closed_date=safe_datetime(t.get("closedDate")),
            unavailable_date=safe_datetime(t.get("unavailableDate")),
            expiry_date=safe_datetime(t.get("expiryDate") or t.get("listingUpdated")),
            extension_entry_date=safe_datetime(t.get("extensionEntryDate")),
            possession_date=t.get("possessionDate"),
            repliers_updated_on=t.get("repliersUpdatedOn"),
        )
        # agents
        agents_data = item.get("agents", [])
        agents_list = []
        for agent in agents_data:
            agent_obj, _ = Agents.objects.get_or_create(
                agent_id=agent.get("agentId", ""),
                agent_number=agent.get("agentNumber", ""),
                first_name=agent.get("firstName", ""),
                last_name=agent.get("lastName", ""),
                middle_name=agent.get("middleName", ""),
                office=office_obj,
                phone=agent.get("phone", ""),
                email=agent.get("email", ""),
                photo_url=agent.get("photoUrl", ""),
                social_media=agent.get("socialMedia", {}),
                display_on_internet=agent.get("displayOnInternet", False),

            )
            agents_list.append(agent_obj)


        # Listing
        listing_obj = Listing.objects.create(
            mls_number=item["mlsNumber"],
            resource=item["resource"],
            status=item["status"],
            property_class=item["class"],
            type=item["type"],
            list_price=safe_decimal(item["listPrice"]),
            list_date=safe_datetime(item["listDate"]),
            last_status=item["lastStatus"],
            sold_price=safe_decimal(item.get("soldPrice")) if item.get("soldPrice") else None,
            sold_date=safe_datetime(item.get("soldDate")),
            original_price=item["originalPrice"],
            assignment=item["assignment"],
            address=address_obj,
            map_data=map_data_obj,
            office=office_obj,
            taxes=taxes_obj,
            timestamps=timestamps_obj,
            commercial=commercial_obj,
            photo_count=0,
            occupancy=item["occupancy"],
            updated_on=safe_datetime(t.get("listingUpdated")),
            coop_compensation=item["coopCompensation"],
            board_id=int(item["boardId"]),
            simple_days_on_market=int(item["simpleDaysOnMarket"]),
            standard_status=item["standardStatus"],
            permissions=permissions_obj,
            details=details_obj,
            lot=lot_obj,
            nearby_amenities="",
            open_house=open_house_obj,
            rooms=rooms_obj,
            # agents=agent_obj
        )

        # images
        for image in item.get("images", []):
            Images.objects.create(
                image_url=image,
                listing =listing_obj
            )
    print( "Data imported successfully")

class Command(BaseCommand):
    help = 'Import listings from JSON file into the database'

    def handle(self, *args, **kwargs):
        print("🚀 Starting import...")
        import_data("data/synthetic_1000_listings_unique.json")
        print("✅ Done")