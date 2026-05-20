from django.contrib import admin
from userauths.models import CustomUser, Business

# Register your models here.

class CustomUserAdmin(admin.ModelAdmin):
    search_fields = ['username', 'email']
    list_display = ['username', 'email', 'role', 'business']
    
class BusinessAdmin(admin.ModelAdmin):
    search_fields = ['name']
    list_display = ['name', 'created_at']
    
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Business, BusinessAdmin)
