"""AI-assisted recommendation service for veterinary products."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable, List, Optional

from django.conf import settings
from django.db.models import Prefetch
from django.utils.text import slugify

from .. import models

try:  # The OpenAI client is optional at runtime.
    from openai import OpenAI
except ImportError:  # pragma: no cover - handled gracefully when dependency missing.
    OpenAI = None  # type: ignore


logger = logging.getLogger(__name__)


@dataclass
class ProductRecommendation:
    product: models.Product
    score: float
    rationale: str


class ProductRecommender:
    """Ranks products based on symptom inputs with optional OpenAI refinement."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "OPENAI_API_KEY", None)
        self._client = None
        if self.api_key and OpenAI is not None:
            try:
                self._client = OpenAI(api_key=self.api_key)
            except Exception:  # pragma: no cover - network or auth failure.
                logger.exception("Unable to initialize OpenAI client")
                self._client = None

    def recommend(
        self,
        *,
        symptoms: Iterable[str],
        animal_slug: Optional[str] = None,
        limit: int = 5,
    ) -> List[ProductRecommendation]:
        normalized_slugs = [slugify(symptom) for symptom in symptoms if symptom]
        normalized_text = [symptom.lower().strip() for symptom in symptoms if symptom]

        queryset = models.Product.objects.filter(is_active=True)
        if animal_slug:
            queryset = queryset.filter(animals__slug=animal_slug)

        queryset = queryset.prefetch_related(
            "categories",
            "animals",
            "symptom_tags",
            Prefetch("documents", queryset=models.ProductDocument.objects.order_by("name")),
        ).distinct()

        recommendations: List[ProductRecommendation] = []
        for product in queryset:
            tag_slugs = {tag.slug for tag in product.symptom_tags.all()}
            tag_matches = sum(1 for slug in normalized_slugs if slug in tag_slugs)
            text_blob = " ".join(
                filter(
                    None,
                    [
                        product.summary or "",
                        product.description or "",
                        product.usage_instructions or "",
                    ],
                )
            ).lower()
            text_matches = sum(1 for phrase in normalized_text if phrase and phrase in text_blob)

            if not (tag_matches or text_matches):
                # Down-rank items without any match but keep them for a fallback response.
                score = 0.1
            else:
                score = tag_matches * 2 + text_matches

            recommendations.append(
                ProductRecommendation(
                    product=product,
                    score=score,
                    rationale=self._build_local_rationale(tag_matches, text_matches),
                )
            )

        if not recommendations:
            return []

        recommendations.sort(key=lambda item: item.score, reverse=True)

        if self._client and normalized_text:
            self._apply_ai_ranking(recommendations, normalized_text)

        trimmed = [rec for rec in recommendations if rec.score > 0][:limit]
        if trimmed:
            return trimmed
        # If everything scored 0 (no matches) fall back to top-N original ordering.
        return recommendations[:limit]

    @staticmethod
    def _build_local_rationale(tag_matches: int, text_matches: int) -> str:
        fragments = []
        if tag_matches:
            fragments.append(f"{tag_matches} simptom etiketi uyğun gəldi")
        if text_matches:
            fragments.append(f"mətn təsviri ilə {text_matches} uyğunluq tapıldı")
        return ", ".join(fragments) if fragments else "Uyğunluq tapılmadı, ümumi təklif."

    def _apply_ai_ranking(
        self,
        recommendations: List[ProductRecommendation],
        normalized_text: List[str],
    ) -> None:
        if not self._client:
            return

        # Prepare a compact context for the model to avoid large payloads.
        context = [
            {
                "slug": rec.product.slug,
                "name": rec.product.name,
                "summary": rec.product.summary,
                "symptom_tags": [tag.name for tag in rec.product.symptom_tags.all()],
            }
            for rec in recommendations[:10]
        ]

        prompt = (
            "Sən baytarlıq məhsulları üzrə mütəxəssis asistentsən. "
            "Verilən simptomlara əsaslanaraq məhsulları uyğunluğa görə sıralamalısan. "
            "Yalnız verilmiş məhsul siyahısından istifadə et. "
            "Nəticəni JSON formatında qaytar: {\"ranked\": [{\"slug\": ..., \"score\": ..., \"reason\": ...}]}"
        )

        try:  # pragma: no cover - external call
            response = self._client.responses.create(
                model=getattr(settings, "OPENAI_RECOMMENDER_MODEL", "gpt-4.1-mini"),
                input=[
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Simptomlar: {', '.join(normalized_text)}",
                            },
                            {
                                "type": "text",
                                "text": f"Məhsullar: {context}",
                            },
                        ],
                    },
                ],
                response_format={"type": "json_object"},
                max_output_tokens=400,
            )
        except Exception:
            logger.exception("OpenAI recommendation call failed")
            return

        try:
            content = response.output[0].content[0].text  # type: ignore[attr-defined]
        except Exception:  # pragma: no cover - response schema variations
            logger.warning("Unexpected OpenAI response format: %s", response)
            return

        try:
            import json

            payload = json.loads(content)
        except Exception:  # pragma: no cover - invalid JSON
            logger.warning("OpenAI response is not valid JSON: %s", content)
            return

        ranked = payload.get("ranked") if isinstance(payload, dict) else None
        if not isinstance(ranked, list):
            return

        score_map = {}
        for item in ranked:
            slug = item.get("slug")
            score = item.get("score")
            reason = item.get("reason")
            if isinstance(slug, str):
                score_map[slug] = {
                    "score": float(score) if isinstance(score, (int, float)) else 1.0,
                    "reason": reason if isinstance(reason, str) else "",
                }

        if not score_map:
            return

        for rec in recommendations:
            data = score_map.get(rec.product.slug)
            if not data:
                continue
            rec.score = data["score"]
            if data["reason"]:
                rec.rationale = data["reason"]

        recommendations.sort(key=lambda item: item.score, reverse=True)
