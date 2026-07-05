import OpenAI from 'openai';
import * as cheerio from 'cheerio';

const AI_API_KEY = process.env.AI_API_KEY || process.env.OPENAI_API_KEY || '';
const AI_BASE_URL = process.env.AI_BASE_URL || 'https://api.meshapi.ai/v1';
const AI_MODEL = process.env.AI_MODEL || 'openai/gpt-4o-mini';
const AI_USE_CACHE = process.env.AI_USE_CACHE === 'true';
const NEWSAPI_KEY = process.env.NEWSAPI_KEY || '';

const SPORTS_RSS_FEEDS: Record<string, string[]> = {
  cricket: ['https://www.espncricinfo.com/rss/content/story/feeds/0.xml'],
  football: ['http://feeds.bbci.co.uk/sport/football/rss.xml'],
  tennis: ['http://feeds.bbci.co.uk/sport/tennis/rss.xml'],
  f1: ['http://feeds.bbci.co.uk/sport/formula1/rss.xml'],
  basketball: ['http://feeds.bbci.co.uk/sport/basketball/rss.xml'],
  ufc: ['http://feeds.bbci.co.uk/sport/mixed-martial-arts/rss.xml'],
  general: [
    'http://feeds.bbci.co.uk/sport/rss.xml',
    'https://rss.nytimes.com/services/xml/rss/nyt/Sports.xml',
    'https://www.theguardian.com/sport/rss',
  ],
};

const NEWSAPI_SPORTS: Record<string, string> = {
  cricket: 'cricket',
  football: 'soccer',
  tennis: 'tennis',
  f1: 'formula+1',
  basketball: 'basketball',
  ufc: 'ufc',
  esports: 'esports',
};

interface RawStory {
  title: string;
  summary: string;
  source_url: string;
  image_url: string;
  published_at: string;
  source_name: string;
  sport?: string;
  source_type?: string;
}

interface AiResult {
  title: string;
  sport: string;
  virality_score: number;
  emotional_score: number;
  engagement_score: number;
  instagram_score: number;
  confidence_score: number;
  trend_stage: string;
  recommendation: string;
  caption_suggestion: string;
  hashtags: string;
  ai_analysis: string;
}

// ─── RSS Fetcher ──────────────────────────────────────────────────

async function fetchRss(url: string): Promise<RawStory[]> {
  try {
    const resp = await fetch(url, {
      headers: { 'User-Agent': 'Mozilla/5.0' },
      signal: AbortSignal.timeout(15000),
    });
    if (!resp.ok) return [];
    const xml = await resp.text();
    return parseRssXml(xml, url);
  } catch (e) {
    console.log(`  [RSS Fail] ${url}: ${e}`);
    return [];
  }
}

function parseRssXml(xml: string, sourceUrl: string): RawStory[] {
  const $ = cheerio.load(xml, { xmlMode: true });
  const stories: RawStory[] = [];

  $('item').each((_, el) => {
    const $el = $(el);
    const title = $el.find('title').text().trim();
    if (!title) return;

    const summary = cleanHtml($el.find('description').text().trim());

    const mediaContent = $el.find('media\\:content, content').first().attr('url') || '';
    const mediaThumbnail = $el.find('media\\:thumbnail').first().attr('url') || '';
    const enclosureUrl = $el.find('enclosure').attr('url') || '';
    const imageUrl = mediaContent || mediaThumbnail || enclosureUrl;

    const pubDateStr = $el.find('pubDate').text().trim();
    const publishedAt = pubDateStr ? new Date(pubDateStr).toISOString() : new Date().toISOString();
    const sourceName = extractDomain(sourceUrl);

    stories.push({
      title,
      summary,
      source_url: $el.find('link').text().trim(),
      image_url: imageUrl,
      published_at: publishedAt,
      source_name: sourceName,
    });
  });

  return stories;
}

function extractDomain(url: string): string {
  try {
    const u = new URL(url);
    return u.hostname;
  } catch {
    return url;
  }
}

// ─── Helpers ──────────────────────────────────────────────────────

function cleanHtml(html: string): string {
  const $ = cheerio.load(html);
  return $.text().replace(/\s+/g, ' ').trim().slice(0, 1000);
}

// ─── NewsAPI Fetcher ─────────────────────────────────────────────

