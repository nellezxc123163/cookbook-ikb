import { useState } from 'react';
import { askQuestionWithSources } from '../api/api';
import './ChatInterface.css';

const EXAMPLES = [
  'Что приготовить быстро на завтрак за 15 минут?',
  'Посоветуй суп с говядиной и свёклой',
  'Лёгкое вегетарианское блюдо без глютена',
];

export default function ChatInterface() {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content:
        'Привет! Я кулинарный ассистент ИБЗ. Спросите меня о рецептах, ингредиентах или времени приготовления.',
      sources: [],
    },
  ]);

  const sendQuery = async (text) => {
    const query = text.trim();
    if (!query || loading) return;

    const userMsg = { id: `${Date.now()}-u`, role: 'user', content: query };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const data = await askQuestionWithSources(query);
      setMessages((prev) => [
        ...prev,
        {
          id: `${Date.now()}-a`,
          role: 'assistant',
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `${Date.now()}-err`,
          role: 'assistant',
          content: 'Не удалось получить ответ. Проверьте соединение с сервером.',
          sources: [],
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuery(input);
  };

  return (
    <section className="chat-panel">
      <div className="chat-header">
        <h2>AI-ассистент по базе рецептов (RAG)</h2>
        <div className="chat-examples">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              type="button"
              className="example-btn"
              onClick={() => sendQuery(ex)}
              disabled={loading}
            >
              {ex}
            </button>
          ))}
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-msg ${msg.role} ${msg.isError ? 'chat-msg-error' : ''}`}
          >
            <div className="chat-msg-role">
              {msg.role === 'user' ? 'Вы' : 'Ассистент'}
            </div>
            <div className="chat-msg-text">{msg.content}</div>
            {msg.sources?.length > 0 && (
              <div className="chat-sources">
                <span>Источники:</span>
                {msg.sources.map((src) => (
                  <span key={src} className="source-chip">
                    {src}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="chat-msg assistant">
            <div className="chat-msg-role">Ассистент</div>
            <div className="chat-msg-text">Ищу подходящие рецепты...</div>
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Например: что приготовить на ужин с креветками или сыром?"
          disabled={loading}
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Спросить
        </button>
      </form>
    </section>
  );
}
