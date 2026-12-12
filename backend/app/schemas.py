"""Pydantic-схемы контракта API."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class Recipe(BaseModel):
    """Модель рецепта для сериализации в camelCase на фронтенд."""

    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    cuisine: str
    timeMinutes: int = Field(validation_alias="time_minutes")
    difficulty: str
    ingredients: List[str]
    diet: List[str]
    steps: List[str]


class RelatedRecipe(BaseModel):
    """Связанный рецепт из графа знаний."""

    id: str
    name: str
    cuisine: str
    timeMinutes: int = Field(validation_alias="time_minutes")
    score: float
    sharedIngredients: List[str] = Field(
        default_factory=list, validation_alias="shared_ingredients"
    )

    model_config = ConfigDict(populate_by_name=True)


class MetaResponse(BaseModel):
    """Справочники фильтров из графа знаний."""

    cuisines: List[str]
    diets: List[str]
    ingredients: List[str]


class AskRequest(BaseModel):
    """Запрос пользователя к RAG-ассистенту."""

    query: str


class AskResponse(BaseModel):
    """Ответ RAG-ассистента со списком использованных рецептов."""

    answer: str
    sources: List[str] = []
