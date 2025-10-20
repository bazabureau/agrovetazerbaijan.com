"""REST API views for the AgroVet catalog."""

from rest_framework import filters, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import models, serializers
from .services import ProductRecommender


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = serializers.CategorySerializer

    def get_queryset(self):
        queryset = models.Category.objects.prefetch_related("children").order_by(
            "display_order",
            "name",
        )
        root_only = self.request.query_params.get("root_only", "true").lower()
        if root_only in {"true", "1", "yes"}:
            queryset = queryset.filter(parent__isnull=True)
        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.setdefault("include_children", True)
        return context


class AnimalViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = serializers.AnimalSerializer
    queryset = models.Animal.objects.order_by("display_order", "name")


class SymptomTagViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = serializers.SymptomTagSerializer
    queryset = models.SymptomTag.objects.order_by("name")
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "description"]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    serializer_class = serializers.ProductSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "summary", "description", "active_ingredients"]

    def get_queryset(self):
        queryset = (
            models.Product.objects.filter(is_active=True)
            .select_related()
            .prefetch_related(
                "categories",
                "animals",
                "symptom_tags",
                "documents",
            )
            .order_by("name")
            .distinct()
        )

        category_slug = self.request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(categories__slug=category_slug)

        animal_slug = self.request.query_params.get("animal")
        if animal_slug:
            queryset = queryset.filter(animals__slug=animal_slug)

        symptom_slug = self.request.query_params.get("symptom")
        if symptom_slug:
            queryset = queryset.filter(symptom_tags__slug=symptom_slug)

        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.setdefault("include_children", False)
        return context


class AssistantRecommendationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        request_serializer = serializers.RecommendationRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        payload = request_serializer.validated_data

        recommender = ProductRecommender()
        recommendations = recommender.recommend(
            symptoms=payload["symptoms"],
            animal_slug=payload.get("animal") or None,
            limit=payload["limit"],
        )

        if not recommendations:
            return Response(
                {
                    "recommendations": [],
                    "message": "Uyğun məhsul tapılmadı. Zəhmət olmasa simptomları yenidən təsvir edin.",
                }
            )

        serializer = serializers.RecommendationResultSerializer(
            recommendations,
            many=True,
            context={"request": request, "include_children": False},
        )
        data = serializer.data
        for item in data:
            item["score"] = round(float(item["score"]), 3)

        return Response({"recommendations": data})