async function fetchNewsapi(sport: string, query: string): Promise<RawStory[]> {
  if (!NEWSAPI_KEY) return [];
  const url = `https://newsapi.org/v2/everything?q=${encodeURIComponent(query)}&language=en&sortBy=publishedAt&pageSize=10&apiKey=${NEWSAPI_KEY}`;
  try {
    const resp = await fetch(url, { signal: AbortSignal.timeout(10000) });
    if (!resp.ok) return [];
    const data = await resp.json() as { articles?: Array<Record<string, unknown>> };
    return (data.articles || []).map((article: Record<string, unknown>) => ({
      title: String(article.title || ''),
      summary: String(article.description || ''),
      source_url: String(article.url || ''),
      image_url: String((article as Record<string, unknown>).urlToImage || ''),
      published_at: String(article.publishedAt || ''),
      source_name: String((article.source as Record<string, { name?: string }> | undefined)?.name || 'NewsAPI'),
    })).filter(s => s.title);
  } catch (e) {
    console.log(`  [NewsAPI Fail] ${sport}: ${e}`);
    return [];
  }
}

// ─── Fetch All ───────────────────────────────────────────────────

async function fetchAllNews(): Promise<RawStory[]> {
  const tasks: Promise<RawStory[]>[] = [];

  for (const [sport, urls] of Object.entries(SPORTS_RSS_FEEDS)) {
    for (const url of urls) {
      tasks.push(
        fetchRss(url).then(stories =>
          stories.map(s => ({ ...s, sport, source_type: 'rss' }))
        )
      );
    }
  }

  for (const [sport, query] of Object.entries(NEWSAPI_SPORTS)) {
    tasks.push(
      fetchNewsapi(sport, query).then(stories =>
        stories.map(s => ({ ...s, sport, source_type: 'newsapi' }))
      )
    );
  }

  const results = await Promise.allSettled(tasks);
  const allStories: RawStory[] = [];
  const seenUrls = new Set<string>();

  for (const result of results) {
    if (result.status !== 'fulfilled') continue;
    for (const story of result.value) {
      if (story.source_url && !seenUrls.has(story.source_url)) {
        seenUrls.add(story.source_url);
        allStories.push(story);
      }
    }
  }

  console.log(`  Collected ${allStories.length} unique stories from ${tasks.length} sources`);
  return allStories;
}

// ─── AI Analysis ─────────────────────────────────────────────────

const AI_SYSTEM_PROMPT = `You are a Sports Intelligence Analyst for the Instagram page @lets_c_you.
Your job is to analyze sports news stories and identify the Top 5 that have the highest probability of going viral on Instagram.

Scoring criteria (each 0-100):
- virality_score: Will this spread rapidly? (shareability, controversy, wow factor)
- emotional_score: Does this evoke strong emotions? (joy, anger, inspiration, shock)
- engagement_score: Will people comment, tag friends, poll?
- instagram_score: Is this format-friendly for Instagram? (visual potential, Reel potential)
- confidence_score: How confident are we this story is real/verified?

Also provide:
- trend_stage: emerging | growing | viral | peak | declining
- recommendation: post_immediately | post_within_3_hours | post_today | skip
- caption_suggestion: A short, punchy caption for Instagram
- hashtags: Comma-separated hashtag suggestions (5-8 tags)
- ai_analysis: 2-3 sentence analysis of why this will perform well

Return ONLY valid JSON. No markdown, no code fences, no explanation.
The JSON must have this exact structure:
{
  "stories": [
    {
      "title": "original headline",
      "sport": "cricket|football|...",
      "virality_score": 85,
      "emotional_score": 80,
      "engagement_score": 75,
      "instagram_score": 90,
      "confidence_score": 88,
      "trend_stage": "viral",
      "recommendation": "post_immediately",
      "caption_suggestion": "Short punchy caption here",
      "hashtags": "#tag1, #tag2, #tag3, #tag4, #tag5",
      "ai_analysis": "Why this story will perform well on Instagram..."
    }
  ]
}`;

interface AiResponse {
  stories: AiResult[];
}

function extractJson(text: string): AiResponse | null {
  text = text.trim();
  const fenceMatch = text.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (fenceMatch) text = fenceMatch[1].trim();
  const braceMatch = text.match(/\{[\s\S]*\}/);
  if (braceMatch) text = braceMatch[0];
  try {
    return JSON.parse(text) as AiResponse;
  } catch {
    return null;
  }
}

