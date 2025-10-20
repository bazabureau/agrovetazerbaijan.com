"""Serializers for catalog API endpoints."""

from rest_framework import serializers

from . import models


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = models.Category
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "display_order",
            "children",
        )

    def get_children(self, obj):
        if not self.context.get("include_children", True):
            return []
        queryset = obj.children.all().order_by("display_order", "name")
        serializer_context = dict(self.context)
        serializer_context.setdefault("include_children", True)
        return CategorySerializer(queryset, many=True, context=serializer_context).data


class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Animal
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "display_order",
        )


class SymptomTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.SymptomTag
        fields = (
            "id",
            "name",
            "slug",
            "description",
        )


class ProductDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.ProductDocument
        fields = (
            "id",
            "name",
            "document_type",
            "file_url",
            "language",
        )


class ProductSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    animals = AnimalSerializer(many=True, read_only=True)
    symptom_tags = SymptomTagSerializer(many=True, read_only=True)
    documents = ProductDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = models.Product
        fields = (
            "id",
            "name",
            "slug",
            "summary",
            "description",
            "usage_instructions",
            "active_ingredients",
            "packaging",
            "precautions",
            "contraindications",
            "categories",
            "animals",
            "symptom_tags",
            "metadata",
            "is_active",
            "created_at",
            "updated_at",
            "documents",
        )


class RecommendationRequestSerializer(serializers.Serializer):
    symptoms = serializers.ListField(
        child=serializers.CharField(trim_whitespace=True),
        allow_empty=False,
    )
    animal = serializers.SlugField(required=False, allow_blank=True)
    limit = serializers.IntegerField(default=5, min_value=1, max_value=20)


class RecommendationResultSerializer(serializers.Serializer):
    score = serializers.FloatField()
    rationale = serializers.CharField()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        product_serializer = ProductSerializer(
            instance.product,
            context={**self.context, "include_children": False},
        )
        data["product"] = product_serializer.data
        return data
