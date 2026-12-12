"""Чтение и кеширование Markdown-рецептов с YAML front matter."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import frontmatter

RECIPES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "recipes")
)


def load_recipes() -> list[dict[str, Any]]:
    """Загружает все рецепты из директории ``backend/recipes``."""
    recipes: list[dict[str, Any]] = []
    if not os.path.isdir(RECIPES_DIR):
        return recipes

    for filename in sorted(os.listdir(RECIPES_DIR)):
        if not filename.endswith(".md"):
            continue
        path = os.path.join(RECIPES_DIR, filename)
        with open(path, "r", encoding="utf-8") as f:
            post = frontmatter.load(f)

        meta = dict(post.metadata)
        meta.setdefault("id", filename[:-3].replace("_", "-"))
        meta.setdefault("diet", [])
        meta.setdefault("ingredients", [])
        meta.setdefault("steps", [])
        meta["body"] = post.content.strip()
        recipes.append(meta)

    return recipes


@lru_cache(maxsize=1)
def get_recipes_cached() -> list[dict[str, Any]]:
    """Возвращает кешированный в памяти список рецептов."""
    return load_recipes()
