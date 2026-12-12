"""RAG-сервис с поддержкой OpenAI-совместимого API и graceful fallback."""

from __future__ import annotations

import os
from typing import Any

from .parser import get_recipes_cached
from .search import semantic_search


def answer_question(question: str) -> dict[str, Any]:
    """Подбирает релевантные рецепты и формирует ответ через LLM или fallback."""
    hits = semantic_search(question, top_k=3)
    hit_order = {h["id"]: idx for idx, h in enumerate(hits)}
    recipes = [r for r in get_recipes_cached() if r["id"] in hit_order]
    recipes.sort(key=lambda r: hit_order[r["id"]])

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key and recipes:
        try:
            from openai import OpenAI

            base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
            client = OpenAI(api_key=api_key, base_url=base_url)
            context = "\n\n".join(
                f"{r['name']} ({r['cuisine']}, {r['time_minutes']} мин):\n{r['body']}"
                for r in recipes
            )
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Ответь на русском языке, используя только рецепты ниже. "
                            "Если ответа нет — скажи об этом.\n\n"
                            f"Рецепты:\n{context}\n\nВопрос: {question}"
                        ),
                    }
                ],
            )
            content = (resp.choices[0].message.content or "").strip()
            if content:
                return {
                    "answer": content,
                    "sources": [r["name"] for r in recipes],
                }
        except Exception:
            # Не роняем запрос, если LLM недоступна или ключ невалиден
            pass

    if not recipes:
        return {"answer": "Ничего не найдено по вашему запросу.", "sources": []}

    details = "; ".join(
        f"{r['name']} ({r['cuisine']}, {r['time_minutes']} мин)" for r in recipes
    )
    return {
        "answer": (
            f"По вашему запросу подходят рецепты: {details}. "
            "Откройте карточку нужного блюда, чтобы увидеть ингредиенты и шаги приготовления."
        ),
        "sources": [r["name"] for r in recipes],
    }
