/** Reusable statistic card */
export default function StatCard({ value, label, color = 'blue' }) {
  return (
    <div className={`stat-card ${color}`}>
      <div className="stat-val">{value}</div>
      <div className="stat-lbl">{label}</div>
    </div>
  );
}
