'use client';

import { useState } from 'react';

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

function esc(s: unknown): string {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

const stageColors: Record<string, string> = {
  emerging: 'bg-slate-500',
  growing: 'bg-blue-600',
  viral: 'bg-red-600',
  peak: 'bg-amber-600',
  declining: 'bg-slate-400',
};

const recColors: Record<string, string> = {
  post_immediately: 'bg-red-600',
  post_within_3_hours: 'bg-amber-600',
  post_today: 'bg-blue-600',
  skip: 'bg-slate-400',
};

function scoreBar(v: number) {
  const pct = Math.min(100, Math.max(0, v || 0));
  const color = pct >= 80 ? 'bg-emerald-500' : pct >= 60 ? 'bg-blue-500' : pct >= 40 ? 'bg-amber-500' : 'bg-red-500';
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
      <div style={{ flex: 1, background: '#f1f5f9', borderRadius: 999, height: 8 }}>
        <div style={{ width: `${pct}%`, height: 8, borderRadius: 999, backgroundColor: color === 'bg-emerald-500' ? '#10b981' : color === 'bg-blue-500' ? '#3b82f6' : color === 'bg-amber-500' ? '#f59e0b' : '#ef4444' }} />
      </div>
      <span style={{ fontSize: 12, fontWeight: 500 }}>{pct}</span>
    </div>
  );
}

type BadgeVariant = 'stage' | 'rec';

function Badge({ variant, value }: { variant: BadgeVariant; value?: string }) {
  if (!value) return null;
  const colors = variant === 'stage' ? stageColors : recColors;
  const bg = colors[value] || 'bg-slate-400';
  const display = variant === 'rec' ? value.replace(/_/g, ' ') : value;
  return (
    <span style={{
      background: bg.replace('bg-', '#'),
      color: '#fff',
      fontSize: 12,
      padding: '2px 8px',
      borderRadius: 999,
      fontWeight: variant === 'rec' ? 600 : 400,
    }}>
      {display}
    </span>
  );
}

