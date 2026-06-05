/** Alert component — type: 'ok' | 'warn' | 'err' */
export default function Alert({ type, icon, message }) {
  if (!message) return null;
  return (
    <div className={`alert ${type} fade-up`}>
      <span className="alert-icon">{icon}</span>
      <span>{message}</span>
    </div>
  );
}
