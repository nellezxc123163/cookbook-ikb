import { BrowserRouter, Link, Route, Routes } from 'react-router-dom';
import RecipePage from './pages/RecipePage';
import RecipesPage from './pages/RecipesPage';
import './App.css';

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="app-header">
          <Link to="/" className="brand">
            🍳 Кулинарная ИБЗ
          </Link>
          <span className="brand-subtitle">
            React + FastAPI · Граф знаний & RAG
          </span>
        </header>

        <main className="app-main">
          <Routes>
            <Route path="/" element={<RecipesPage />} />
            <Route path="/recipes/:id" element={<RecipePage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
