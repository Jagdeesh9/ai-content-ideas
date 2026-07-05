"""
Sports Intelligence Agent — FastAPI Server

Endpoints:
  GET  /            Dashboard (HTML)
  GET  /api/top5    Top 5 stories for today
  GET  /api/stories All stories for today (filterable by sport)
  GET  /api/report  Latest daily report
  GET  /api/sports  List of sports with stories
  POST /api/refresh Trigger a fresh analysis run
  GET  /api/health  Health check
"""

import os
import sys
import json
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import httpx
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))
from database import init_db, get_top5_stories, get_all_stories, get_latest_report, get_sports, get_connection
from agent import run_pipeline
from image_gen import generate_story_image

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="Sports Intelligence Agent",
    description="AI-powered sports news analysis for @lets_c_you",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Dashboard HTML ──────────────────────────────────────────────

def render_cards_html(stories):
    def esc(s):
        return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;').replace("'",'&#39;')

    def stage_badge(s):
        c = {'emerging':'bg-slate-500','growing':'bg-blue-600','viral':'bg-red-600','peak':'bg-amber-600','declining':'bg-slate-400'}
        return '<span class="{} text-white text-xs px-2 py-0.5 rounded-full">{}</span>'.format(c.get(s,'bg-slate-500'), esc(s))

    def rec_badge(r):
        c = {'post_immediately':'bg-red-600','post_within_3_hours':'bg-amber-600','post_today':'bg-blue-600','skip':'bg-slate-400'}
        return '<span class="{} text-white text-xs px-2 py-0.5 rounded-full font-medium">{}</span>'.format(c.get(r,'bg-slate-400'), esc(r.replace('_',' ')))

    def score_bar(v, m=100):
        pct = min(100, v)
        color = 'bg-emerald-500' if pct>=80 else 'bg-blue-500' if pct>=60 else 'bg-amber-500' if pct>=40 else 'bg-red-500'
        return '<div class="w-full bg-slate-100 rounded-full h-2"><div class="{} h-2 rounded-full" style="width:{}%"></div></div><span class="text-xs font-medium ml-1">{}</span>'.format(color, pct, v)

    cards = []
    for i, s in enumerate(stories):
        img_html = ''
        if s.get('image_url'):
            img_html = '<img src="{}" class="w-20 h-20 rounded-lg object-cover shrink-0" onerror="this.style.display=\'none\'">'.format(esc(s['image_url']))
        cards.append("""
        <div class="bg-white rounded-xl p-5 shadow-sm border border-slate-200 card-hover">
          <div class="flex items-start gap-4">
            <div class="text-2xl font-extrabold text-slate-300 w-8 text-center shrink-0">{rank}</div>
            {img}
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-1">
                <span class="bg-slate-100 text-slate-600 text-xs font-medium px-2 py-0.5 rounded">{sport}</span>
                {stage}
                {rec}
              </div>
              <h3 class="font-semibold text-lg leading-tight">{title}</h3>
              {analysis}
              <div class="grid grid-cols-2 md:grid-cols-4 gap-3 mt-3">
                <div><p class="text-xs text-slate-400 font-medium">Virality</p><div class="flex items-center gap-1">{vb}</div></div>
                <div><p class="text-xs text-slate-400 font-medium">Emotional</p><div class="flex items-center gap-1">{eb}</div></div>
                <div><p class="text-xs text-slate-400 font-medium">IG Fit</p><div class="flex items-center gap-1">{ib}</div></div>
                <div><p class="text-xs text-slate-400 font-medium">Opportunity</p><div class="flex items-center gap-1">{ob}</div></div>
              </div>
              {caption}
              {hashtags}
              <div class="flex items-center gap-3 mt-3 flex-wrap">
                {source}
                <button onclick="downloadImg({sid}, this)" class="bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-all flex items-center gap-1.5">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
                  Download Image
                </button>
                <button onclick="generateImage({sid}, this)" class="bg-purple-600 hover:bg-purple-700 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-all flex items-center gap-1.5">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
                  Generate Prompt
                </button>
                <a id="dl-{sid}" class="hidden text-xs text-emerald-600 font-semibold hover:underline flex items-center gap-1" target="_blank">Open Image</a>
                <button onclick="showImages({sid}, this)" class="bg-slate-600 hover:bg-slate-700 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-all flex items-center gap-1.5">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
                  Show Images
                </button>
              </div>
              <div id="img-gallery-{sid}" class="mt-3 hidden"></div>
              <div id="img-preview-{sid}" class="mt-3 hidden"></div>
            </div>
          </div>
        </div>
        """.format(
            rank=i+1,
            img=img_html,
            sport=esc(s.get('sport','general')),
            stage=stage_badge(s.get('trend_stage','')),
            rec=rec_badge(s.get('recommendation','')),
            title=esc(s.get('title','')),
            analysis='<p class="text-slate-500 text-sm mt-1">{}</p>'.format(esc(s.get('ai_analysis',''))) if s.get('ai_analysis') else '',
            vb=score_bar(s.get('virality_score',0) or 0),
            eb=score_bar(s.get('emotional_score',0) or 0),
            ib=score_bar(s.get('instagram_score',0) or 0),
            ob=score_bar(s.get('opportunity_score',0) or 0, m=100),
            caption='<div class="mt-3 bg-slate-50 rounded-lg p-3 border border-slate-200"><p class="text-xs text-slate-400 font-medium mb-1">Caption Suggestion</p><p class="text-sm text-slate-700">{}</p></div>'.format(esc(s.get('caption_suggestion',''))) if s.get('caption_suggestion') else '',
            hashtags='<div class="mt-2 text-xs text-blue-600">{}</div>'.format(esc(s.get('hashtags',''))) if s.get('hashtags') else '',
            source='<a href="{}" target="_blank" class="text-xs text-slate-400 hover:text-blue-600">Source</a>'.format(esc(s['source_url'])) if s.get('source_url') else '',
            sid=s['id'],
        ))
    return '\n'.join(cards)


