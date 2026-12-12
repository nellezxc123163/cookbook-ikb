const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`HTTP ${res.status}: ${text || res.statusText}`);
  }
  return res.json();
}

export const fetchRecipes = (filters = {}) => {
  const params = new URLSearchParams();
  if (filters.cuisine) params.set('cuisine', filters.cuisine);
  if (filters.diet) params.set('diet', filters.diet);
  if (filters.ingredient) params.set('ingredient', filters.ingredient);
  if (filters.maxTime && Number(filters.maxTime) < 120) {
    params.set('max_time', String(filters.maxTime));
  }
  const qs = params.toString();
  return request(qs ? `/api/recipes?${qs}` : '/api/recipes');
};

export const fetchRecipeById = (id) => request(`/api/recipes/${id}`);

export const fetchRelatedRecipes = (id) => request(`/api/recipes/${id}/related`);

export const fetchMeta = () => request('/api/meta');

export const askQuestion = async (query) => {
  const data = await request('/api/ask', {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
  return data.answer;
};

export const askQuestionWithSources = (query) =>
  request('/api/ask', {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