function heuristicScoring(stories: RawStory[]): AiResult[] {
  const boostKeywords = [
    'record', 'historic', 'break', 'win', 'champion', 'upset', 'shock',
    'goal', 'century', 'hat-trick', 'knockout', 'transfer', 'injury',
    'comeback', 'retire', 'controversy', 'amazing', 'incredible',
    'sir', 'king', 'legend', 'greatest', 'world', 'final',
  ];

  const results = stories.slice(0, 20).map(s => {
    const text = `${s.title} ${s.summary}`.toLowerCase();
    let score = 50;
    for (const kw of boostKeywords) {
      if (text.includes(kw)) score += 5;
    }
    score = Math.min(score, 95);

    return {
      title: s.title,
      sport: s.sport || '',
      virality_score: score,
      emotional_score: score - 5,
      engagement_score: score - 10,
      instagram_score: s.image_url ? score - 8 : score - 20,
      confidence_score: 70,
      trend_stage: 'growing' as const,
      recommendation: score > 70 ? ('post_today' as const) : ('skip' as const),
      caption_suggestion: '',
      hashtags: '',
      ai_analysis: 'Heuristic scoring (no Mesh/OpenAI API key configured)',
    };
  });

  results.sort((a, b) => b.virality_score - a.virality_score);
  return results.slice(0, 5);
}

async function analyzeStoriesWithAi(stories: RawStory[]): Promise<AiResult[]> {
  if (!AI_API_KEY) {
    console.log('  [AI] No API key -- using heuristic scoring');
    return heuristicScoring(stories);
  }

  const client = new OpenAI({
    apiKey: AI_API_KEY,
    baseURL: AI_BASE_URL,
  });

  const newsText = JSON.stringify(
    stories.slice(0, 40).map(s => ({
      title: s.title,
      summary: (s.summary || '').slice(0, 300),
      sport: s.sport || '',
    })),
    null,
    2,
  );

  const modelsToTry = AI_MODEL !== 'auto' ? [AI_MODEL] : ['auto', 'openai/gpt-4o-mini'];

  for (const model of modelsToTry) {
    try {
      const resp = await client.chat.completions.create({
        model,
        messages: [
          { role: 'system', content: AI_SYSTEM_PROMPT },
          { role: 'user', content: `Analyze these sports news stories and return the Top 5 most likely to go viral on Instagram:\n\n${newsText}` },
        ],
        temperature: 0.3,
        max_tokens: 3000,
      });

      const rawText = resp.choices[0]?.message?.content || '';
      // Save debug
      try {
        const fs = await import('fs');
        fs.writeFileSync(`debug_ai_response_${model.replace('/', '_')}.txt`, rawText, 'utf-8');
      } catch { /* ignore */ }

      const data = extractJson(rawText);
      if (data?.stories) {
        console.log(`  [AI] (${model}) Analyzed ${stories.length} stories, returned ${data.stories.length} recommendations`);
        return data.stories;
      }

      console.log(`  [AI] (${model}) Response was not valid JSON, trying fallback...`);
    } catch (e) {
      console.log(`  [AI Error] (${model}) ${e}`);
    }
  }

  console.log('  [AI] All attempts failed -- using heuristic scoring');
  return heuristicScoring(stories);
}

// ─── Main Pipeline ───────────────────────────────────────────────

function computeOpportunity(story: Record<string, unknown>): number {
  return (
    0.35 * Number(story.instagram_score || 0) +
    0.25 * Number(story.virality_score || 0) +
    0.20 * Number(story.emotional_score || 0) +
    0.20 * Number(story.engagement_score || 0)
  );
}

export interface EnrichedStory extends Record<string, unknown> {
  title: string;
  summary: string;
  source_name: string;
  source_url: string;
  sport: string;
  image_url: string;
  published_at: string;
  virality_score: number;
  emotional_score: number;
  engagement_score: number;
  instagram_score: number;
  confidence_score: number;
  trend_stage: string;
  recommendation: string;
  caption_suggestion: string;
  hashtags: string;
  ai_analysis: string;
  opportunity_score: number;
}

