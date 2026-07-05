"""
Sports News Agent -- Fetches, analyzes, and ranks sports news for viral potential.

Flow:
1. Fetch news from RSS feeds + NewsAPI
2. Normalize into uniform story format
3. Send to AI for virality analysis
4. Score and rank stories
5. Save Top 5 to database
"""

import os
import json
import re
import asyncio
import traceback
from datetime import datetime, timezone
from typing import Optional
from dotenv import load_dotenv

import feedparser
import httpx
from openai import AsyncOpenAI
from bs4 import BeautifulSoup

from database import save_story, save_daily_report, get_connection, init_db

load_dotenv()

# --- Configuration -----------------------------------------------

AI_API_KEY = os.getenv("AI_API_KEY", os.getenv("OPENAI_API_KEY", ""))
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.meshapi.ai/v1")
AI_MODEL = os.getenv("AI_MODEL", "openai/gpt-4o-mini")
AI_USE_CACHE = os.getenv("AI_USE_CACHE", "false").lower() == "true"
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")

SPORTS_RSS_FEEDS = {
    "cricket": [
        "https://www.espncricinfo.com/rss/content/story/feeds/0.xml",
    ],
    "football": [
        "http://feeds.bbci.co.uk/sport/football/rss.xml",
    ],
    "tennis": [
        "http://feeds.bbci.co.uk/sport/tennis/rss.xml",
    ],
    "f1": [
        "http://feeds.bbci.co.uk/sport/formula1/rss.xml",
    ],
    "basketball": [
        "http://feeds.bbci.co.uk/sport/basketball/rss.xml",
    ],
    "ufc": [
        "http://feeds.bbci.co.uk/sport/mixed-martial-arts/rss.xml",
    ],
    "general": [
        "http://feeds.bbci.co.uk/sport/rss.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/Sports.xml",
        "https://www.theguardian.com/sport/rss",
    ],
}

NEWSAPI_SPORTS = {
    "cricket": "cricket",
    "football": "soccer",
    "tennis": "tennis",
    "f1": "formula+1",
    "basketball": "basketball",
    "ufc": "ufc",
    "esports": "esports",
}

INSTAGRAM_HANDLE = "lets_c_you"

# --- News Fetcher -------------------------------------------------

async def fetch_rss(url: str, timeout: int = 15) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
    except Exception as e:
        print(f"  [RSS Fail] {url}: {e}")
        return []

    feed = feedparser.parse(resp.text)
    stories = []
    for entry in feed.entries[:10]:
        story = {
            "title": entry.get("title", ""),
            "summary": _clean_html(entry.get("summary", entry.get("description", ""))),
            "source_url": entry.get("link", ""),
            "image_url": _extract_image(entry),
            "published_at": _parse_date(entry.get("published_parsed", entry.get("updated_parsed"))),
            "source_name": url.split("/")[2] if "//" in url else url,
        }
        if story["title"]:
            stories.append(story)
    return stories

async def fetch_newsapi(sport: str, query: str, timeout: int = 10) -> list[dict]:
    if not NEWSAPI_KEY:
        return []
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 10,
        "apiKey": NEWSAPI_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(url, params=params)
            if resp.status_code != 200:
                return []
            data = resp.json()
    except Exception as e:
        print(f"  [NewsAPI Fail] {sport}: {e}")
        return []

    stories = []
    for article in data.get("articles", []):
        story = {
            "title": article.get("title", ""),
            "summary": article.get("description", ""),
            "source_url": article.get("url", ""),
            "image_url": article.get("urlToImage", ""),
            "published_at": article.get("publishedAt", ""),
            "source_name": article.get("source", {}).get("name", "NewsAPI"),
        }
        if story["title"]:
            stories.append(story)
    return stories