DASHBOARD_TPL = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Sports Intelligence - @lets_c_you</title>
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:#f1f5f9; color:#0f172a; }}
    .gb {{ background:linear-gradient(135deg,#0f172a 0%,#1e293b 100%); color:#fff; padding:16px 24px; box-shadow:0 4px 12px rgba(0,0,0,.15); }}
    .mw {{ max-width:1280px; margin:0 auto; display:flex; align-items:center; justify-content:space-between; }}
    .h1 {{ font-size:1.5rem; font-weight:800; letter-spacing:-.03em; }}
    .sub {{ color:#94a3b8; font-size:.875rem; }}
    .sub em {{ color:#60a5fa; font-style:normal; font-weight:600; }}
    .badge {{ background:#334155; padding:2px 10px; border-radius:999px; font-size:.75rem; }}
    .live {{ background:#059669; }}
    .btn {{ background:#2563eb; color:#fff; border:none; padding:8px 16px; border-radius:8px; font-size:.875rem; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; gap:8px; }}
    .btn:hover {{ background:#1d4ed8; }}
    .wrap {{ max-width:1280px; margin:0 auto; padding:24px 24px; }}
    .grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:24px; }}
    .card {{ background:#fff; border-radius:12px; padding:16px; border:1px solid #e2e8f0; }}
    .card-hover {{ transition:all .2s ease; }}
    .card-hover:hover {{ transform:translateY(-2px); box-shadow:0 12px 24px -8px rgba(0,0,0,.15); }}
    .stat-label {{ color:#64748b; font-size:.75rem; font-weight:600; text-transform:uppercase; letter-spacing:.05em; }}
    .stat-num {{ font-size:1.875rem; font-weight:800; margin-top:4px; }}
    .section-title {{ font-size:1.25rem; font-weight:700; margin-bottom:16px; display:flex; align-items:center; gap:8px; }}
    .top5-badge {{ background:#2563eb; color:#fff; font-size:.75rem; padding:2px 8px; border-radius:4px; }}
    .tag {{ background:#f1f5f9; color:#475569; font-size:.75rem; font-weight:500; padding:2px 8px; border-radius:4px; }}
    .flex {{ display:flex; }}
    .flex-wrap {{ flex-wrap:wrap; }}
    .items-center {{ align-items:center; }}
    .gap-1 {{ gap:4px; }}
    .gap-2 {{ gap:8px; }}
    .gap-3 {{ gap:12px; }}
    .gap-4 {{ gap:16px; }}
    .mt-1 {{ margin-top:4px; }}
    .mt-2 {{ margin-top:8px; }}
    .mt-3 {{ margin-top:12px; }}
    .mb-1 {{ margin-bottom:4px; }}
    .mb-4 {{ margin-bottom:16px; }}
    .mb-6 {{ margin-bottom:24px; }}
    .text-xs {{ font-size:.75rem; }}
    .text-sm {{ font-size:.875rem; }}
    .text-lg {{ font-size:1.125rem; }}
    .text-2xl {{ font-size:1.5rem; }}
    .font-medium {{ font-weight:500; }}
    .font-semibold {{ font-weight:600; }}
    .font-bold {{ font-weight:700; }}
    .font-extrabold {{ font-weight:800; }}
    .leading-tight {{ line-height:1.25; }}
    .text-center {{ text-align:center; }}
    .text-slate-300 {{ color:#cbd5e1; }}
    .text-slate-400 {{ color:#94a3b8; }}
    .text-slate-500 {{ color:#64748b; }}
    .text-slate-600 {{ color:#475569; }}
    .text-slate-700 {{ color:#334155; }}
    .text-blue-400 {{ color:#60a5fa; }}
    .text-blue-600 {{ color:#2563eb; }}
    .text-white {{ color:#fff; }}
    .bg-white {{ background:#fff; }}
    .bg-slate-50 {{ background:#f8fafc; }}
    .bg-slate-100 {{ background:#f1f5f9; }}
    .bg-slate-200 {{ background:#e2e8f0; }}
    .bg-slate-700 {{ background:#334155; }}
    .bg-slate-800 {{ background:#1e293b; }}
    .bg-slate-900 {{ background:#0f172a; }}
    .bg-blue-600 {{ background:#2563eb; }}
    .bg-emerald-500 {{ background:#10b981; }}
    .bg-emerald-600 {{ background:#059669; }}
    .bg-red-500 {{ background:#ef4444; }}
    .bg-red-600 {{ background:#dc2626; }}
    .bg-amber-500 {{ background:#f59e0b; }}
    .bg-amber-600 {{ background:#d97706; }}
    .bg-purple-600 {{ background:#9333ea; }}
    .bg-pink-500 {{ background:#ec4899; }}
    .rounded {{ border-radius:4px; }}
    .rounded-lg {{ border-radius:8px; }}
    .rounded-xl {{ border-radius:12px; }}
    .rounded-full {{ border-radius:999px; }}
    .border {{ border:1px solid #e2e8f0; }}
    .border-dashed {{ border-style:dashed; }}
    .border-slate-200 {{ border-color:#e2e8f0; }}
    .border-slate-300 {{ border-color:#cbd5e1; }}
    .border-slate-600 {{ border-color:#475569; }}
    .border-slate-700 {{ border-color:#334155; }}
    .shrink-0 {{ flex-shrink:0; }}
    .w-8 {{ width:32px; }}
    .w-20 {{ width:80px; }}
    .h-2 {{ height:8px; }}
    .h-20 {{ height:80px; }}
    .h-3\\.5 {{ height:14px; }}
    .w-3\\.5 {{ width:14px; }}
    .w-full {{ width:100%; }}
    .object-cover {{ object-fit:cover; }}
    .p-3 {{ padding:12px; }}
    .p-4 {{ padding:16px; }}
    .p-5 {{ padding:20px; }}
    .p-6 {{ padding:24px; }}
    .p-8 {{ padding:32px; }}
    .px-2 {{ padding-left:8px; padding-right:8px; }}
    .px-3 {{ padding-left:12px; padding-right:12px; }}
    .px-4 {{ padding-left:16px; padding-right:16px; }}
    .px-6 {{ padding-left:24px; padding-right:24px; }}
    .py-1 {{ padding-top:4px; padding-bottom:4px; }}
    .py-1\\.5 {{ padding-top:6px; padding-bottom:6px; }}
    .py-2 {{ padding-top:8px; padding-bottom:8px; }}
    .py-3 {{ padding-top:12px; padding-bottom:12px; }}
    .py-4 {{ padding-top:16px; padding-bottom:16px; }}
    .py-6 {{ padding-top:24px; padding-bottom:24px; }}
    .py-8 {{ padding-top:32px; padding-bottom:32px; }}
    .py-12 {{ padding-top:48px; padding-bottom:48px; }}
    .ml-1 {{ margin-left:4px; }}
    .hidden {{ display:none; }}
    .max-w-xs {{ max-width:20rem; }}
    .truncate {{ overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
    .overflow-hidden {{ overflow:hidden; }}
    .overflow-x-auto {{ overflow-x:auto; }}
    .space-y-4 > * + * {{ margin-top:16px; }}
    .capitalize {{ text-transform:capitalize; }}
    table {{ width:100%; font-size:.875rem; border-collapse:collapse; }}
    th {{ text-align:left; padding:12px 16px; font-weight:500; color:#64748b; }}
    td {{ padding:12px 16px; }}
    thead {{ background:#f8fafc; border-bottom:1px solid #e2e8f0; }}
    tr {{ border-bottom:1px solid #f1f5f9; }}
    tr:hover {{ background:#f8fafc; }}
    select {{ background:#fff; border:1px solid #cbd5e1; border-radius:8px; padding:6px 12px; font-size:.875rem; }}
    textarea {{ width:100%; background:#1e293b; color:#f1f5f9; font-size:.75rem; border-radius:8px; padding:12px; border:1px solid #475569; }}
    textarea:focus {{ outline:none; border-color:#60a5fa; }}
    .card-hover {{ transition:all .2s ease; }}
    .card-hover:hover {{ transform:translateY(-2px); box-shadow:0 12px 24px -8px rgba(0,0,0,.15); }}
    .capitalize {{ text-transform:capitalize; }}
    .grid-cols-2 {{ grid-template-columns:repeat(2,1fr); }}
    @media (min-width:768px) {{ .md\\:grid-cols-4 {{ grid-template-columns:repeat(4,1fr); }} }}
    a {{ color:#2563eb; text-decoration:none; }}
    a:hover {{ text-decoration:underline; }}
  </style>
</head>
<body>
  <div class="gb">
    <div class="mw">
      <div>
        <div class="h1">Sports Intelligence</div>
        <div class="sub">AI-Powered Analysis for <em>@lets_c_you</em></div>
      </div>
      <div class="flex items-center gap-3">
        <span id="date-badge" class="badge">{date}</span>
        <span class="badge live">LIVE</span>
        <button onclick="refreshData()" class="btn">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
          Refresh
        </button>
      </div>
    </div>
  </div>

  <div class="wrap">
    <div class="grid">
      <div class="card"><div class="stat-label">Stories Today</div><div class="stat-num">{stories_count}</div></div>
      <div class="card"><div class="stat-label">Top Score</div><div class="stat-num">{top_score}</div></div>
      <div class="card"><div class="stat-label">Sports Covered</div><div class="stat-num">{sports_count}</div></div>
      <div class="card"><div class="stat-label">Best Sport</div><div class="stat-num capitalize">{best_sport}</div></div>
    </div>

    <div class="mb-6">
      <div class="section-title"><span class="top5-badge">TOP 5</span> Stories Most Likely to Go Viral</div>
      <div class="space-y-4" id="top5-container">
{cards}
      </div>
    </div>

    <div>
      <div class="flex items-center justify-between mb-4">
        <div class="section-title" style="margin-bottom:0">All Stories Today</div>
        <select id="sport-filter" onchange="fetchTable()">
          <option value="">All Sports</option>
          {sport_options}
        </select>
      </div>
      <div class="card" style="padding:0">
        <div class="overflow-x-auto">
          <table>
            <thead><tr>
              <th>Title</th><th>Sport</th><th style="text-align:center">Score</th>
              <th style="text-align:center">Virality</th><th style="text-align:center">Emotional</th>
              <th style="text-align:center">IG Fit</th><th style="text-align:center">Recommendation</th>
            </tr></thead>
            <tbody id="stories-tbody">
              {table_rows}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <script>
    const API = '';
    async function fetchJSON(u) {{ const r = await fetch(u); if(!r.ok) throw new Error(await r.text()); return r.json(); }}

    function ex(s) {{ return String(s).replace(/[&<>"'`]/g,'').replace(/\\?/g,'\\ufffd'); }}

    function stageBadge(s) {{
      const c={{emerging:'bg-slate-500',growing:'bg-blue-600',viral:'bg-red-600',peak:'bg-amber-600',declining:'bg-slate-400'}};
      return '<span class="'+ (c[s]||'bg-slate-500') +' text-white text-xs px-2 py-0.5 rounded-full">'+ex(s)+'</span>';
    }}

    function recBadge(r) {{
      const c={{post_immediately:'bg-red-600',post_within_3_hours:'bg-amber-600',post_today:'bg-blue-600',skip:'bg-slate-400'}};
      return '<span class="'+ (c[r]||'bg-slate-400') +' text-white text-xs px-2 py-0.5 rounded-full font-medium">'+ex((r||'').replace(/_/g,' '))+'</span>';
    }}

    function scoreBar(v) {{
      v=Math.min(100,v||0); var c=v>=80?'bg-emerald-500':v>=60?'bg-blue-500':v>=40?'bg-amber-500':'bg-red-500';
      return '<div class="w-full bg-slate-100 rounded-full h-2"><div class="'+c+' h-2 rounded-full" style="width:0%"></div></div><span class="text-xs font-medium ml-1">'+v+'</span>';
    }}

    async function fetchTable() {{
      var s=document.getElementById('sport-filter').value;
      try {{
        var d=await fetchJSON(API+'/api/stories?sport='+encodeURIComponent(s));
        var t=document.getElementById('stories-tbody');
        if(!d||!d.length) {{ t.innerHTML='<tr><td colspan="7" style="text-align:center;padding:32px;color:#94a3b8">No stories</td></tr>'; return; }}
        var h='';
        for(var i=0;i<d.length;i++) {{
          var r=d[i];
          h+='<tr class="border-b border-slate-100">'
            +'<td class="px-4 py-3 font-medium max-w-xs truncate">'+ex(r.title)+'</td>'
            +'<td class="px-4 py-3"><span class="bg-slate-100 text-xs px-2 py-0.5 rounded">'+ex(r.sport||'&mdash;')+'</span></td>'
            +'<td style="text-align:center;font-weight:700">'+Math.round(r.opportunity_score||0)+'</td>'
            +'<td style="text-align:center">'+(r.virality_score||0)+'</td>'
            +'<td style="text-align:center">'+(r.emotional_score||0)+'</td>'
            +'<td style="text-align:center">'+(r.instagram_score||0)+'</td>'
            +'<td style="text-align:center">'+recBadge(r.recommendation)+'</td>'
            +'</tr>';
        }}
        t.innerHTML=h;
      }} catch(e) {{ document.getElementById('stories-tbody').innerHTML='<tr><td colspan="7" style="text-align:center;padding:32px;color:#ef4444">Error: '+e.message+'</td></tr>'; }}
    }}

    async function generateImage(sid,btn) {{
      btn.disabled=true; btn.innerHTML='Generating...';
      try {{
        var d=await fetchJSON(API+'/api/stories/'+sid+'/generate-image');
        var pid='p'+sid+Date.now();
        var prev=document.getElementById('img-preview-'+sid);
        prev.classList.remove('hidden');
        var ta=document.createElement('textarea');
        ta.id=pid; ta.className='w-full bg-slate-800 text-slate-100 text-xs rounded-lg p-3 border border-slate-600 focus:outline-none focus:border-blue-500'; ta.rows=8; ta.readOnly=true; ta.value=d.prompt;
        var copyBtn=document.createElement('button');
        copyBtn.textContent='Copy Prompt'; copyBtn.className='mt-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-medium px-4 py-2 rounded-lg';
        copyBtn.onclick=function(){{ ta.select(); navigator.clipboard.writeText(ta.value).then(function(){{ copyBtn.textContent='Copied!'; setTimeout(function(){{ copyBtn.textContent='Copy Prompt'; }},2000); }}); }};
        var box=document.createElement('div');
        box.className='bg-slate-900 rounded-xl p-4 border border-slate-700 mt-2 max-w-lg';
        box.innerHTML='<p class="text-slate-400 text-xs font-medium mb-2">Copy this prompt into ChatGPT / DALL-E:</p>';
        box.appendChild(ta); box.appendChild(copyBtn);
        prev.innerHTML=''; prev.appendChild(box);
        btn.innerHTML='Done'; btn.className='bg-emerald-600 text-white text-xs font-semibold px-4 py-2 rounded-lg';
      }} catch(e) {{ btn.innerHTML='Failed'; setTimeout(function(){{ btn.innerHTML='Generate Prompt'; btn.disabled=false; btn.className='bg-purple-600 hover:bg-purple-700 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-all flex items-center gap-1.5'; }},3000); }}
    }}

    async function downloadImg(sid,btn) {{
      btn.disabled=true; btn.innerHTML='Saving...';
      try {{
        var d=await fetchJSON(API+'/api/stories/'+sid+'/download-image');
        var link=document.getElementById('dl-'+sid);
        link.href=d.url; link.classList.remove('hidden');
        btn.innerHTML='Saved'; btn.className='bg-emerald-600 text-white text-xs font-semibold px-4 py-2 rounded-lg opacity-60';
      }} catch(e) {{ btn.innerHTML='Failed'; setTimeout(function(){{ btn.innerHTML='Download Image'; btn.disabled=false; }},3000); }}
    }}

    async function showImages(sid,btn) {{
      var gallery=document.getElementById('img-gallery-'+sid);
      if(!gallery.classList.contains('hidden')) {{ gallery.classList.add('hidden'); btn.innerHTML='Show Images'; return; }}
      btn.disabled=true; btn.innerHTML='Loading...';
      try {{
        var imgs=await fetchJSON(API+'/api/stories/'+sid+'/images');
        if(!imgs||!imgs.length) {{ btn.innerHTML='No images'; setTimeout(function(){{ btn.innerHTML='Show Images'; btn.disabled=false; }},2000); return; }}
        gallery.innerHTML=''; gallery.classList.remove('hidden');
        var label=document.createElement('p');
        label.className='text-xs text-slate-400 font-medium mb-2'; label.textContent='Images from article ('+imgs.length+' found)';
        gallery.appendChild(label);
        var grid=document.createElement('div');
        grid.className='grid grid-cols-2 md:grid-cols-3 gap-3';
        for(var i=0;i<imgs.length;i++) {{
          (function(url){{
            var wrap=document.createElement('div');
            wrap.className='relative bg-slate-100 rounded-lg overflow-hidden';
            wrap.style.aspectRatio='16/9';
            var img=document.createElement('img');
            img.src=url; img.className='w-full h-full object-cover'; img.loading='lazy';
            img.onerror=function(){{ this.parentElement.style.display='none'; }};
            wrap.appendChild(img);
            var ov=document.createElement('div');
            ov.className='absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent p-2 flex gap-2';
            var al=document.createElement('a');
            al.href=url; al.target='_blank'; al.className='text-white text-xs bg-blue-600 px-2 py-1 rounded hover:bg-blue-700'; al.textContent='Open';
            ov.appendChild(al);
            var sb=document.createElement('button');
            sb.className='text-white text-xs bg-emerald-600 px-2 py-1 rounded hover:bg-emerald-700'; sb.textContent='Save';
            sb.onclick=function(){{ this.textContent='Saving...'; this.disabled=true;
              fetchJSON(API+'/api/stories/'+sid+'/download-url?url='+encodeURIComponent(url)).then(function(d){{ sb.innerHTML='<a href=\"'+d.url+'\" target=\"_blank\" class=\"text-white text-xs\">Open</a>'; }}).catch(function(){{ sb.textContent='Failed'; }});
            }};
            ov.appendChild(sb);
            var aiBtn=document.createElement('button');
            aiBtn.className='text-white text-xs bg-fuchsia-600 px-2 py-1 rounded hover:bg-fuchsia-700'; aiBtn.textContent='AI';
            aiBtn.onclick=async function(){{ this.textContent='...'; this.disabled=true;
              try {{
                var d=await fetchJSON(API+'/api/stories/'+sid+'/generate-ai-image?ref_url='+encodeURIComponent(url));
                var a=document.createElement('a');
                a.href=d.url; a.target='_blank'; a.className='text-white text-xs underline'; a.textContent='Result';
                this.parentElement.replaceChild(a, this);
              }} catch(e) {{ this.textContent='Err'; setTimeout(function(){{ aiBtn.textContent='AI'; aiBtn.disabled=false; }},3000); }}
            }};
            ov.appendChild(aiBtn);
            wrap.appendChild(ov);
            grid.appendChild(wrap);
          }})(imgs[i].url);
        }}
        gallery.appendChild(grid);
        btn.innerHTML='Hide Images'; btn.disabled=false;
      }} catch(e) {{ btn.innerHTML='Error'; setTimeout(function(){{ btn.innerHTML='Show Images'; btn.disabled=false; }},3000); }}
    }}

    async function refreshData() {{
      var btn=document.querySelector('.btn'); btn.disabled=true;
      try {{ await fetch(API+'/api/refresh',{{method:'POST'}}); window.location.reload(); }} catch(e) {{ alert('Refresh failed: '+e.message); }}
      btn.disabled=false;
    }}

    document.addEventListener('DOMContentLoaded', function() {{
      document.getElementById('date-badge').textContent=new Date().toISOString().split('T')[0];
      fetchTable();
    }});
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    stories = get_top5_stories()
    all_stories = get_all_stories(limit=50)
    sports = get_sports()
    today = datetime.now().strftime('%Y-%m-%d')
    top_score = round(stories[0]['opportunity_score']) if stories else 0
    sport_options = ''.join('<option value="{}">{}</option>'.format(s, s.capitalize()) for s in sports)

    def esc(s):
        return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;').replace("'",'&#39;')

    def rec_badge(r):
        c = {'post_immediately':'bg-red-600','post_within_3_hours':'bg-amber-600','post_today':'bg-blue-600','skip':'bg-slate-400'}
        return '<span class="{} text-white text-xs px-2 py-0.5 rounded-full font-medium">{}</span>'.format(c.get(r,'bg-slate-400'), esc(r.replace('_',' '))) if r else ''

    table_rows = ''
    for s in all_stories:
        table_rows += '<tr>'
        table_rows += '<td class="px-4 py-3 font-medium max-w-xs truncate">{}</td>'.format(esc(s.get('title','')))
        table_rows += '<td class="px-4 py-3"><span class="bg-slate-100 text-xs px-2 py-0.5 rounded">{}</span></td>'.format(esc(s.get('sport','\u2014')))
        table_rows += '<td style="text-align:center;font-weight:700">{}</td>'.format(round(s.get('opportunity_score',0) or 0))
        table_rows += '<td style="text-align:center">{}</td>'.format(s.get('virality_score',0) or 0)
        table_rows += '<td style="text-align:center">{}</td>'.format(s.get('emotional_score',0) or 0)
        table_rows += '<td style="text-align:center">{}</td>'.format(s.get('instagram_score',0) or 0)
        table_rows += '<td style="text-align:center">{}</td>'.format(rec_badge(s.get('recommendation','')))
        table_rows += '</tr>'

    return DASHBOARD_TPL.format(
        date=today,
        stories_count=len(all_stories),
        top_score=top_score,
        sports_count=len(sports),
        best_sport=esc(sports[0].capitalize()) if sports else '\u2014',
        cards=render_cards_html(stories),
        sport_options=sport_options,
        table_rows=table_rows,
    )

# ─── Routes ───────────────────────────────────────────────────────

# Serve generated images
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

images_dir = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(images_dir, exist_ok=True)
app.mount("/images", StaticFiles(directory=images_dir), name="images")

@app.get("/api/stories/{story_id}/images")
async def story_images(story_id: int):
    import httpx
    from bs4 import BeautifulSoup
    cache_path = os.path.join(images_dir, f"story_{story_id}_images.json")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)

    conn = get_connection()
    row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Story not found")
    story = dict(row)
    source_url = story.get("source_url")
    if not source_url:
        return []

    images = []
    seen = set()
    def norm(u):
        """Normalize URL to deduplicate size variants (same base path = same image)."""
        from urllib.parse import urlparse, urlunparse
        p = urlparse(u)
        parts = p.path.rsplit("/", 1)
        base = parts[0] if len(parts) > 1 else p.path
        return urlunparse((p.scheme, p.netloc, base, "", "", ""))

    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}) as client:
            resp = await client.get(source_url)
            resp.raise_for_status()
            html = resp.text
            soup = BeautifulSoup(html, "lxml")

            meta_tags = (
                soup.find_all("meta", property="og:image") +
                soup.find_all("meta", attrs={"name": "twitter:image"}) +
                soup.find_all("meta", property="og:image:secure_url")
            )
            for tag in meta_tags:
                url = tag.get("content", "")
                if url and norm(url) not in seen:
                    seen.add(norm(url))
                    images.append({"url": url, "source": "meta", "index": len(images)})

            for img in soup.find_all("img"):
                src = img.get("src") or img.get("data-src") or ""
                if not src or not src.startswith("http"):
                    continue
                w = img.get("width", "0")
                h = img.get("height", "0")
                try: w = int(w)
                except: w = 0
                try: h = int(h)
                except: h = 0
                skip_small = (w < 200 or h < 200) and w > 0 and h > 0
                src_lower = src.lower()
                skip_icon = any(x in src_lower for x in ["logo", "icon", "avatar", "banner", "sprite", "pixel", "thumb"])
                if skip_small or skip_icon:
                    continue
                key = norm(src)
                if key not in seen:
                    seen.add(key)
                    images.append({"url": src, "source": "img", "index": len(images)})

        if story.get("image_url"):
            key = norm(story["image_url"])
            if key not in seen:
                images.insert(0, {"url": story["image_url"], "source": "rss", "index": 0})
                for i, img in enumerate(images):
                    img["index"] = i

        images = images[:15]
        for i, img in enumerate(images):
            img["index"] = i
    except Exception as e:
        print(f"  [Images] Failed to fetch images for story {story_id}: {e}")
        if story.get("image_url"):
            return [{"url": story["image_url"], "source": "rss", "index": 0}]
        return []

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(images, f, indent=2, ensure_ascii=False)
    return images


@app.get("/api/stories/{story_id}/download-image")
async def download_story_image(story_id: int):
    import httpx
    conn = get_connection()
    row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Story not found")
    story = dict(row)
    img_url = story.get("image_url")
    if not img_url:
        raise HTTPException(404, "No image URL for this story")

    ext = os.path.splitext(img_url.split("?")[0])[1] or ".jpg"
    local_path = os.path.join(images_dir, f"story_{story_id}_source{ext}")

    if not os.path.exists(local_path):
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                resp = await client.get(img_url)
                resp.raise_for_status()
                with open(local_path, "wb") as f:
                    f.write(resp.content)
        except Exception as e:
            raise HTTPException(502, f"Failed to download image: {e}")

    return {"url": f"/images/story_{story_id}_source{ext}", "story_id": story_id}


@app.get("/api/stories/{story_id}/download-url")
async def download_image_url(story_id: int, url: str = Query(...)):
    from urllib.parse import unquote
    url = unquote(url)
    safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in url.split("/")[-1][:40]) or "image.jpg"
    local_path = os.path.join(images_dir, f"story_{story_id}_{safe_name}")
    if not os.path.exists(local_path):
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                with open(local_path, "wb") as f:
                    f.write(resp.content)
        except Exception as e:
            raise HTTPException(502, f"Failed: {e}")
    return {"url": f"/images/story_{story_id}_{safe_name}"}


@app.get("/api/stories/{story_id}/generate-image")
async def generate_image(story_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Story not found")

    story = dict(row)
    prompt = await generate_story_image(story_id, story)
    if not prompt:
        raise HTTPException(500, "Prompt generation failed")
    return {"prompt": prompt, "story_id": story_id}


@app.get("/api/stories/{story_id}/generate-ai-image")
async def generate_ai_image(story_id: int, ref_url: str = Query(...)):
    from openai import AsyncOpenAI

    AI_API_KEY = os.getenv("AI_API_KEY", "")
    if not AI_API_KEY:
        raise HTTPException(400, "AI_API_KEY not set")

    AI_MODEL = os.getenv("AI_IMAGE_MODEL", "google/imagen-3")

    # Get story + generate prompt internally
    conn = get_connection()
    row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Story not found")
    story = dict(row)
    prompt = await generate_story_image(story_id, story)
    if not prompt:
        raise HTTPException(500, "Prompt generation failed")

    # Download reference image
    ref_path = os.path.join(images_dir, f"story_{story_id}_ref.jpg")
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            resp = await client.get(ref_url)
            resp.raise_for_status()
            with open(ref_path, "wb") as f:
                f.write(resp.content)
    except Exception as e:
        raise HTTPException(502, f"Failed to download reference image: {e}")

    # Call Mesh API
    client = AsyncOpenAI(api_key=AI_API_KEY, base_url="https://api.meshapi.ai/v1")
    try:
        resp = await client.images.generate(
            model=AI_MODEL,
            prompt=prompt,
            n=1,
            size="1024x1536",
            response_format="url",
        )
    except Exception as e:
        raise HTTPException(502, f"{AI_MODEL} failed: {e}")

    result_url = resp.data[0].url
    out_path = os.path.join(images_dir, f"story_{story_id}_imagen.png")
    raw_path = os.path.join(images_dir, f"story_{story_id}_imagen_raw.json")

    if result_url.startswith("data:"):
        import base64
        b64 = result_url.split(",", 1)[1]
        with open(out_path, "wb") as f:
            f.write(base64.b64decode(b64))
    else:
        try:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                r = await client.get(result_url)
                r.raise_for_status()
                with open(out_path, "wb") as f:
                    f.write(r.content)
        except Exception as e:
            raise HTTPException(502, f"Failed to save result: {e}")

    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump({
            "model": AI_MODEL,
            "prompt": prompt,
            "image_size": "1024x1536",
            "reference_image": ref_url,
            "response": resp.model_dump() if hasattr(resp, "model_dump") else str(resp),
            "result_url": f"/images/story_{story_id}_imagen.png",
        }, f, indent=2, ensure_ascii=False)

    return {
        "url": f"/images/story_{story_id}_imagen.png",
        "raw_json": f"/images/story_{story_id}_imagen_raw.json",
        "story_id": story_id,
    }


@app.get("/api/top5")
async def top5():
    return get_top5_stories()

@app.get("/api/stories")
async def stories(
    sport: str = Query("", description="Filter by sport"),
    limit: int = Query(50, description="Max results"),
):
    return get_all_stories(sport=sport or None, limit=limit)

@app.get("/api/report")
async def report():
    r = get_latest_report()
    if not r:
        raise HTTPException(404, "No report found")
    return r

@app.get("/api/sports")
async def sports():
    return get_sports()

@app.post("/api/refresh")
async def refresh():
    import traceback
    try:
        stories = await run_pipeline()
        return {"status": "ok", "stories_analyzed": len(stories)}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, f"Pipeline failed: {e}\n{traceback.format_exc()}")

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": "connected",
        "timestamp": datetime.now().isoformat(),
    }

# ─── Main ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
