interface StatsGridProps {
  storiesCount: number;
  topScore: number;
  sportsCount: number;
  bestSport: string;
}

export default function StatsGrid({ storiesCount, topScore, sportsCount, bestSport }: StatsGridProps) {
  const stats = [
    { label: 'Stories Today', value: storiesCount },
    { label: 'Top Score', value: topScore },
    { label: 'Sports Covered', value: sportsCount },
    { label: 'Best Sport', value: bestSport, capitalize: true },
  ];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 24 }}>
      {stats.map(s => (
        <div key={s.label} style={{ background: '#fff', borderRadius: 12, padding: 16, border: '1px solid #e2e8f0' }}>
          <div style={{ color: '#64748b', fontSize: 12, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            {s.label}
          </div>
          <div style={{ fontSize: 30, fontWeight: 800, marginTop: 4, textTransform: s.capitalize ? 'capitalize' : undefined } as React.CSSProperties}>
            {s.value}
          </div>
        </div>
      ))}
    </div>
  );
}
