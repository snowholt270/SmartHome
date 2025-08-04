from core.models import Listing

# See how many listings were created
Listing.objects.count()

# Get the first listing
listing = Listing.objects.first()
print(listing)

# Access related fields
print(listing.office.brokerage_name)
print(listing.taxes.annual_amount)
print(listing.commercial.area_influences)