export default function StoryCard({ story, rank }: { story: Story; rank: number }) {
  const [genLoading, setGenLoading] = useState(false);
  const [genResult, setGenResult] = useState<string | null>(null);
  const [dlLoading, setDlLoading] = useState(false);
  const [dlUrl, setDlUrl] = useState<string | null>(null);
  const [showGallery, setShowGallery] = useState(false);
  const [galleryImages, setGalleryImages] = useState<Array<{ url: string; source: string; index: number }>>([]);
  const [galleryLoading, setGalleryLoading] = useState(false);

  const handleGenerateImage = async () => {
    setGenLoading(true);
    try {
      const r = await fetch(`/api/stories/${story.id}/generate-image`);
      const d = await r.json();
      setGenResult(d.prompt);
    } catch {
      setGenResult('Failed');
    }
    setGenLoading(false);
  };

  const handleDownloadImage = async () => {
    setDlLoading(true);
    try {
      const r = await fetch(`/api/stories/${story.id}/download-image`);
      const d = await r.json();
      setDlUrl(d.url);
    } catch {
      setDlUrl('failed');
    }
    setDlLoading(false);
  };

  const handleShowImages = async () => {
    if (showGallery) { setShowGallery(false); return; }
    setGalleryLoading(true);
    try {
      const r = await fetch(`/api/stories/${story.id}/images`);
      const imgs = await r.json();
      setGalleryImages(imgs || []);
      setShowGallery(true);
    } catch {
      setGalleryImages([]);
      setShowGallery(true);
    }
    setGalleryLoading(false);
  };

  const btnStyle: React.CSSProperties = {
    border: 'none',
    color: '#fff',
    fontSize: 12,
    fontWeight: 600,
    padding: '8px 16px',
    borderRadius: 8,
    cursor: 'pointer',
    display: 'inline-flex',
    alignItems: 'center',
    gap: 6,
    transition: 'all 0.2s',
  };

  return (
    <div style={{
      background: '#fff',
      borderRadius: 12,
      padding: 20,
      border: '1px solid #e2e8f0',
      transition: 'all 0.2s ease',
    }}
      onMouseEnter={e => { e.currentTarget.style.transform = 'translateY(-2px)'; e.currentTarget.style.boxShadow = '0 12px 24px -8px rgba(0,0,0,0.15)'; }}
      onMouseLeave={e => { e.currentTarget.style.transform = ''; e.currentTarget.style.boxShadow = ''; }}
    >
      <div style={{ display: 'flex', gap: 16, alignItems: 'flex-start' }}>
        <div style={{ fontSize: 24, fontWeight: 800, color: '#cbd5e1', width: 32, textAlign: 'center', flexShrink: 0 }}>
          {rank}
        </div>
        {story.image_url && (
          <img
            src={story.image_url}
            alt=""
            style={{ width: 80, height: 80, borderRadius: 8, objectFit: 'cover', flexShrink: 0 }}
            onError={e => { (e.target as HTMLImageElement).style.display = 'none'; }}
          />
        )}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 4 }}>
            <span style={{ background: '#f1f5f9', color: '#475569', fontSize: 12, fontWeight: 500, padding: '2px 8px', borderRadius: 4 }}>
              {story.sport || 'general'}
            </span>
            <Badge variant="stage" value={story.trend_stage} />
            <Badge variant="rec" value={story.recommendation} />
          </div>
          <h3 style={{ fontWeight: 600, fontSize: 18, lineHeight: 1.25 }}>{story.title}</h3>
          {story.ai_analysis && (
            <p style={{ color: '#64748b', fontSize: 14, marginTop: 4 }}>{story.ai_analysis}</p>
          )}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12, marginTop: 12 }}>
            <div><div style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500 }}>Virality</div>{scoreBar(story.virality_score || 0)}</div>
            <div><div style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500 }}>Emotional</div>{scoreBar(story.emotional_score || 0)}</div>
            <div><div style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500 }}>IG Fit</div>{scoreBar(story.instagram_score || 0)}</div>
            <div><div style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500 }}>Opportunity</div>{scoreBar(story.opportunity_score || 0)}</div>
          </div>
          {story.caption_suggestion && (
            <div style={{ marginTop: 12, background: '#f8fafc', borderRadius: 8, padding: 12, border: '1px solid #e2e8f0' }}>
              <p style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500, marginBottom: 4 }}>Caption Suggestion</p>
              <p style={{ fontSize: 14, color: '#334155' }}>{story.caption_suggestion}</p>
            </div>
          )}
          {story.hashtags && (
            <div style={{ marginTop: 8, fontSize: 12, color: '#2563eb' }}>{story.hashtags}</div>
          )}
          <div style={{ display: 'flex', gap: 12, marginTop: 12, flexWrap: 'wrap', alignItems: 'center' }}>
            {story.source_url && (
              <a href={story.source_url} target="_blank" rel="noopener noreferrer" style={{ fontSize: 12, color: '#94a3b8' }}>
                Source
              </a>
            )}
            <button onClick={handleDownloadImage} disabled={dlLoading} style={{ ...btnStyle, background: '#059669' }}>
              {dlLoading ? 'Saving...' : 'Download Image'}
            </button>
            <button onClick={handleGenerateImage} disabled={genLoading} style={{ ...btnStyle, background: '#9333ea' }}>
              {genLoading ? 'Generating...' : genResult ? 'Done' : 'Generate Prompt'}
            </button>
            {dlUrl && dlUrl !== 'failed' && (
              <a href={dlUrl} target="_blank" rel="noopener noreferrer" style={{ fontSize: 12, color: '#059669', fontWeight: 600 }}>
                Open Image
              </a>
            )}
            <button onClick={handleShowImages} disabled={galleryLoading} style={{ ...btnStyle, background: '#475569' }}>
              {galleryLoading ? 'Loading...' : showGallery ? 'Hide Images' : 'Show Images'}
            </button>
          </div>
          {genResult && genResult !== 'Failed' && (
            <div style={{ marginTop: 12, background: '#0f172a', borderRadius: 12, padding: 16, border: '1px solid #334155', maxWidth: 480 }}>
              <p style={{ color: '#94a3b8', fontSize: 12, fontWeight: 500, marginBottom: 8 }}>
                Copy this prompt into ChatGPT / DALL-E:
              </p>
              <textarea
                readOnly
                value={genResult}
                rows={8}
                style={{
                  width: '100%',
                  background: '#1e293b',
                  color: '#f1f5f9',
                  fontSize: 12,
                  borderRadius: 8,
                  padding: 12,
                  border: '1px solid #475569',
                  resize: 'none',
                }}
              />
              <button
                onClick={() => { navigator.clipboard.writeText(genResult); }}
                style={{ marginTop: 8, background: '#2563eb', color: '#fff', border: 'none', fontSize: 12, fontWeight: 600, padding: '8px 16px', borderRadius: 8, cursor: 'pointer' }}
              >
                Copy Prompt
              </button>
            </div>
          )}
          {showGallery && (
            <div style={{ marginTop: 12 }}>
              {galleryImages.length > 0 ? (
                <>
                  <p style={{ fontSize: 12, color: '#94a3b8', fontWeight: 500, marginBottom: 8 }}>
                    Images from article ({galleryImages.length} found)
                  </p>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
                    {galleryImages.map((img, i) => (
                      <div key={i} style={{ position: 'relative', background: '#f1f5f9', borderRadius: 8, overflow: 'hidden', aspectRatio: '16/9' }}>
                        <img src={img.url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} loading="lazy" onError={e => { (e.target as HTMLImageElement).parentElement!.style.display = 'none'; }} />
                        <div style={{ position: 'absolute', inset: 0, top: 'auto', background: 'linear-gradient(to top, rgba(0,0,0,0.7), transparent)', padding: 8, display: 'flex', gap: 8 }}>
                          <a href={img.url} target="_blank" rel="noopener noreferrer" style={{ color: '#fff', fontSize: 12, background: '#2563eb', padding: '4px 8px', borderRadius: 4 }}>Open</a>
                        </div>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <p style={{ fontSize: 12, color: '#94a3b8' }}>No images found</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
