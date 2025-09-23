from django.contrib import admin

# Register your models here.
from core.models import Listing, Address, MapData, Office, Taxes, Timestamps, Commercial, Permissions, Images, Details, Lot, OpenHouse, Rooms, Agents
admin.site.register(Listing)
