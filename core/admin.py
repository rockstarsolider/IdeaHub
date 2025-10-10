from django.contrib import admin
from .models import User, OTP, UserProfile
from unfold.admin import ModelAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

@admin.register(OTP)
class CustomAdminClass(ModelAdmin):
    pass

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("phone_number", "email", "is_active", "is_staff")
    search_fields = ("phone_number", "email")
    ordering = ("phone_number",)
    fieldsets = (
        (None, {"fields": ("phone_number", "email", "name", "password")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "city", "is_founder", "is_investor")
    search_fields = ("user__phone_number", "city")
    list_filter = ("is_founder", "is_investor")