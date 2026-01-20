from django.contrib import admin
from .models import RefugeeProfile
from .models import Shelter,ShelterRequest

@admin.register(RefugeeProfile)
class RefugeeProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'created_at')
    search_fields = ('full_name', 'phone')       
    
@admin.register(Shelter)
class ShelterAdmin(admin.ModelAdmin):
    list_display = ('city', 'address', 'owner', 'capacity', 'is_available')
    list_filter = ('city', 'is_available')
    search_fields = ('city', 'address')     

admin.site.register(ShelterRequest) 