# Кулинарная ИБЗ (`cookbook-ikb`)

Полноценное клиент-серверное веб-приложение интеллектуальной базы знаний «Кулинарная книга» на базе **FastAPI** (бэкенд: граф знаний `NetworkX`, векторный поиск `ChromaDB` + `SentenceTransformers`, RAG с graceful fallback) и **React + Vite** (фронтенд).

## Автор

**Лесков Никита**, группа **ИЦСУ-25о1**

## Структура проекта

```text
cookbook-ikb/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI + CORS + /health
│   │   ├── schemas.py           # Pydantic-схемы (alias time_minutes -> timeMinutes)
│   │   ├── api/routes.py        # Эндпоинты /api/recipes, /api/meta, /api/ask
│   │   └── services/
│   │       ├── parser.py        # Чтение Markdown-рецептов + @lru_cache
│   │       ├── graph.py         # Граф знаний NetworkX (фильтрация и похожие блюда)
│   │       ├── search.py        # Векторный поиск на ChromaDB
│   │       └── rag.py           # RAG с OpenAI API и fallback без ключа
│   ├── recipes/                 # Markdown-рецепты с YAML front matter
│   ├── tests/test_api.py        # Автотесты FastAPI и сервисов
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── api/api.js           # Реальный HTTP-клиент к FastAPI
    │   ├── components/          # ChatInterface, RecipeCard, Loader
    │   └── pages/               # RecipesPage, RecipePage
    ├── .env.local
    ├── package.json
    └── vite.config.js
```

## Запуск проекта

### 1. Бэкенд (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Проверка:
- `http://localhost:8000/health` → `{"status": "ok"}`
- `http://localhost:8000/docs` → Swagger UI
- `http://localhost:8000/api/recipes` → JSON-список рецептов

Опционально для LLM-генерации создайте `backend/.env` на основе `backend/.env.example` и укажите `OPENAI_API_KEY`. Без ключа система автоматически работает в режиме fallback на основе семантического поиска.

### 2. Фронтенд (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Приложение откроется на `http://localhost:5173`.

### 3. Тестирование

```bash
cd backend
pytest -v
```