async def fetch_all_news() -> list[dict]:
    tasks = []

    for sport, urls in SPORTS_RSS_FEEDS.items():
        for url in urls:
            tasks.append(_fetch_and_tag(sport, "rss", fetch_rss(url)))

    for sport, query in NEWSAPI_SPORTS.items():
        tasks.append(_fetch_and_tag(sport, "newsapi", fetch_newsapi(sport, query)))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    all_stories = []
    seen_urls = set()

    for batch in results:
        if isinstance(batch, Exception):
            continue
        for story in batch:
            url = story.get("source_url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_stories.append(story)

    print(f"  Collected {len(all_stories)} unique stories from {len(tasks)} sources")
    return all_stories

async def _fetch_and_tag(sport: str, source_type: str, coro):
    stories = await coro
    for s in stories:
        s["sport"] = s.get("sport", sport)
        s["source_type"] = source_type
    return stories

# --- Helpers ------------------------------------------------------

def _clean_html(html: str) -> str:
    return BeautifulSoup(html, "html.parser").get_text(separator=" ", strip=True)[:1000]

def _extract_image(entry) -> str:
    for key in ("media_content", "media_thumbnail", "links"):
        vals = entry.get(key, [])
        if vals:
            url = vals[0].get("url", vals[0].get("href", ""))
            if url:
                return url
    if "summary" in entry:
        match = re.search(r'<img[^>]+src=["\']([^"\']+)', entry.summary)
        if match:
            return match.group(1)
    return ""

def _parse_date(struct) -> str:
    if not struct:
        return datetime.now(timezone.utc).isoformat()
    try:
        from time import mktime
        dt = datetime.fromtimestamp(mktime(struct), tz=timezone.utc)
        return dt.isoformat()
    except:
        return datetime.now(timezone.utc).isoformat()

# --- AI Analysis --------------------------------------------------

AI_SYSTEM_PROMPT = """You are a Sports Intelligence Analyst for the Instagram page @lets_c_you.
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
}"""

def _extract_json(text: str) -> dict | None:
    """Extract JSON from AI response, handling markdown fences or extra text."""
    text = text.strip()
    # Try extracting content between ```json and ``` first
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if m:
        text = m.group(1).strip()
    # Try extracting first { ... } block
    m = re.search(r"\{[\s\S]*\}", text)
    if m:
        text = m.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None

def _save_debug_response(text: str, suffix: str = ""):
    path = os.path.join(os.path.dirname(__file__), "..", f"debug_ai_response{suffix}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"  [AI Debug] Saved response to {path}")

async def analyze_stories_with_ai(stories: list[dict]) -> list[dict]:
    if AI_USE_CACHE:
        cache_path = os.path.join(os.path.dirname(__file__), "..", "debug_ai_response_auto.txt")
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                data = _extract_json(f.read())
            if data and "stories" in data:
                print(f"  [AI Cache] Loaded {len(data['stories'])} stories from cache")
                return data["stories"]
        print("  [AI] No cache file found -- hitting API")

    if not AI_API_KEY:
        print("  [AI] No API key -- using heuristic scoring")
        return _heuristic_scoring(stories)

    client = AsyncOpenAI(api_key=AI_API_KEY, base_url=AI_BASE_URL)

    news_text = json.dumps([
        {"title": s["title"], "summary": s.get("summary", "")[:300], "sport": s.get("sport", "")}
        for s in stories[:40]
    ], indent=2)

    models_to_try = [AI_MODEL] if AI_MODEL != "auto" else ["auto", "openai/gpt-4o-mini"]

    for attempt, model in enumerate(models_to_try):
        try:
            resp = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": AI_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze these sports news stories and return the Top 5 most likely to go viral on Instagram:\n\n{news_text}"}
                ],
                temperature=0.3,
                max_tokens=3000,
            )
            raw_text = resp.choices[0].message.content or ""
            _save_debug_response(raw_text, f"_{model.replace('/', '_')}")

            data = _extract_json(raw_text)
            if data and "stories" in data:
                ai_results = data["stories"]
                print(f"  [AI] ({model}) Analyzed {len(stories)} stories, returned {len(ai_results)} recommendations")
                return ai_results

            print(f"  [AI] ({model}) Response was not valid JSON, trying fallback...")

        except Exception as e:
            print(f"  [AI Error] ({model}) {e}")
            traceback.print_exc()

    print("  [AI] All attempts failed -- using heuristic scoring")
    return _heuristic_scoring(stories)

def _heuristic_scoring(stories: list[dict]) -> list[dict]:
    results = []
    for s in stories[:20]:
        title = s.get("title", "")
        summary = s.get("summary", "")
        text = (title + " " + summary).lower()
        score = 50
        boost_keywords = [
            "record", "historic", "break", "win", "champion", "upset", "shock",
            "goal", "century", "hat-trick", "knockout", "transfer", "injury",
            "comeback", "retire", "controversy", "amazing", "incredible",
            "sir", "king", "legend", "greatest", "world", "final",
        ]
        for kw in boost_keywords:
            if kw in text:
                score += 5
        score = min(score, 95)
        results.append({
            "title": title,
            "sport": s.get("sport", ""),
            "virality_score": score,
            "emotional_score": score - 5,
            "engagement_score": score - 10,
            "instagram_score": score - 8 if s.get("image_url") else score - 20,
            "confidence_score": 70,
            "trend_stage": "growing",
            "recommendation": "post_today" if score > 70 else "skip",
            "caption_suggestion": "",
            "hashtags": "",
            "ai_analysis": "Heuristic scoring (no Mesh/OpenAI API key configured)",
        })
    results.sort(key=lambda x: x["virality_score"], reverse=True)
    return results[:5]

# --- Main Pipeline ------------------------------------------------

def compute_opportunity(story: dict) -> float:
    return (
        0.35 * story.get("instagram_score", 0) +
        0.25 * story.get("virality_score", 0) +
        0.20 * story.get("emotional_score", 0) +
        0.20 * story.get("engagement_score", 0)
    )

