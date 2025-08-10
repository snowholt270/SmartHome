from django.core.management.base import BaseCommand
import json
from decimal import Decimal
from django.utils.dateparse import parse_datetime
from core.models import Listing, Office, Taxes, Timestamps, Commercial, OpenHouse, Rooms, Agents, Address, MapData, Permissions, Images, Details, Lot



def safe_datetime(value):
    return parse_datetime(value) if value else None

def safe_decimal(value):
    try:
        return Decimal(str(value)) if value else None
    except:
        return None

def safe_int(value):
    try:
        return int(value) if value else 0
    except:
        return 0

def safe_float(value):
    try:
        return float(value) if value else None
    except:
        return None

def safe_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ['true', '1', 'yes', 'y']
    return False

def import_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        # Handle both formats: direct array or nested under "listings" key
        if isinstance(data, list) and len(data) > 0 and "listings" in data[0]:
            listings = data[0]["listings"]
        elif isinstance(data, list):
            listings = data
        else:
            listings = data.get("listings", [])

    print(f"Found {len(listings)} listings to import")
    
    for i, item in enumerate(listings):
        try:
            print(f"Processing listing {i+1}/{len(listings)}: {item.get('mlsNumber', 'Unknown')}")
            
            # Commercial
            c = item.get("commercial", {})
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

            # Address
            addr = item.get("address", {})
            address_obj = Address.objects.create(
                area=addr.get("area", ""),
                city=addr.get("city", ""),
                country=addr.get("country", ""),
                district=addr.get("district", ""),
                major_intersection=addr.get("majorIntersection", ""),
                neighborhood=addr.get("neighborhood", ""),
                street_direction=addr.get("streetDirection", ""),
                street_name=addr.get("streetName", ""),
                street_number=addr.get("streetNumber", ""),
                street_suffix=addr.get("streetSuffix", ""),
                unit_number=addr.get("unitNumber", ""),
                zip_code=addr.get("zip", ""),
                state=addr.get("state", ""),
                community_code=addr.get("communityCode", ""),
                street_direction_prefix=addr.get("streetDirectionPrefix", ""),
                address_key=addr.get("addressKey", ""),
            )

            # MapData - Fixed field mapping to match JSON structure
            map_data = item.get("map", {})
            map_data_obj = MapData.objects.create(
                latitude=safe_float(map_data.get("latitude")),
                longitude=safe_float(map_data.get("longitude")),
                point=map_data.get("point"),
                place_id=map_data.get("placeId"),
            )
            
            # Permissions
            perms = item.get("permissions", {})
            permissions_obj = Permissions.objects.create(
                display_address_on_internet=safe_bool(perms.get("displayAddressOnInternet")),
                display_public=safe_bool(perms.get("displayPublic")),
                display_internet_entire_listing=safe_bool(perms.get("displayInternetEntireListing")),
            )
            
            # Details - Fixed field mappings to match JSON structure
            details = item.get("details", {})
            details_obj = Details.objects.create(
                air_conditioning=details.get("airConditioning", ""),
                basement1=details.get("basement1", ""),
                basement2=details.get("basement2", ""),
                central_vac=safe_bool(details.get("centralVac")),
                den=safe_bool(details.get("den")),
                description=details.get("description", ""),
                garage=details.get("garage", ""),
                heating=details.get("heating", ""),
                num_bathrooms=safe_int(details.get("numBathrooms")),
                property_type=details.get("propertyType", ""),
                sqft=details.get("sqft", ""),
                style=details.get("style", ""),
                year_built=details.get("yearBuilt", ""),
                zoning=details.get("zoning", ""),
                water_source=details.get("waterSource", ""),
                bathrooms=details.get("bathrooms", []),
                elevator=safe_bool(details.get("elevator")),
                exterior_construction1=details.get("exteriorConstruction1", ""),
                exterior_construction2=details.get("exteriorConstruction2", ""),
                extras=details.get("extras", []),
                furnished=safe_bool(details.get("furnished")),
                numbath_rooms_Plus=safe_int(details.get("numBathroomsPlus")),
                num_bedrooms=safe_int(details.get("bedrooms")),
                num_bedrooms_plus=safe_int(details.get("bedrooms")),
                num_fireplaces=safe_int(details.get("numFireplaces")),
                num_arage_spaces=safe_int(details.get("numGarageSpaces")),
                num_parking_spaces=safe_int(details.get("numParkingSpaces")),
                num_rooms=safe_int(details.get("numRooms")),
                num_rooms_plus=safe_int(details.get("numRoomsPlus")),
                patio=details.get("patio", ""),
                swimming_pool=safe_bool(details.get("swimmingPool")),
                virtual_tourUrl=details.get("virtualTourUrl", ""),
                land_access_type=details.get("landAccessType", ""),
                view_type=details.get("viewType", ""),
                zoning_description=details.get("zoningDescription", ""),
                analytics_clicks=safe_int(details.get("analyticsClicks")),
                more_information_link=details.get("moreInformationLink", ""),
                alternate_URL_ideo_link=details.get("alternateURLVideoLink", ""),
                flooring_type=details.get("flooringType", []),
                foundation_type=details.get("foundationType", ""),
                landscape_features=details.get("landscapeFeatures", []),
                fire_protection=details.get("fireProtection", []),
                roof_materials=details.get("roofMaterials", []),
                farm_type=details.get("farmType", ""),
                zoning_type=details.get("zoningType", ""),
                business_type=details.get("businessType", ""),
                business_sub_type=details.get("businessSubType", ""),
                land_disposition=details.get("landDisposition", ""),
                storage_type=details.get("storageType", ""),
                construction_style_splitLevel=details.get("constructionStyleSplitLevel", ""),
                construction_status=details.get("constructionStatus", ""),
                loading_type=details.get("loadingType", ""),
                ceiling_type=details.get("ceilingType", ""),
                live_streamEventURL=details.get("liveStreamEventURL", ""),
                energuide_rating=details.get("energuideRating", ""),
                amperage=details.get("amperage", ""),
                family_room=safe_bool(details.get("familyRoom")),
                driveway=details.get("driveway", ""),
                lease_terms=details.get("leaseTerms", ""),
                central_airConditioning=safe_bool(details.get("centralAirConditioning")),
                certification_level=details.get("certificationLevel", ""),
                energy_certification=details.get("energyCertification", ""),
                park_costMonthly=safe_decimal(details.get("parkCostMonthly")),
                common_elements_included=safe_bool(details.get("commonElementsIncluded")),
                green_property_information_statement=details.get("greenPropertyInformationStatement", ""),
                handicapped_equipped=safe_bool(details.get("handicappedEquipped")),
                laundry_level=details.get("laundryLevel", ""),
                numkitchens=safe_int(details.get("numKitchens")),
                num_kitchens_plus=safe_int(details.get("numKitchensPlus")),
                sqft_range=details.get("sqftRange", ""),
                num_driveway_spaces=safe_int(details.get("numDrivewaySpaces")),
                HOAFee=safe_decimal(details.get("HOAFee")),
                HOAFee2=safe_decimal(details.get("HOAFee2")),
                HOAFee3=safe_decimal(details.get("HOAFee3")),
                water_front=safe_bool(details.get("waterfront")),
                num_bathrooms_half=safe_int(details.get("numBathroomsHalf")),
            )
            
            # LOT - Fixed field mappings to match JSON structure
            lot_data = item.get("lot", {})
            lot_obj = Lot.objects.create(
                acres=lot_data.get("acres", ""),
                depth=lot_data.get("depth", ""),
                irregular=safe_bool(lot_data.get("irregular")),
                legal_description=lot_data.get("legalDescription", ""),
                measurement=lot_data.get("measurement", ""),
                width=lot_data.get("width", ""),
                size=lot_data.get("size", ""),
                source=lot_data.get("source", ""),
                dimensions_source=lot_data.get("dimensionsSource", ""),
                dimensions=lot_data.get("dimensions", ""),
                square_feet=safe_decimal(lot_data.get("squareFeet")),
                features=lot_data.get("features", []),
                taxLot=lot_data.get("taxLot", ""),
            )

            # Office
            office_obj, _ = Office.objects.get_or_create(
                brokerage_name=item.get("office", {}).get("brokerageName", "")
            )

            # OpenHouse - Fixed to handle the actual JSON structure
            oh = item.get("openHouse", [])
            open_house_obj = None
            if oh and len(oh) > 0:
                o = oh[0]
                # Only create if we have meaningful data
                if o.get("date") or o.get("startTime") or o.get("endTime"):
                    open_house_obj = OpenHouse.objects.create(
                        date=safe_datetime(o.get("date")),
                        start_time=safe_datetime(o.get("startTime")),
                        end_time=safe_datetime(o.get("endTime")),
                        type=o.get("type"),
                        status=o.get("status"),
                        timezone=o.get("TZ")
                    )

            # Rooms
            rooms_obj = Rooms.objects.create(rooms=item.get("rooms", []))

            # Taxes - Fixed field mappings
            taxes_data = item.get("taxes", {})
            taxes_obj = Taxes.objects.create(
                annual_amount=safe_decimal(taxes_data.get("annualAmount")),
                assessment_year=safe_int(taxes_data.get("assessmentYear"))
            )

            # Timestamps - Fixed field mappings to match JSON structure
            t = item.get("timestamps", {})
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
            
            # Agents - Fixed to handle the actual JSON structure and field mappings
            agents_data = item.get("agents", [])
            agents_list = []
            for agent in agents_data:
                agent_obj, _ = Agents.objects.get_or_create(
                    agent_number=agent.get("agentNumber", ""),
                    defaults={
                        'first_name': agent.get("firstName", ""),
                        'last_name': agent.get("lastName", ""),
                        'middle_name': agent.get("middleName", ""),
                        'office': office_obj,
                        'phone': agent.get("phone", ""),
                        'email': agent.get("email", ""),
                        'photo_url': agent.get("photoUrl", ""),
                        'social_media': agent.get("socialMedia", {}),
                        'display_on_internet': safe_bool(agent.get("displayOnInternet")),
                    }
                )
                agents_list.append(agent_obj)

            # Listing - Fixed field mappings and added missing fields
            listing_obj = Listing.objects.create(
                mls_number=item["mlsNumber"],
                resource=item.get("resource", ""),
                status=item.get("status", ""),
                property_class=item.get("class", ""),
                type=item.get("type", ""),
                list_price=safe_decimal(item.get("listPrice")),
                list_date=safe_datetime(item.get("listDate")),
                last_status=item.get("lastStatus", ""),
                sold_price=safe_decimal(item.get("soldPrice")),
                sold_date=safe_datetime(item.get("soldDate")),
                original_price=safe_decimal(item.get("originalPrice")),
                assignment=item.get("assignment", ""),
                address=address_obj,
                map_data=map_data_obj,
                office=office_obj,
                taxes=taxes_obj,
                timestamps=timestamps_obj,
                commercial=commercial_obj,
                photo_count=len(item.get("images", [])),
                occupancy=item.get("occupancy", ""),
                updated_on=safe_datetime(item.get("updatedOn") or t.get("listingUpdated")),
                coop_compensation=item.get("coopCompensation", ""),
                board_id=safe_int(item.get("boardId")),
                simple_days_on_market=safe_int(item.get("simpleDaysOnMarket") or item.get("daysOnMarket", 0)),
                standard_status=item.get("standardStatus", ""),
                permissions=permissions_obj,
                details=details_obj,
                lot=lot_obj,
                nearby_amenities=", ".join(item.get("nearby", {}).get("amenities", [])),
                open_house=open_house_obj,
                rooms=rooms_obj,
            )

            # Link agents to listing (many-to-many relationship)
            if agents_list:
                listing_obj.agents.set(agents_list)

            # Images
            for image in item.get("images", []):
                Images.objects.create(
                    image_url=image,
                    listing=listing_obj
                )
                
        except Exception as e:
            print(f"Error processing listing {i+1}: {e}")
            import traceback
            traceback.print_exc()
            continue
            
    print("Data imported successfully")

class Command(BaseCommand):
    help = 'Import listings from JSON file into the database'

    def handle(self, *args, **kwargs):
        print("🚀 Starting import...")
        import_data("data/synthetic_1000_listings_unique.json")
        print("✅ Done")