"""Import products from a WooCommerce CSV export into the catalog."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.html import strip_tags
from django.utils.text import slugify

from catalog import models


class Command(BaseCommand):
    help = "Import products from a WooCommerce CSV export file."

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str, help="Path to the WooCommerce CSV export")
        parser.add_argument(
            "--limit",
            type=int,
            default=None,
            help="Limit the number of rows processed (useful for testing)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Parse and validate without writing changes to the database",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["csv_path"])
        if not csv_path.exists():
            raise CommandError(f"CSV file not found: {csv_path}")

        limit = options.get("limit")
        dry_run = bool(options.get("dry_run"))

        category_manager = CategoryManager()
        animal_lookup = {animal.slug: animal for animal in models.Animal.objects.all()}

        created, updated, skipped = 0, 0, 0

        if dry_run:
            self.stdout.write(self.style.WARNING("Running in dry-run mode; no data will be saved."))

        with csv_path.open("r", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            with transaction.atomic():
                for index, row in enumerate(reader):
                    if limit is not None and index >= limit:
                        break

                    name = (row.get("Name") or "").strip()
                    if not name:
                        skipped += 1
                        continue

                    product, was_created = self._create_or_update_product(
                        row=row,
                        category_manager=category_manager,
                        animal_lookup=animal_lookup,
                        dry_run=dry_run,
                    )

                    if was_created:
                        created += 1
                    else:
                        updated += 1

                if dry_run:
                    transaction.set_rollback(True)

        message = (
            f"Processed {created + updated} products. Created: {created}, Updated: {updated}, "
            f"Skipped (missing name): {skipped}."
        )

        if dry_run:
            self.stdout.write(self.style.WARNING(f"Dry-run complete. {message}"))
        else:
            self.stdout.write(self.style.SUCCESS(f"Import finished. {message}"))

    def _create_or_update_product(
        self,
        *,
        row: Dict[str, str],
        category_manager: "CategoryManager",
        animal_lookup: Dict[str, models.Animal],
        dry_run: bool,
    ) -> Tuple[Optional[models.Product], bool]:
        """Create or update a product record based on a CSV row."""

        name = (row.get("Name") or "").strip()
        slug = slugify(name)
        summary = self._prepare_summary(row)
        description = (row.get("Description") or row.get("Short description") or "").strip()
        is_active = (row.get("Published") == "1") and (
            (row.get("Visibility in catalog") or "").lower() == "visible"
        )

        product, created = models.Product.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "summary": summary,
                "description": description,
                "is_active": is_active,
            },
        )

        product.name = name
        product.summary = summary
        product.description = description
        product.is_active = is_active

        metadata = dict(product.metadata or {})
        metadata.update(
            {
                "source": {
                    "platform": "woocommerce",
                    "row_id": row.get("ID"),
                    "sku": row.get("SKU"),
                },
                "images": self._parse_images(row),
                "raw_categories": row.get("Categories"),
                "regular_price": row.get("Regular price"),
                "sale_price": row.get("Sale price"),
            }
        )
        product.metadata = metadata

        if not dry_run:
            product.save()

        categories = category_manager.resolve_categories(row.get("Categories"))
        animals = category_manager.resolve_animals(row.get("Categories"), animal_lookup)

        if not dry_run:
            if categories:
                product.categories.set(categories)
            else:
                product.categories.clear()

            if animals:
                product.animals.set(animals)
            else:
                product.animals.clear()

        return product, created

    @staticmethod
    def _prepare_summary(row: Dict[str, str]) -> str:
        raw = row.get("Short description") or row.get("Description") or ""
        summary = " ".join(strip_tags(raw).split())
        return summary[:500]

    @staticmethod
    def _parse_images(row: Dict[str, str]) -> List[str]:
        value = row.get("Images") or ""
        if not value:
            return []
        return [segment.strip() for segment in value.split(",") if segment.strip()]


class CategoryManager:
    """Helper that memoizes category lookups and creation."""

    def __init__(self):
        self._cache: Dict[str, models.Category] = {}
        self._root = self._get_root_category()

    def resolve_categories(self, raw_value: Optional[str]) -> List[models.Category]:
        if not raw_value:
            return []

        results: Dict[int, models.Category] = {}
        tokens = [token.strip() for token in raw_value.split(",") if token.strip()]

        for token in tokens:
            if token.lower() == "uncategorized":
                continue
            path = [part.strip() for part in token.split(">") if part.strip()]
            category = self._get_or_create_path(path)
            if category:
                results[category.id] = category
        return list(results.values())

    def resolve_animals(
        self,
        raw_value: Optional[str],
        lookup: Dict[str, models.Animal],
    ) -> List[models.Animal]:
        if not raw_value:
            return []

        animals: Dict[int, models.Animal] = {}
        tokens = [token.strip() for token in raw_value.split(",") if token.strip()]
        for token in tokens:
            parts = [part.strip() for part in token.split(">") if part.strip()]
            for part in parts:
                slug = slugify(part)
                animal = lookup.get(slug)
                if animal:
                    animals[animal.id] = animal
        return list(animals.values())

    def _get_or_create_path(self, path: Iterable[str]) -> Optional[models.Category]:
        parent = self._root
        last_category: Optional[models.Category] = None
        for index, name in enumerate(path):
            slug = slugify(name)
            cached = self._cache.get(slug)
            if cached:
                last_category = cached
                parent = cached
                continue

            category = models.Category.objects.filter(slug=slug).first()
            if category is None:
                defaults = {
                    "description": "",
                    "display_order": 0,
                }
                category = models.Category(name=name, parent=parent, **defaults)
                category.save()
            elif category.parent is None and parent is not None:
                category.parent = parent
                category.save(update_fields=["parent"])

            self._cache[slug] = category
            last_category = category
            parent = category

        return last_category

    def _get_root_category(self) -> Optional[models.Category]:
        slug = slugify("Məhsullar")
        return models.Category.objects.filter(slug=slug).first()