async def run_pipeline(report_date: str = None):
    if not report_date:
        report_date = datetime.now().strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"  Sports News Agent - {report_date}")
    print(f"{'='*60}")

    # Step 1: Fetch news
    print("\n[1/4] Fetching news from all sources...")
    raw_stories = await fetch_all_news()
    print(f"  -> {len(raw_stories)} stories collected")

    # Step 2: Save raw stories to DB
    print("\n[2/4] Saving raw stories to database...")
    for s in raw_stories:
        s["report_date"] = report_date
        save_story(s)

    # Step 3: AI Analysis
    print("\n[3/4] Analyzing for viral potential...")
    ai_results = await analyze_stories_with_ai(raw_stories)

    # Step 4: Match AI results back to stories, compute opportunity scores
    print("\n[4/4] Computing scores and saving Top 5...")
    enriched = []
    for ai in ai_results:
        match = None
        for s in raw_stories:
            if s["title"] == ai["title"]:
                match = s
                break
        if not match:
            match = next(
                (s for s in raw_stories if ai["title"].lower()[:30] in s["title"].lower()),
                None
            )
        base = match or ai
        story = {
            "title": ai.get("title", base.get("title", "")),
            "summary": base.get("summary", ""),
            "source_name": base.get("source_name", ""),
            "source_url": base.get("source_url", ""),
            "sport": ai.get("sport", base.get("sport", "")),
            "image_url": base.get("image_url", ""),
            "published_at": base.get("published_at", ""),
            "virality_score": ai.get("virality_score", 50),
            "emotional_score": ai.get("emotional_score", 50),
            "engagement_score": ai.get("engagement_score", 50),
            "instagram_score": ai.get("instagram_score", 50),
            "confidence_score": ai.get("confidence_score", 50),
            "trend_stage": ai.get("trend_stage", "emerging"),
            "recommendation": ai.get("recommendation", "skip"),
            "caption_suggestion": ai.get("caption_suggestion", ""),
            "hashtags": ai.get("hashtags", ""),
            "ai_analysis": ai.get("ai_analysis", ""),
            "is_top5": 1,
            "report_date": report_date,
        }
        story["opportunity_score"] = compute_opportunity(story)
        enriched.append(story)

    enriched.sort(key=lambda x: x["opportunity_score"], reverse=True)
    top5 = enriched[:5]

    # Find matching DB records and update scores + top5 flag
    conn = get_connection()
    conn.execute("UPDATE stories SET is_top5 = 0 WHERE report_date = ?", (report_date,))

    for story in top5:
        row = conn.execute(
            "SELECT id FROM stories WHERE title = ? AND report_date = ?",
            (story["title"], report_date)
        ).fetchone()
        if row:
            sid = row["id"]
            conn.execute("""
                UPDATE stories SET
                    virality_score=?, emotional_score=?, engagement_score=?,
                    instagram_score=?, opportunity_score=?, confidence_score=?,
                    trend_stage=?, recommendation=?, caption_suggestion=?,
                    hashtags=?, ai_analysis=?, is_top5=1
                WHERE id=?
            """, (
                story.get("virality_score", 0), story.get("emotional_score", 0),
                story.get("engagement_score", 0), story.get("instagram_score", 0),
                story.get("opportunity_score", 0), story.get("confidence_score", 0),
                story.get("trend_stage", "emerging"), story.get("recommendation", ""),
                story.get("caption_suggestion", ""), story.get("hashtags", ""),
                story.get("ai_analysis", ""), sid
            ))
        else:
            conn.execute("""
                INSERT INTO stories (title, summary, source_name, source_url, sport,
                    image_url, published_at, virality_score, emotional_score,
                    engagement_score, instagram_score, opportunity_score, confidence_score,
                    trend_stage, recommendation, caption_suggestion, hashtags,
                    ai_analysis, is_top5, report_date)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)
            """, (
                story["title"], story.get("summary", ""), story.get("source_name", ""),
                story.get("source_url", ""), story.get("sport", ""),
                story.get("image_url", ""), story.get("published_at", ""),
                story.get("virality_score", 0), story.get("emotional_score", 0),
                story.get("engagement_score", 0), story.get("instagram_score", 0),
                story.get("opportunity_score", 0), story.get("confidence_score", 0),
                story.get("trend_stage", "emerging"), story.get("recommendation", ""),
                story.get("caption_suggestion", ""), story.get("hashtags", ""),
                story.get("ai_analysis", ""), report_date
            ))
    conn.commit()
    conn.close()

    # Save daily report
    report_summary = f"Top 5 stories for {report_date}"
    report_json = json.dumps([{
        "rank": i+1,
        "title": s["title"],
        "sport": s["sport"],
        "opportunity_score": round(s["opportunity_score"], 1),
        "recommendation": s["recommendation"],
        "virality": s["virality_score"],
        "emotional": s["emotional_score"],
        "instagram": s["instagram_score"],
        "caption_suggestion": s["caption_suggestion"],
    } for i, s in enumerate(top5)], indent=2)
    save_daily_report(report_date, report_summary, report_json)

    print(f"\n{'='*60}")
    print(f"  [OK] Top 5 Stories for {report_date}")
    print(f"{'='*60}")
    for i, s in enumerate(top5):
        print(f"  #{i+1} [{s['sport']}] {s['title'][:80]}")
        print(f"      Score: {s['opportunity_score']:.0f} | {s['recommendation']}")
        print()

    return top5
