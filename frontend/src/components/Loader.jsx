import './Loader.css';

export default function Loader({ text = 'Загрузка данных...' }) {
  return (
    <div className="loader-wrap" role="status" aria-live="polite">
      <div className="loader-spinner" />
      <span>{text}</span>
    </div>
  );
}
