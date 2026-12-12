"""Граф знаний рецептов на базе NetworkX."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import networkx as nx

from .parser import get_recipes_cached


def build_graph(recipes: list[dict[str, Any]]) -> nx.DiGraph:
    """Строит граф знаний с узлами dish, ingredient, cuisine, diet."""
    G = nx.DiGraph()
    for r in recipes:
        dish_node = f"dish:{r['id']}"
        G.add_node(
            dish_node,
            node_type="dish",
            recipe_id=r["id"],
            name=r["name"],
            cuisine=r["cuisine"],
            time_minutes=r["time_minutes"],
            difficulty=r["difficulty"],
        )

        cuisine_node = f"cuisine:{r['cuisine'].lower()}"
        G.add_node(cuisine_node, node_type="cuisine", label=r["cuisine"].lower())
        G.add_edge(dish_node, cuisine_node, relation="belongs_to")

        for d in r.get("diet", []):
            d_norm = d.strip().lower()
            diet_node = f"diet:{d_norm}"
            G.add_node(diet_node, node_type="diet", label=d_norm)
            G.add_edge(dish_node, diet_node, relation="suitable_for")

        for ing in r.get("ingredients", []):
            ing_norm = ing.strip().lower()
            ing_node = f"ingredient:{ing_norm}"
            G.add_node(ing_node, node_type="ingredient", label=ing_norm)
            G.add_edge(dish_node, ing_node, relation="contains")

    return G


@lru_cache(maxsize=1)
def get_graph_cached() -> nx.DiGraph:
    """Возвращает кешированный граф знаний."""
    return build_graph(get_recipes_cached())


def get_meta() -> dict[str, list[str]]:
    """Возвращает списки доступных кухонь, диет и ингредиентов."""
    G = get_graph_cached()
    cuisines = sorted(
        data["label"] for _, data in G.nodes(data=True) if data.get("node_type") == "cuisine"
    )
    diets = sorted(
        data["label"] for _, data in G.nodes(data=True) if data.get("node_type") == "diet"
    )
    ingredients = sorted(
        data["label"]
        for _, data in G.nodes(data=True)
        if data.get("node_type") == "ingredient"
    )
    return {"cuisines": cuisines, "diets": diets, "ingredients": ingredients}


def filter_recipe_ids(
    cuisine: str | None = None,
    diet: str | None = None,
    max_time: int | None = None,
    ingredient: str | None = None,
) -> set[str]:
    """Фильтрует идентификаторы рецептов по графу знаний."""
    G = get_graph_cached()
    matched: set[str] = set()

    for node, data in G.nodes(data=True):
        if data.get("node_type") != "dish":
            continue
        if cuisine and data.get("cuisine", "").lower() != cuisine.strip().lower():
            continue
        if max_time is not None and data.get("time_minutes", 0) > max_time:
            continue

        neighbors = set(G.successors(node))
        if diet and f"diet:{diet.strip().lower()}" not in neighbors:
            continue
        if ingredient and f"ingredient:{ingredient.strip().lower()}" not in neighbors:
            continue

        matched.add(data["recipe_id"])

    return matched


def related_recipes(recipe_id: str, top_k: int = 4) -> list[dict[str, Any]]:
    """Возвращает похожие блюда по пересечению соседей в графе (коэффициент Жаккара)."""
    G = get_graph_cached()
    source_node = f"dish:{recipe_id}"
    if source_node not in G:
        return []

    source_neighbors = set(G.successors(source_node))
    if not source_neighbors:
        return []

    candidates: list[dict[str, Any]] = []
    for node, data in G.nodes(data=True):
        if data.get("node_type") != "dish" or node == source_node:
            continue
        target_neighbors = set(G.successors(node))
        union = source_neighbors | target_neighbors
        intersection = source_neighbors & target_neighbors
        if not union or not intersection:
            continue

        score = round(len(intersection) / len(union), 4)
        shared_ingredients = sorted(
            G.nodes[n]["label"]
            for n in intersection
            if G.nodes[n].get("node_type") == "ingredient"
        )
        candidates.append(
            {
                "id": data["recipe_id"],
                "name": data["name"],
                "cuisine": data["cuisine"],
                "time_minutes": data["time_minutes"],
                "score": score,
                "shared_ingredients": shared_ingredients,
            }
        )

    candidates.sort(key=lambda item: (-item["score"], -len(item["shared_ingredients"]), item["name"]))
    return candidates[:top_k]
