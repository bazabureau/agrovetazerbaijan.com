"""Catalog API URL configuration."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"categories", views.CategoryViewSet, basename="category")
router.register(r"animals", views.AnimalViewSet, basename="animal")
router.register(r"symptoms", views.SymptomTagViewSet, basename="symptom")
router.register(r"products", views.ProductViewSet, basename="product")

urlpatterns = [
    path("", include(router.urls)),
    path(
        "assistant/recommendations/",
        views.AssistantRecommendationView.as_view(),
        name="assistant-recommendations",
    ),
]
