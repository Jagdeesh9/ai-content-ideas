'use client';

import { useState, useEffect, useCallback } from 'react';
import StatsGrid from '@/components/StatsGrid';
import StoryCard from '@/components/StoryCard';

interface Story {
  id: number;
  title: string;
  sport?: string;
  trend_stage?: string;
  recommendation?: string;
  image_url?: string;
  ai_analysis?: string;
  virality_score?: number;
  emotional_score?: number;
  instagram_score?: number;
  opportunity_score?: number;
  caption_suggestion?: string;
  hashtags?: string;
  source_url?: string;
}

export default function Dashboard() {
  const [top5, setTop5] = useState<Story[]>([]);
  const [allStories, setAllStories] = useState<Story[]>([]);
  const [sports, setSports] = useState<string[]>([]);
  const [selectedSport, setSelectedSport] = useState('');
  const [refreshing, setRefreshing] = useState(false);

  const fetchData = useCallback(async () => {
    const [top5Res, sportsRes] = await Promise.all([
      fetch('/api/top5'),
      fetch('/api/sports'),
    ]);
    if (top5Res.ok) setTop5(await top5Res.json());
    if (sportsRes.ok) setSports(await sportsRes.json());
  }, []);

  const fetchStories = useCallback(async () => {
    const params = selectedSport ? `?sport=${encodeURIComponent(selectedSport)}` : '';
    const res = await fetch(`/api/stories${params}`);
    if (res.ok) setAllStories(await res.json());
  }, [selectedSport]);

  useEffect(() => { fetchData(); }, [fetchData]);
  useEffect(() => { fetchStories(); }, [fetchStories]);

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      await fetch('/api/refresh', { method: 'POST' });
      await fetchData();
      await fetchStories();
    } catch (e) {
      alert(`Refresh failed: ${e}`);
    }
    setRefreshing(false);
  };

  const topScore = top5.length > 0 ? Math.round(top5[0].opportunity_score || 0) : 0;
  const bestSport = sports.length > 0 ? sports[0] : '—';

  const today = new Date().toISOString().split('T')[0];

  const headerStyle: React.CSSProperties = {
    background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)',
    color: '#fff',
    padding: '16px 24px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
  };

  const containerStyle: React.CSSProperties = {
    maxWidth: 1280,
    margin: '0 auto',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  };

  return (
    <div>
      <div style={headerStyle}>
        <div style={containerStyle}>
          <div>
            <div style={{ fontSize: 24, fontWeight: 800, letterSpacing: '-0.03em' }}>Sports Intelligence</div>
            <div style={{ color: '#94a3b8', fontSize: 14 }}>
              AI-Powered Analysis for <em style={{ color: '#60a5fa', fontStyle: 'normal', fontWeight: 600 }}>@lets_c_you</em>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
            <span style={{ background: '#334155', padding: '2px 10px', borderRadius: 999, fontSize: 12 }}>{today}</span>
            <span style={{ background: '#059669', padding: '2px 10px', borderRadius: 999, fontSize: 12 }}>LIVE</span>
            <button
              onClick={handleRefresh}
              disabled={refreshing}
              style={{
                background: '#2563eb',
                color: '#fff',
                border: 'none',
                padding: '8px 16px',
                borderRadius: 8,
                fontSize: 14,
                fontWeight: 600,
                cursor: refreshing ? 'not-allowed' : 'pointer',
                opacity: refreshing ? 0.7 : 1,
                display: 'flex',
                alignItems: 'center',
                gap: 8,
              }}
            >
              <svg width={14} height={14} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              {refreshing ? 'Running...' : 'Refresh'}
            </button>
          </div>
        </div>
      </div>

      <div style={{ maxWidth: 1280, margin: '0 auto', padding: '24px' }}>
        <StatsGrid
          storiesCount={allStories.length}
          topScore={topScore}
          sportsCount={sports.length}
          bestSport={bestSport}
        />

        <div style={{ marginBottom: 24 }}>
          <div style={{ fontSize: 20, fontWeight: 700, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ background: '#2563eb', color: '#fff', fontSize: 12, padding: '2px 8px', borderRadius: 4 }}>TOP 5</span>
            Stories Most Likely to Go Viral
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {top5.map((story, i) => (
              <StoryCard key={story.id} story={story} rank={i + 1} />
            ))}
            {top5.length === 0 && (
              <div style={{ textAlign: 'center', padding: 48, color: '#94a3b8', background: '#fff', borderRadius: 12, border: '2px dashed #e2e8f0' }}>
                <p style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>No stories yet</p>
                <p style={{ fontSize: 14 }}>Click Refresh to run the sports analysis pipeline</p>
              </div>
            )}
          </div>
        </div>

        <div>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
            <h2 style={{ fontSize: 20, fontWeight: 700, margin: 0 }}>All Stories Today</h2>
            <select
              value={selectedSport}
              onChange={e => setSelectedSport(e.target.value)}
              style={{
                background: '#fff',
                border: '1px solid #cbd5e1',
                borderRadius: 8,
                padding: '6px 12px',
                fontSize: 14,
              }}
            >
              <option value="">All Sports</option>
              {sports.map(s => (
                <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
              ))}
            </select>
          </div>
          <div style={{ background: '#fff', borderRadius: 12, border: '1px solid #e2e8f0', overflow: 'hidden' }}>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', fontSize: 14, borderCollapse: 'collapse' }}>
                <thead>
                  <tr style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0' }}>
                    <th style={{ textAlign: 'left', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Title</th>
                    <th style={{ textAlign: 'left', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Sport</th>
                    <th style={{ textAlign: 'center', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Score</th>
                    <th style={{ textAlign: 'center', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Virality</th>
                    <th style={{ textAlign: 'center', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Emotional</th>
                    <th style={{ textAlign: 'center', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>IG Fit</th>
                    <th style={{ textAlign: 'center', padding: '12px 16px', fontWeight: 500, color: '#64748b' }}>Recommendation</th>
                  </tr>
                </thead>
                <tbody>
                  {allStories.map(s => (
                    <tr key={s.id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                      <td style={{ padding: '12px 16px', fontWeight: 500, maxWidth: 320, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {s.title}
                      </td>
                      <td style={{ padding: '12px 16px' }}>
                        <span style={{ background: '#f1f5f9', fontSize: 12, padding: '2px 8px', borderRadius: 4 }}>
                          {s.sport || '—'}
                        </span>
                      </td>
                      <td style={{ textAlign: 'center', fontWeight: 700 }}>{Math.round(s.opportunity_score || 0)}</td>
                      <td style={{ textAlign: 'center' }}>{s.virality_score || 0}</td>
                      <td style={{ textAlign: 'center' }}>{s.emotional_score || 0}</td>
                      <td style={{ textAlign: 'center' }}>{s.instagram_score || 0}</td>
                      <td style={{ textAlign: 'center' }}>
                        {s.recommendation && (
                          <span style={{
                            background: s.recommendation === 'post_immediately' ? '#dc2626' : s.recommendation === 'post_within_3_hours' ? '#d97706' : s.recommendation === 'post_today' ? '#2563eb' : '#94a3b8',
                            color: '#fff',
                            fontSize: 12,
                            padding: '2px 8px',
                            borderRadius: 999,
                            fontWeight: 600,
                          }}>
                            {s.recommendation.replace(/_/g, ' ')}
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                  {allStories.length === 0 && (
                    <tr>
                      <td colSpan={7} style={{ textAlign: 'center', padding: 32, color: '#94a3b8' }}>No stories</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
