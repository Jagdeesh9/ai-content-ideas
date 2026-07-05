import sqlite3
import os
from datetime import datetime

DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./sports_agent.db").replace("sqlite:///", "")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_connection()
    conn.executescript("""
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
    """)
    conn.commit()
    conn.close()

def save_story(story: dict) -> int:
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM stories WHERE title = ? AND published_at = ?",
        (story["title"], story.get("published_at", ""))
    ).fetchone()
    if existing:
        conn.close()
        return existing["id"]
    cur = conn.execute("""
        INSERT INTO stories (title, summary, source_name, source_url, sport, tournament,
                             teams, players, image_url, video_url, published_at,
                             trend_stage, virality_score, emotional_score, engagement_score,
                             instagram_score, opportunity_score, confidence_score,
                             ai_analysis, recommendation, caption_suggestion, hashtags,
                             is_top5, report_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        story["title"], story.get("summary", ""), story.get("source_name", ""),
        story.get("source_url", ""), story.get("sport", ""), story.get("tournament", ""),
        story.get("teams", ""), story.get("players", ""), story.get("image_url", ""),
        story.get("video_url", ""), story.get("published_at", ""),
        story.get("trend_stage", "emerging"), story.get("virality_score", 0),
        story.get("emotional_score", 0), story.get("engagement_score", 0),
        story.get("instagram_score", 0), story.get("opportunity_score", 0),
        story.get("confidence_score", 0), story.get("ai_analysis", ""),
        story.get("recommendation", ""), story.get("caption_suggestion", ""),
        story.get("hashtags", ""), story.get("is_top5", 0),
        story.get("report_date", datetime.now().strftime("%Y-%m-%d"))
    ))
    conn.commit()
    conn.close()
    return cur.lastrowid

def update_story_scores(story_id: int, scores: dict):
    conn = get_connection()
    conn.execute("""
        UPDATE stories SET
            virality_score = ?, emotional_score = ?, engagement_score = ?,
            instagram_score = ?, opportunity_score = ?, confidence_score = ?,
            trend_stage = ?, recommendation = ?, caption_suggestion = ?,
            hashtags = ?, ai_analysis = ?, is_top5 = ?
        WHERE id = ?
    """, (
        scores.get("virality_score", 0), scores.get("emotional_score", 0),
        scores.get("engagement_score", 0), scores.get("instagram_score", 0),
        scores.get("opportunity_score", 0), scores.get("confidence_score", 0),
        scores.get("trend_stage", "emerging"), scores.get("recommendation", ""),
        scores.get("caption_suggestion", ""), scores.get("hashtags", ""),
        scores.get("ai_analysis", ""), scores.get("is_top5", 0),
        story_id
    ))
    conn.commit()
    conn.close()

def save_daily_report(report_date: str, summary: str, raw_json: str):
    conn = get_connection()
    conn.execute("""
        INSERT OR REPLACE INTO daily_reports (report_date, summary, raw_json)
        VALUES (?, ?, ?)
    """, (report_date, summary, raw_json))
    conn.commit()
    conn.close()

def get_top5_stories(report_date: str = None):
    conn = get_connection()
    if not report_date:
        report_date = datetime.now().strftime("%Y-%m-%d")
    rows = conn.execute("""
        SELECT * FROM stories
        WHERE is_top5 = 1 AND report_date = ?
        ORDER BY opportunity_score DESC
        LIMIT 5
    """, (report_date,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_all_stories(report_date: str = None, sport: str = None, limit: int = 50):
    conn = get_connection()
    if not report_date:
        report_date = datetime.now().strftime("%Y-%m-%d")
    query = "SELECT * FROM stories WHERE report_date = ?"
    params = [report_date]
    if sport:
        query += " AND sport = ?"
        params.append(sport)
    query += " ORDER BY opportunity_score DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_latest_report():
    conn = get_connection()
    row = conn.execute("SELECT * FROM daily_reports ORDER BY report_date DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else None

def get_sports():
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT sport FROM stories WHERE sport != '' ORDER BY sport").fetchall()
    conn.close()
    return [r["sport"] for r in rows]
