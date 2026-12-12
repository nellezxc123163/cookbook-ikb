"""Векторный семантический поиск рецептов на базе ChromaDB и SentenceTransformers."""

from __future__ import annotations

import os
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from .parser import get_recipes_cached

CHROMA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "chromadb")
)
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

_model: SentenceTransformer | None = None
_collection: Any = None


def _init() -> None:
    """Лениво инициализирует модель эмбеддингов и персистентную коллекцию ChromaDB."""
    global _model, _collection
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    if _collection is None:
        os.makedirs(CHROMA_DIR, exist_ok=True)
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_or_create_collection(
            name="recipes",
            metadata={"hnsw:space": "cosine"},
            embedding_function=None,
        )
        recipes = get_recipes_cached()
        existing_ids = set(_collection.get(include=[]).get("ids", []))
        missing = [r for r in recipes if r["id"] not in existing_ids]
        if missing:
            ids: list[str] = []
            docs: list[str] = []
            metas: list[dict[str, str]] = []
            for r in missing:
                ingredients = ", ".join(r.get("ingredients", []))
                diet = ", ".join(r.get("diet", []))
                text = (
                    f"{r['name']}. Кухня: {r['cuisine']}. "
                    f"Диета: {diet or 'обычная'}. Ингредиенты: {ingredients}. "
                    f"{r['body']}"
                )
                ids.append(r["id"])
                docs.append(text)
                metas.append({"name": r["name"]})

            embeddings = _model.encode(docs, normalize_embeddings=True).tolist()
            _collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=docs,
                metadatas=metas,
            )


def semantic_search(query: str, top_k: int = 3) -> list[dict[str, str]]:
    """Выполняет семантический поиск рецептов по текстовому запросу."""
    _init()
    count = _collection.count()
    if count == 0:
        return []

    emb = _model.encode(query, normalize_embeddings=True).tolist()
    res = _collection.query(query_embeddings=[emb], n_results=min(top_k, count))
    ids = res.get("ids", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    return [
        {"id": ids[i], "name": metas[i]["name"]}
        for i in range(len(ids))
    ]
