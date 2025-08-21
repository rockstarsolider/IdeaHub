from django.contrib import admin
from .models import User, OTP
from unfold.admin import ModelAdmin


@admin.register(User)
class CustomAdminClass(ModelAdmin):
    pass

@admin.register(OTP)
class CustomAdminClass(ModelAdmin):
    pass