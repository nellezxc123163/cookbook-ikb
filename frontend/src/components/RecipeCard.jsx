import { Link } from 'react-router-dom';
import './RecipeCard.css';

export default function RecipeCard({ recipe }) {
  return (
    <Link to={`/recipes/${recipe.id}`} className="recipe-card">
      <div className="recipe-card-header">
        <span className="recipe-cuisine">{recipe.cuisine}</span>
        <span className="recipe-time">⏱ {recipe.timeMinutes} мин</span>
      </div>
      <h3 className="recipe-title">{recipe.name}</h3>
      <p className="recipe-difficulty">Сложность: {recipe.difficulty}</p>
      <div className="recipe-ingredients-preview">
        {recipe.ingredients.slice(0, 5).map((ing) => (
          <span key={ing} className="tag">
            {ing}
          </span>
        ))}
        {recipe.ingredients.length > 5 && (
          <span className="tag tag-muted">+{recipe.ingredients.length - 5}</span>
        )}
      </div>
      {recipe.diet?.length > 0 && (
        <div className="recipe-diets">
          {recipe.diet.map((d) => (
            <span key={d} className="diet-badge">
              {d}
            </span>
          ))}
        </div>
      )}
    </Link>
  );
}
