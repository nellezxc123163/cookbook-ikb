"""Эндпоинты /api/* для работы с рецептами, графом знаний и RAG."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from ..schemas import AskRequest, AskResponse, MetaResponse, Recipe, RelatedRecipe
from ..services.graph import filter_recipe_ids, get_meta, related_recipes
from ..services.parser import get_recipes_cached
from ..services.rag import answer_question

router = APIRouter(prefix="/api")


def _to_recipe_schema(r: dict) -> Recipe:
    return Recipe(
        id=r["id"],
        name=r["name"],
        cuisine=r["cuisine"],
        time_minutes=r["time_minutes"],
        difficulty=r["difficulty"],
        ingredients=r["ingredients"],
        diet=r["diet"],
        steps=r["steps"],
    )


@router.get("/recipes", response_model=List[Recipe])
def list_recipes(
    cuisine: Optional[str] = Query(default=None),
    diet: Optional[str] = Query(default=None),
    max_time: Optional[int] = Query(default=None, ge=1),
    ingredient: Optional[str] = Query(default=None),
):
    """Возвращает список рецептов с опциональной фильтрацией по графу знаний."""
    recipes = get_recipes_cached()
    if any(param is not None and param != "" for param in (cuisine, diet, max_time, ingredient)):
        allowed_ids = filter_recipe_ids(
            cuisine=cuisine or None,
            diet=diet or None,
            max_time=max_time,
            ingredient=ingredient or None,
        )
        recipes = [r for r in recipes if r["id"] in allowed_ids]
    return [_to_recipe_schema(r) for r in recipes]


@router.get("/recipes/{recipe_id}", response_model=Recipe)
def get_recipe(recipe_id: str):
    """Возвращает полную информацию о рецепте по его ID."""
    for r in get_recipes_cached():
        if r["id"] == recipe_id:
            return _to_recipe_schema(r)
    raise HTTPException(status_code=404, detail="Recipe not found")


@router.get("/recipes/{recipe_id}/related", response_model=List[RelatedRecipe])
def get_related_recipes(recipe_id: str, top_k: int = Query(default=4, ge=1, le=10)):
    """Возвращает похожие блюда из графа знаний для заданного рецепта."""
    recipes = get_recipes_cached()
    if not any(r["id"] == recipe_id for r in recipes):
        raise HTTPException(status_code=404, detail="Recipe not found")
    return [RelatedRecipe(**item) for item in related_recipes(recipe_id, top_k=top_k)]


@router.get("/meta", response_model=MetaResponse)
def get_metadata():
    """Возвращает справочники кухонь, диет и ингредиентов из графа знаний."""
    return MetaResponse(**get_meta())


@router.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest):
    """Отвечает на вопрос пользователя с использованием семантического поиска и RAG."""
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query is empty")
    return AskResponse(**answer_question(payload.query))
