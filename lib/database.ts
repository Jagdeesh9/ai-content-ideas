import Database from 'better-sqlite3';
import path from 'path';

const DB_PATH = process.env.DATABASE_URL?.replace('sqlite:///', '') || './sports_agent.db';

let _db: Database.Database | null = null;

export function getDb(): Database.Database {
  if (_db) return _db;
  const dbPath = path.resolve(DB_PATH);
  _db = new Database(dbPath);
  _db.pragma('journal_mode = WAL');
  _db.pragma('foreign_keys = ON');
  initDb(_db);
  return _db;
}

function initDb(db: Database.Database) {
  db.exec(`
    CREATE TABLE IF NOT EXISTS stories (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      summary TEXT,
      source_name TEXT,
      source_url TEXT,
      sport TEXT,
      tournament TEXT,
      teams TEXT,
      players TEXT,
      image_url TEXT,
      video_url TEXT,
      published_at TEXT,
      collected_at TEXT DEFAULT (datetime('now')),
      trend_stage TEXT DEFAULT 'emerging',
      virality_score REAL DEFAULT 0,
      emotional_score REAL DEFAULT 0,
      engagement_score REAL DEFAULT 0,
      instagram_score REAL DEFAULT 0,
      opportunity_score REAL DEFAULT 0,
      confidence_score REAL DEFAULT 0,
      ai_analysis TEXT,
      recommendation TEXT,
      caption_suggestion TEXT,
      hashtags TEXT,
      is_top5 INTEGER DEFAULT 0,
      report_date TEXT
    );

    CREATE TABLE IF NOT EXISTS daily_reports (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      report_date TEXT UNIQUE NOT NULL,
      generated_at TEXT DEFAULT (datetime('now')),
      summary TEXT,
      raw_json TEXT
    );

    CREATE TABLE IF NOT EXISTS sources (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      url TEXT,
      type TEXT DEFAULT 'rss',
      sport TEXT,
      is_active INTEGER DEFAULT 1,
      last_fetched TEXT,
      created_at TEXT DEFAULT (datetime('now'))
    );

    CREATE INDEX IF NOT EXISTS idx_stories_report ON stories(report_date);
    CREATE INDEX IF NOT EXISTS idx_stories_top5 ON stories(is_top5, report_date);
    CREATE INDEX IF NOT EXISTS idx_stories_sport ON stories(sport);
    CREATE INDEX IF NOT EXISTS idx_stories_score ON stories(opportunity_score DESC);
  `);
}

export interface Story {
  id?: number;
  title: string;
  summary?: string;
  source_name?: string;
  source_url?: string;
  sport?: string;
  tournament?: string;
  teams?: string;
  players?: string;
  image_url?: string;
  video_url?: string;
  published_at?: string;
  collected_at?: string;
  trend_stage?: string;
  virality_score?: number;
  emotional_score?: number;
  engagement_score?: number;
  instagram_score?: number;
  opportunity_score?: number;
  confidence_score?: number;
  ai_analysis?: string;
  recommendation?: string;
  caption_suggestion?: string;
  hashtags?: string;
  is_top5?: number;
  report_date?: string;
}

export function saveStory(story: Record<string, unknown>): number {
  const db = getDb();
  const existing = db.prepare(
    'SELECT id FROM stories WHERE title = ? AND published_at = ?'
  ).get(story.title, story.published_at || '') as { id: number } | undefined;
  if (existing) return existing.id;

  const stmt = db.prepare(`
    INSERT INTO stories (title, summary, source_name, source_url, sport, tournament,
                         teams, players, image_url, video_url, published_at,
                         trend_stage, virality_score, emotional_score, engagement_score,
                         instagram_score, opportunity_score, confidence_score,
                         ai_analysis, recommendation, caption_suggestion, hashtags,
                         is_top5, report_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);

  const now = new Date().toISOString().split('T')[0];
  const result = stmt.run(
    story.title,
    story.summary || '',
    story.source_name || '',
    story.source_url || '',
    story.sport || '',
    story.tournament || '',
    story.teams || '',
    story.players || '',
    story.image_url || '',
    story.video_url || '',
    story.published_at || '',
    story.trend_stage || 'emerging',
    story.virality_score || 0,
    story.emotional_score || 0,
    story.engagement_score || 0,
    story.instagram_score || 0,
    story.opportunity_score || 0,
    story.confidence_score || 0,
    story.ai_analysis || '',
    story.recommendation || '',
    story.caption_suggestion || '',
    story.hashtags || '',
    story.is_top5 || 0,
    story.report_date || now,
  );

  return Number(result.lastInsertRowid);
}

export function updateStoryScores(storyId: number, scores: Record<string, unknown>) {
  const db = getDb();
  db.prepare(`
    UPDATE stories SET
      virality_score = ?, emotional_score = ?, engagement_score = ?,
      instagram_score = ?, opportunity_score = ?, confidence_score = ?,
      trend_stage = ?, recommendation = ?, caption_suggestion = ?,
      hashtags = ?, ai_analysis = ?, is_top5 = ?
    WHERE id = ?
  `).run(
    scores.virality_score || 0,
    scores.emotional_score || 0,
    scores.engagement_score || 0,
    scores.instagram_score || 0,
    scores.opportunity_score || 0,
    scores.confidence_score || 0,
    scores.trend_stage || 'emerging',
    scores.recommendation || '',
    scores.caption_suggestion || '',
    scores.hashtags || '',
    scores.is_top5 || 0,
    storyId,
  );
}

export function saveDailyReport(reportDate: string, summary: string, rawJson: string) {
  const db = getDb();
  db.prepare(`
    INSERT OR REPLACE INTO daily_reports (report_date, summary, raw_json)
    VALUES (?, ?, ?)
  `).run(reportDate, summary, rawJson);
}

export function getTop5Stories(reportDate?: string): Story[] {
  const db = getDb();
  const date = reportDate || new Date().toISOString().split('T')[0];
  const rows = db.prepare(`
    SELECT * FROM stories
    WHERE is_top5 = 1 AND report_date = ?
    ORDER BY opportunity_score DESC
    LIMIT 5
  `).all(date) as Story[];
  return rows;
}

export function getAllStories(reportDate?: string, sport?: string, limit = 50): Story[] {
  const db = getDb();
  const date = reportDate || new Date().toISOString().split('T')[0];
  let query = 'SELECT * FROM stories WHERE report_date = ?';
  const params: unknown[] = [date];
  if (sport) {
    query += ' AND sport = ?';
    params.push(sport);
  }
  query += ' ORDER BY opportunity_score DESC LIMIT ?';
  params.push(limit);
  const rows = db.prepare(query).all(...params) as Story[];
  return rows;
}

export function getLatestReport() {
  const db = getDb();
  const row = db.prepare('SELECT * FROM daily_reports ORDER BY report_date DESC LIMIT 1').get() as Record<string, unknown> | undefined;
  return row || null;
}

export function getSports(): string[] {
  const db = getDb();
  const rows = db.prepare("SELECT DISTINCT sport FROM stories WHERE sport != '' ORDER BY sport").all() as { sport: string }[];
  return rows.map(r => r.sport);
}
