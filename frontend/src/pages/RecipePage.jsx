import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { fetchRecipeById, fetchRelatedRecipes } from '../api/api';
import Loader from '../components/Loader';
import './RecipePage.css';

export default function RecipePage() {
  const { id } = useParams();
  const [recipe, setRecipe] = useState(null);
  const [related, setRelated] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);

    Promise.all([
      fetchRecipeById(id),
      fetchRelatedRecipes(id).catch(() => []),
    ])
      .then(([recipeData, relatedData]) => {
        if (!active) return;
        setRecipe(recipeData);
        setRelated(relatedData);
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
  }, [id]);

  if (loading) return <Loader text="Загрузка рецепта..." />;
  if (error) {
    return (
      <div className="recipe-detail">
        <Link to="/" className="back-link">
          ← Назад к рецептам
        </Link>
        <p className="error">Ошибка загрузки: {error}</p>
      </div>
    );
  }
  if (!recipe) return null;

  return (
    <article className="recipe-detail">
      <Link to="/" className="back-link">
        ← Назад ко всем рецептам
      </Link>

      <header className="recipe-detail-header">
        <h1>{recipe.name}</h1>
        <div className="recipe-meta-row">
          <span className="meta-pill">Кухня: {recipe.cuisine}</span>
          <span className="meta-pill">⏱ {recipe.timeMinutes} мин</span>
          <span className="meta-pill">Сложность: {recipe.difficulty}</span>
          {recipe.diet?.map((d) => (
            <span key={d} className="meta-pill meta-pill-diet">
              {d}
            </span>
          ))}
        </div>
      </header>

      <div className="recipe-detail-body">
        <section className="detail-card">
          <h2>Ингредиенты</h2>
          <ul className="ingredients-list">
            {recipe.ingredients.map((ing) => (
              <li key={ing}>{ing}</li>
            ))}
          </ul>
        </section>

        <section className="detail-card">
          <h2>Приготовление</h2>
          <ol className="steps-list">
            {recipe.steps.map((step, idx) => (
              <li key={idx}>{step}</li>
            ))}
          </ol>
        </section>
      </div>

      {related.length > 0 && (
        <section className="related-section">
          <h2>Похожие блюда из графа знаний</h2>
          <div className="related-grid">
            {related.map((item) => (
              <Link
                key={item.id}
                to={`/recipes/${item.id}`}
                className="related-card"
              >
                <div className="related-card-top">
                  <strong>{item.name}</strong>
                  <span>{Math.round(item.score * 100)}%</span>
                </div>
                <p>
                  {item.cuisine} · {item.timeMinutes} мин
                </p>
                {item.sharedIngredients?.length > 0 && (
                  <small>
                    Общие ингредиенты: {item.sharedIngredients.join(', ')}
                  </small>
                )}
              </Link>
            ))}
          </div>
        </section>
      )}
    </article>
  );
}