export async function runPipeline(reportDate?: string): Promise<EnrichedStory[]> {
  const date = reportDate || new Date().toISOString().split('T')[0];

  console.log(`\n${'='.repeat(60)}`);
  console.log(`  Sports News Agent - ${date}`);
  console.log(`${'='.repeat(60)}`);

  console.log('\n[1/4] Fetching news from all sources...');
  const rawStories = await fetchAllNews();
  console.log(`  -> ${rawStories.length} stories collected`);

  const { saveStory, saveDailyReport, getDb } = await import('./database');

  console.log('\n[2/4] Saving raw stories to database...');
  for (const s of rawStories) {
    saveStory({ ...s, report_date: date });
  }

  console.log('\n[3/4] Analyzing for viral potential...');
  const aiResults = await analyzeStoriesWithAi(rawStories);

  console.log('\n[4/4] Computing scores and saving Top 5...');
  const enriched: EnrichedStory[] = [];

  for (const ai of aiResults) {
    let match = rawStories.find(s => s.title === ai.title);
    if (!match) {
      match = rawStories.find(s => ai.title.toLowerCase().slice(0, 30) === s.title.toLowerCase().slice(0, 30));
    }
    const base: Record<string, unknown> = (match as unknown as Record<string, unknown>) || (ai as unknown as Record<string, unknown>);

    const story: EnrichedStory = {
      title: (ai.title || base.title || '') as string,
      summary: (base.summary || '') as string,
      source_name: (base.source_name || '') as string,
      source_url: (base.source_url || '') as string,
      sport: (ai.sport || base.sport || '') as string,
      image_url: (base.image_url || '') as string,
      published_at: (base.published_at || '') as string,
      virality_score: ai.virality_score || 50,
      emotional_score: ai.emotional_score || 50,
      engagement_score: ai.engagement_score || 50,
      instagram_score: ai.instagram_score || 50,
      confidence_score: ai.confidence_score || 50,
      trend_stage: ai.trend_stage || 'emerging',
      recommendation: ai.recommendation || 'skip',
      caption_suggestion: ai.caption_suggestion || '',
      hashtags: ai.hashtags || '',
      ai_analysis: ai.ai_analysis || '',
      opportunity_score: 0,
      is_top5: 1,
      report_date: date,
    };
    story.opportunity_score = computeOpportunity(story);
    enriched.push(story);
  }

  enriched.sort((a, b) => b.opportunity_score - a.opportunity_score);
  const top5 = enriched.slice(0, 5);

  const db = getDb();
  db.prepare('UPDATE stories SET is_top5 = 0 WHERE report_date = ?').run(date);

  const upsertStmt = db.prepare(`
    UPDATE stories SET
      virality_score=?, emotional_score=?, engagement_score=?,
      instagram_score=?, opportunity_score=?, confidence_score=?,
      trend_stage=?, recommendation=?, caption_suggestion=?,
      hashtags=?, ai_analysis=?, is_top5=1
    WHERE title = ? AND report_date = ?
  `);

  const insertStmt = db.prepare(`
    INSERT INTO stories (title, summary, source_name, source_url, sport,
      image_url, published_at, virality_score, emotional_score,
      engagement_score, instagram_score, opportunity_score, confidence_score,
      trend_stage, recommendation, caption_suggestion, hashtags,
      ai_analysis, is_top5, report_date)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)
  `);

  const tx = db.transaction(() => {
    for (const story of top5) {
      const existing = db.prepare('SELECT id FROM stories WHERE title = ? AND report_date = ?').get(story.title, date) as { id: number } | undefined;
      if (existing) {
        upsertStmt.run(
          story.virality_score, story.emotional_score, story.engagement_score,
          story.instagram_score, story.opportunity_score, story.confidence_score,
          story.trend_stage, story.recommendation, story.caption_suggestion,
          story.hashtags, story.ai_analysis,
          story.title, date,
        );
      } else {
        insertStmt.run(
          story.title, story.summary, story.source_name, story.source_url, story.sport,
          story.image_url, story.published_at,
          story.virality_score, story.emotional_score, story.engagement_score,
          story.instagram_score, story.opportunity_score, story.confidence_score,
          story.trend_stage, story.recommendation, story.caption_suggestion,
          story.hashtags, story.ai_analysis, date,
        );
      }
    }
  });
  tx();

  const reportSummary = `Top 5 stories for ${date}`;
  const reportJson = JSON.stringify(top5.map((s, i) => ({
    rank: i + 1,
    title: s.title,
    sport: s.sport,
    opportunity_score: Math.round(s.opportunity_score * 10) / 10,
    recommendation: s.recommendation,
    virality: s.virality_score,
    emotional: s.emotional_score,
    instagram: s.instagram_score,
    caption_suggestion: s.caption_suggestion,
  })), null, 2);

  saveDailyReport(date, reportSummary, reportJson);

  console.log(`\n${'='.repeat(60)}`);
  console.log(`  [OK] Top 5 Stories for ${date}`);
  console.log(`${'='.repeat(60)}`);
  for (let i = 0; i < top5.length; i++) {
    console.log(`  #${i + 1} [${top5[i].sport}] ${top5[i].title.slice(0, 80)}`);
    console.log(`      Score: ${Math.round(top5[i].opportunity_score)} | ${top5[i].recommendation}\n`);
  }

  return top5;
}
