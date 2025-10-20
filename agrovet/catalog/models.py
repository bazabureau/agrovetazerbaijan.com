"""Catalog domain models for the AgroVet backend."""

from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    """Abstract base model that tracks creation and update timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Category(TimeStampedModel):
    """Hierarchical category for grouping products."""

    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="children",
        null=True,
        blank=True,
    )
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Animal(TimeStampedModel):
    """Represents animal types the products target."""

    name = models.CharField(max_length=128, unique=True)
    slug = models.SlugField(max_length=128, unique=True, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class SymptomTag(TimeStampedModel):
    """Tags that capture symptoms an AI assistant can map to products."""

    name = models.CharField(max_length=128, unique=True)
    slug = models.SlugField(max_length=128, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(TimeStampedModel):
    """Core catalog record describing a veterinary medicine product."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    summary = models.CharField(max_length=512, blank=True)
    description = models.TextField(blank=True)
    usage_instructions = models.TextField(blank=True)
    active_ingredients = models.TextField(blank=True)
    packaging = models.CharField(max_length=255, blank=True)
    precautions = models.TextField(blank=True)
    contraindications = models.TextField(blank=True)
    categories = models.ManyToManyField(Category, related_name="products", blank=True)
    animals = models.ManyToManyField(Animal, related_name="products", blank=True)
    symptom_tags = models.ManyToManyField(
        SymptomTag, related_name="products", blank=True
    )
    metadata = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ["name", "packaging"]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ProductDocument(TimeStampedModel):
    """Reference materials such as brochures or safety sheets."""

    PRODUCT_DOCUMENT_TYPES = [
        ("brochure", "Brochure"),
        ("datasheet", "Data sheet"),
        ("guideline", "Guideline"),
        ("other", "Other"),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    name = models.CharField(max_length=255)
    document_type = models.CharField(
        max_length=32, choices=PRODUCT_DOCUMENT_TYPES, default="other"
    )
    file_url = models.URLField()
    language = models.CharField(max_length=32, default="az")

    class Meta:
        ordering = ["product", "name"]

    def __str__(self) -> str:
        return f"{self.product.name} - {self.name}"
