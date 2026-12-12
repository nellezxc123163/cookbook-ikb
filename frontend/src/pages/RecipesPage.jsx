import { useEffect, useState } from 'react';
import { fetchMeta, fetchRecipes } from '../api/api';
import ChatInterface from '../components/ChatInterface';
import Loader from '../components/Loader';
import RecipeCard from '../components/RecipeCard';
import './RecipesPage.css';

export default function RecipesPage() {
  const [recipes, setRecipes] = useState([]);
  const [meta, setMeta] = useState({ cuisines: [], diets: [], ingredients: [] });
  const [filters, setFilters] = useState({
    cuisine: '',
    diet: '',
    ingredient: '',
    maxTime: 120,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMeta()
      .then(setMeta)
      .catch(() => {
        // Справочники опциональны — список рецептов загружается независимо
      });
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);

    fetchRecipes(filters)
      .then((data) => {
        if (active) setRecipes(data);
      })
      .catch((e) => {
        if (active) setError(e.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [filters]);

  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const resetFilters = () => {
    setFilters({ cuisine: '', diet: '', ingredient: '', maxTime: 120 });
  };

  return (
    <div className="recipes-page">
      <ChatInterface />

      <section className="filters-bar">
        <div className="filter-group">
          <label htmlFor="cuisine-select">Кухня</label>
          <select
            id="cuisine-select"
            value={filters.cuisine}
            onChange={(e) => handleFilterChange('cuisine', e.target.value)}
          >
            <option value="">Любая</option>
            {meta.cuisines.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="diet-select">Диета</label>
          <select
            id="diet-select"
            value={filters.diet}
            onChange={(e) => handleFilterChange('diet', e.target.value)}
          >
            <option value="">Любая</option>
            {meta.diets.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="ingredient-select">Ингредиент</label>
          <select
            id="ingredient-select"
            value={filters.ingredient}
            onChange={(e) => handleFilterChange('ingredient', e.target.value)}
          >
            <option value="">Любой</option>
            {meta.ingredients.map((ing) => (
              <option key={ing} value={ing}>
                {ing}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="time-range">Время до: {filters.maxTime} мин</label>
          <input
            id="time-range"
            type="range"
            min="10"
            max="120"
            step="5"
            value={filters.maxTime}
            onChange={(e) => handleFilterChange('maxTime', Number(e.target.value))}
          />
        </div>

        <button type="button" className="reset-btn" onClick={resetFilters}>
          Сбросить
        </button>
      </section>

      {loading && <Loader text="Загрузка рецептов с FastAPI-сервера..." />}
      {error && <p className="error">Ошибка загрузки: {error}</p>}

      {!loading && !error && (
        <>
          <div className="results-summary">
            Найдено рецептов: <strong>{recipes.length}</strong>
          </div>
          {recipes.length === 0 ? (
            <p className="empty-state">
              По выбранным фильтрам рецепты не найдены. Попробуйте смягчить ограничения.
            </p>
          ) : (
            <div className="recipes-grid">
              {recipes.map((recipe) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
