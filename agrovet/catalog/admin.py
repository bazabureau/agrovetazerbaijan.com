"""Admin configuration for catalog models."""

from django.contrib import admin

from . import models


@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "display_order", "updated_at")
    list_filter = ("parent",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(models.Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ("name", "display_order", "updated_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(models.SymptomTag)
class SymptomTagAdmin(admin.ModelAdmin):
    list_display = ("name", "updated_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


class ProductDocumentInline(admin.TabularInline):
    model = models.ProductDocument
    extra = 0


@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "is_active",
        "updated_at",
    )
    list_filter = ("is_active", "categories", "animals", "symptom_tags")
    search_fields = (
        "name",
        "summary",
        "description",
        "active_ingredients",
    )
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("categories", "animals", "symptom_tags")
    inlines = [ProductDocumentInline]


@admin.register(models.ProductDocument)
class ProductDocumentAdmin(admin.ModelAdmin):
    list_display = ("product", "name", "document_type", "language")
    list_filter = ("document_type", "language")
    search_fields = ("product__name", "name")
