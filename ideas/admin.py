from django.contrib import admin
from .models import Idea, Vote, Comment, Category
from unfold.admin import ModelAdmin


@admin.register(Idea)
class CustomAdminClass(ModelAdmin):
    pass

@admin.register(Vote)
class CustomAdminClass(ModelAdmin):
    pass

@admin.register(Comment)
class CustomAdminClass(ModelAdmin):
    pass

@admin.register(Category)
class CustomAdminClass(ModelAdmin):
    pass