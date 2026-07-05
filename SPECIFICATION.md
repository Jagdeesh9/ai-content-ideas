# AI Sports Intelligence Agent — Complete Engineering Specification

**Version:** 1.0  
**Target Account:** @lets_c_you  
**Last Updated:** July 2026

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Core Philosophy](#2-core-philosophy)
3. [Multi-Agent Architecture](#3-multi-agent-architecture)
4. [Data Sources](#4-data-sources)
5. [Data Pipeline](#5-data-pipeline)
6. [Trend Detection Engine](#6-trend-detection-engine)
7. [Virality Prediction Engine](#7-virality-prediction-engine)
8. [Scoring Engine](#8-scoring-engine)
9. [Content Recommendation Engine](#9-content-recommendation-engine)
10. [Dashboard](#10-dashboard)
11. [Database Schema](#11-database-schema)
12. [Technology Stack](#12-technology-stack)
13. [API Specifications](#13-api-specifications)
14. [Implementation Roadmap](#14-implementation-roadmap)
15. [Cost Estimates](#15-cost-estimates)
16. [Risk Analysis](#16-risk-analysis)
17. [Scalability Strategy](#17-scalability-strategy)
18. [Monitoring & Observability](#18-monitoring--observability)
19. [Evaluation Metrics](#19-evaluation-metrics)
20. [Future Features](#20-future-features)

---

## 1. System Overview

### 1.1 Purpose

The AI Sports Intelligence Agent is a multi-agent research system that continuously monitors global sports data across 50+ sources, detects emerging stories, predicts virality potential on Instagram, and produces daily ranked recommendations for the @lets_c_you Instagram page.

### 1.2 Core Capabilities

- **Continuous Data Collection:** 24/7 monitoring of 50+ structured and unstructured data sources
- **Multi-Agent Orchestration:** 25+ specialized AI agents collaborating in real-time
- **Real-Time Trend Detection:** Identify emerging, growing, viral, peak, and declining stories
- **Cross-Platform Correlation:** Correlate signals across Instagram, X, Reddit, YouTube, Google Trends, and news
- **Virality Prediction:** ML-based model predicting Instagram performance with confidence scores
- **Automated Daily Reports:** Top 5 story recommendations with full evidence packages every morning
- **Memory System:** Persistent knowledge graph of stories, teams, players, tournaments, and performance feedback

### 1.3 System Constraints

- **Never hallucinate:** Every insight must cite verifiable sources
- **Not a content generator:** Analysis and recommendation engine only
- **English language** (primary), expandable to Hindi, Spanish, Arabic
- **Instagram-first** recommendation engine, with exportable formats for Threads, Facebook, YouTube Shorts, TikTok

---

## 2. Core Philosophy

### 2.1 Design Principles

1. **Evidence-First:** Every recommendation is backed by traceable source citations
2. **Emotion-Driven:** Prioritize stories with high emotional resonance (joy, anger, surprise, inspiration, tragedy)
3. **Cross-Platform Signal:** A story trending on 3+ platforms simultaneously scores higher
4. **Momentum-Aware:** Detect velocity of engagement, not just volume
5. **Competition-Aware:** Avoid saturated stories; find underserved angles
6. **Feedback Loop:** Learn from actual Instagram performance to improve predictions
7. **Cost-Efficient:** Optimize API calls; cache aggressively; batch LLM requests
8. **Privacy-First:** No storage of PII; anonymous engagement metrics only

### 2.2 Decision Matrix: What Makes a Story Instagram-Worthy

| Criterion | Weight | Why |
|---|---|---|
| Visual Potential | 0.20 | Instagram is visual-first; video/highlight availability is critical |
| Emotional Hook | 0.18 | Joy, anger, inspiration, shock drive shares |
| Shareability | 0.17 | Will users reshare to their stories? |
| Recency | 0.12 | Instagram rewards freshness in algorithm |
| Audience Fit | 0.10 | Relevance to @lets_c_you's young global fan base |
| Narrative Depth | 0.08 | Can we tell a story beyond the headline? |
| Underserved Angle | 0.07 | Low competition from other creators |
| Platform Momentum | 0.05 | Currently trending on X/Reddit/YouTube |
| Evergreen Value | 0.03 | Will this story have replay value? |

---

## 3. Multi-Agent Architecture

### 3.1 Agent Overview

The system uses 25+ specialized agents organized hierarchically. Each agent has:
- Single responsibility
- Defined input/output schema
- Retry logic (3 attempts with exponential backoff)
- Circuit breaker pattern (5 consecutive failures → 5-minute cooldown)
- Telemetry emission (trace_id, duration, success/failure, tokens used)

### 3.2 Agent Catalog

#### 3.2.1 Orchestration Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Planner Agent** | Decomposes daily objective into tasks for subordinate agents | System prompt + date + context window | Task queue of sub-agent instructions | Falls back to previous day's plan |
| **Report Generator** | Compiles all agent outputs into final daily report | All agent outputs aggregated | Structured markdown report with scores, evidence, recommendations | Sends partial report with warnings |
| **Notification Agent** | Pushes reports to configured channels | Report object | Slack/Telegram/Email/Webhook | Queues for retry; logs failure |

#### 3.2.2 Data Collection Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Sports News Agent** | Monitors 30+ news sources for sports articles | List of sources + last seen timestamps | Normalized news articles with metadata | Skips failed source; retries in next cycle |
| **Cricket Agent** | Specialized cricket news collector | ICC, BCCI, Cricbuzz, ESPN Cricinfo feeds | Cricket-specific event objects | Falls back to general sports agent |
| **Football Agent** | Specialized football news collector | FIFA, UEFA, Premier League, La Liga, Bundesliga, Serie A feeds | Football-specific event objects | Falls back to general sports agent |
| **Esports Agent** | Esports tournament & match monitoring | HLTV, Liquipedia, ESL, Twitch events | Esports event objects | Skips if API rate limited; retries later |
| **Tournament Agent** | Detects active tournaments and their schedules | Calendar + news + official sources | Active tournament objects with stages | Uses cached schedule if source unavailable |
| **Match Analysis Agent** | Extracts match results, stats, key moments | Live scores + commentary + official stats | Match summary with key events | Falls back to basic scoreline |

#### 3.2.3 Source Verification Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Breaking News Agent** | Detects breaking/urgent sports stories | Rapid-fire news + social signals | Breaking news alert with urgency level | Threshold-based (only fire if 2+ sources agree) |
| **Official Source Agent** | Verifies stories against official league/team sources | News + claimed official sources | Verification status (confirmed/rumor/unverified) | Marks as unverified if official source unreachable |
| **Journalist Verification Agent** | Cross-references with verified journalists' social feeds | X/Twitter accounts of known journalists | Quoted statements with attribution | Skips unverified accounts |
| **Fact Checker** | Validates claims against multiple sources | Story with claims | Fact-check status + contradictions found | Defaults to "unverified" |

#### 3.2.4 Social & Trend Monitoring Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Community Monitoring Agent** | Monitors Reddit, Discord, Telegram for discussions | Subreddits, channels, keywords  | Community discussion threads with metrics | Rate-limit aware; queues remaining fetches |
| **Instagram Trend Agent** | Scrapes Instagram trending topics & hashtags | Hashtag feeds + explore page | Trending sports content on Instagram | Uses cached data if scraping blocked |
| **Reddit Agent** | Monitors sports subreddits | r/sports, r/cricket, r/soccer, etc. | Hot/rising posts with engagement metrics | Uses Pushshift fallback if API down |
| **X Agent** | Monitors X/Twitter for sports trends | X API filtered streams | Trending topics + tweets with engagement | Uses Nitter fallback if API rate limited |
| **YouTube Agent** | Monitors YouTube for sports content | YouTube Data API search | Trending sports videos with metrics | Caches last known trends if quota exceeded |
| **Google Trends Agent** | Fetches Google Trends data for sports queries | Trend API | Interest-over-time data + related queries | Returns zero-data with warning |

#### 3.2.5 Analysis Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Sentiment Analysis Agent** | Analyzes public sentiment on stories | Text content + comments | Sentiment distribution (positive/negative/neutral %) | Returns neutral if model confidence < 0.6 |
| **Virality Prediction Agent** | ML model predicting Instagram virality | Story features + historical performance | Predicted virality score 0-100 | Falls back to heuristic scoring |
| **Trend Scoring Agent** | Computes weighted composite scores | All analysis outputs | Normalized 0-100 scores for 10+ metrics | Uses cached weights if compute fails |
| **Memory Manager** | Persistent knowledge graph operations | CRUD requests for entity storage | Updated knowledge graph state | Graceful degradation; read-only if write fails |

#### 3.2.6 Content & Output Layer

| Agent | Responsibility | Input | Output | Failure Mode |
|---|---|---|---|---|
| **Content Recommendation Agent** | Selects Top N stories based on opportunity scores | All scored stories | Ranked story list with rationale | Falls back to virality-only sort |
| **Caption Generator** | Generates Instagram caption drafts | Story details + recommended angle | 3 caption variants (short, medium, long) | Provides template if LLM fails |
| **Hashtag Generator** | Suggests optimal hashtag sets | Story + sport + tournament | 2 sets (broad reach + niche targeted) | Falls back to sport defaults |
| **Memory Manager** | See above — also deduplicates stories | New stories + existing memory | Deduplicated story set + entity updates | Queues dedup for manual review |

### 3.3 Inter-Agent Communication Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     Planner Agent                             │
│  Decomposes "Find Top 5 Stories" into work packages          │
└──────┬───────────────────────────────────────────────────────┘
       │ Task Queue (Redis / Celery)
       ▼
┌──────────────────────────────────────────────────────────────┐
│                 Data Collection Layer                         │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌─────────────┐     │
│  │ Sports  │ │ Cricket  │ │ Football │ │  Esports    │     │
│  │  News   │ │  Agent   │ │  Agent   │ │   Agent     │     │
│  └────┬────┘ └────┬─────┘ └────┬─────┘ └──────┬──────┘     │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐                    │
│  │Tourney  │ │  Match   │ │ Breaking │                    │
│  │  Agent  │ │ Analysis │ │   News   │                    │
│  └────┬────┘ └────┬─────┘ └────┬─────┘                    │
└───────┼───────────┼────────────┼──────────────────────────┘
        │           │            │
        ▼           ▼            ▼
┌──────────────────────────────────────────────────────────────┐
│               Source Verification Layer                       │
│  ┌──────────────┐ ┌────────────┐ ┌──────────┐              │
│  │   Official   │ │ Journalist │ │   Fact   │              │
│  │ Source Agent │ │ Verif.     │ │ Checker  │              │
│  └──────┬───────┘ └─────┬──────┘ └────┬─────┘              │
└─────────┼───────────────┼─────────────┼─────────────────────┘
          │               │             │
          ▼               ▼             ▼
┌──────────────────────────────────────────────────────────────┐
│            Social & Trend Monitoring Layer                    │
│  ┌────────┐ ┌────────┐ ┌──────┐ ┌────────┐ ┌────────────┐  │
│  │ Reddit │ │  X/Tw  │ │IG    │ │YouTube │ │ Google     │  │
│  │ Agent  │ │ Agent  │ │Agent │ │ Agent  │ │ Trends     │  │
│  └───┬────┘ └───┬────┘ └──┬───┘ └───┬────┘ └──────┬─────┘  │
│  ┌────────┐                                              │
│  │Community│                                              │
│  │ Monitor │                                              │
│  └────────┘                                              │
└───────────┼───────────────┼──────────┼───────┼────────────┘
            │               │          │       │
            ▼               ▼          ▼       ▼
┌──────────────────────────────────────────────────────────────┐
│                   Analysis Layer                              │
│  ┌──────────┐ ┌────────────┐ ┌─────────────┐               │
│  │Sentiment │ │  Virality  │ │    Trend    │               │
│  │Analysis  │ │ Prediction │ │   Scoring   │               │
│  └────┬─────┘ └─────┬──────┘ └──────┬──────┘               │
│       │             │               │                       │
│       ▼             ▼               ▼                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    Memory Manager                     │   │
│  │   (Neo4j Knowledge Graph + PostgreSQL + Qdrant)      │   │
│  └────────────────────────┬─────────────────────────────┘   │
└───────────────────────────┼─────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                Content & Output Layer                         │
│  ┌──────────────┐ ┌──────────────┐ ┌─────────────┐        │
│  │  Content     │ │   Caption    │ │   Hashtag   │        │
│  │  Recom.      │ │   Generator  │ │   Generator │        │
│  └──────┬───────┘ └──────┬───────┘ └──────┬──────┘        │
│         │                │                │                │
│         ▼                ▼                ▼                │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Report Generator                       │    │
│  └──────────────────────┬─────────────────────────────┘    │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │             Notification Agent                      │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
```

### 3.4 Communication Protocol

Agents communicate via a shared message bus:

```json
{
  "message_id": "uuid",
  "trace_id": "uuid-for-tracing",
  "agent_source": "cricket_agent",
  "agent_target": "trend_scoring_agent",
  "message_type": "event.scored",
  "payload": { ... },
  "metadata": {
    "elapsed_ms": 1450,
    "tokens_used": 820,
    "source_count": 5,
    "retry_attempt": 0
  },
  "timestamp": "2026-07-05T12:00:00Z"
}
```

### 3.5 Retry & Circuit Breaker

```python
RETRY_POLICY = {
    "max_retries": 3,
    "base_delay_s": 1.0,
    "max_delay_s": 30.0,
    "backoff_factor": 2.0,  # exponential
    "retryable_exceptions": [TimeoutError, RateLimitError, ConnectionError],
}

CIRCUIT_BREAKER = {
    "failure_threshold": 5,    # consecutive failures before open
    "cooldown_seconds": 300,   # 5 minutes before half-open
    "half_open_max_requests": 3,
}
```

---

## 4. Data Sources

### 4.1 Source Classification

| Category | Sources | Priority | Freshness |
|---|---|---|---|
| Official Sports Orgs | FIFA, ICC, BCCI, UEFA, Premier League, NBA, FIA, IOC | Critical | Real-time |
| News Aggregators | ESPN, BBC Sport, Sky Sports, Cricbuzz, ESPN Cricinfo, Goal, The Athletic | Critical | < 5 min |
| Social Platforms | X/Twitter API, Reddit API, Instagram (limited), YouTube Data API | High | Real-time |
| Search Trends | Google Trends API (unofficial), Google News RSS | High | < 15 min |
| Community | Reddit, Discord, Telegram Channels | Medium | < 30 min |
| Analytics | GitHub (sports data projects), Wikipedia recent changes | Low | < 1 hour |
| Public APIs | Sportmonks, TheSportsDB, OpenLigaDB, Cricket API | High | Variable |

### 4.2 Sports-Specific Sources

**Cricket:**
- ESPN Cricinfo (RSS + API)
- Cricbuzz (RSS + API)
- ICC (Official)
- BCCI (Official)
- IPL (Official)
- Cricingif (API)

**Football (Soccer):**
- FIFA (Official)
- UEFA (Official)
- Premier League (Official API)
- La Liga, Bundesliga, Serie A, Ligue 1 (Official)
- Transfermarkt
- Goal.com
- Sky Sports Football

**Other Sports:**
- ATP/WTA (Tennis)
- F1 (Official Data API)
- NBA (Official API)
- UFC (Official)
- HLTV (Esports - CS)
- Liquipedia (Esports)
- ESL (Esports)
- BWF (Badminton)
- IKF (Kabaddi)
- World Athletics

### 4.3 API Rate Limits & Fallbacks

| Source | Rate Limit | Fallback | Cost |
|---|---|---|---|
| X/Twitter API v2 | 300 req/15min | Nitter scraping | Free tier / $100/m Basic |
| Reddit API | 60 req/min | Pushshift | Free |
| YouTube Data API | 10k units/day | RSS feeds | Free / $50/m for extra quota |
| Instagram Graph API | 200 req/hr | N/A (limited) | Free for basic |
| Google Trends | 20 req/min | pytrends caching | Free |
| Sportmonks | 1000 req/day (free) | TheSportsDB | Free / $49/m Pro |
| News API | 100 req/day (free) | RSS + direct scraping | Free / $449/m Developer |

---

## 5. Data Pipeline

### 5.1 Pipeline Architecture

```
[Sources] → [Ingestion Layer] → [Normalization] → [Deduplication]
    ↓                                              ↓
[Entity Extraction] ← [Deduplicated Stories] ← [Enrichment Queue]
    ↓
[Knowledge Graph Update] → [Scoring Pipeline] → [Storage]
```

### 5.2 Ingestion Layer

Each source type has a dedicated ingestor:

```
ingestors/
├── __init__.py
├── base.py                  # Abstract base ingestor
├── rss_ingestor.py          # RSS feeds
├── api_ingestor.py          # REST APIs
├── social_ingestor.py       # X, Reddit, YouTube
├── trends_ingestor.py       # Google Trends
├── scraping_ingestor.py     # Web scraping (fallback)
└── webhook_ingestor.py      # Webhook receivers
```

### 5.3 Normalization Schema

All stories normalized to:

```json
{
  "story_id": "uuid",
  "external_id": "source-specific-id",
  "source": "espn_cricinfo",
  "source_type": "news",
  "url": "https://...",
  "title": "India beat Australia by 6 wickets",
  "body": "Full article text...",
  "summary": "AI-generated 2-sentence summary",
  "sport": "cricket",
  "tournament": "ICC World Test Championship",
  "teams": ["India", "Australia"],
  "players": ["Virat Kohli", "Pat Cummins"],
  "entities": {
    "people": ["Virat Kohli", "Pat Cummins", "Rohit Sharma"],
    "teams": ["India", "Australia"],
    "locations": ["The Oval", "London"],
    "events": ["World Test Championship Final"],
    "keywords": ["century", "comeback", "record"]
  },
  "published_at": "2026-07-05T10:30:00Z",
  "collected_at": "2026-07-05T10:31:00Z",
  "language": "en",
  "images": ["https://...img1.jpg"],
  "videos": ["https://...clip1.mp4"],
  "engagement": {
    "views": 150000,
    "likes": 12000,
    "shares": 3400,
    "comments": 890
  },
  "sentiment": {
    "positive": 0.65,
    "negative": 0.15,
    "neutral": 0.20
  }
}
```

### 5.4 Deduplication Strategy

**Fuzzy matching using:**  
- MinHash + LSH for near-duplicate articles  
- TF-IDF cosine similarity (threshold: 0.85)  
- URL canonicalization  
- Temporal clustering (same story within 1 hour)  

**Dedup flow:**  
1. Hash title + source → check existing story hash index  
2. If match, increment source count instead of creating new story  
3. If partial match (0.7-0.85), merge entity info from both sources  
4. Update engagement metrics (max across sources)

---

## 6. Trend Detection Engine

### 6.1 Trend Stages

| Stage | Definition | Detection Signal | Action |
|---|---|---|---|
| **Emerging** | First signals detected in 1-2 sources | Velocity > 0.1 (mentions/min), < 5 sources | Monitor; low confidence |
| **Growing** | Spreading to 3-5 sources; engagement rising | Velocity > 0.5, 3+ sources, sentiment forming | Flag for scoring |
| **Viral** | Explosive growth across 5+ sources | Velocity > 5.0, 5+ sources, high share rate | High priority recommend |
| **Peak** | Maximum reach; mainstream coverage | Velocity stabilizing, 10+ sources, highest volume | Post now or soon |
| **Declining** | Engagement decreasing; newer stories superseding | Velocity < 0, negative momentum | Skip unless unique angle |

### 6.2 Momentum Detection

```
momentum(t) = Δ(mentions) / Δ(t)  (first derivative)
velocity(t) = Δ(momentum) / Δ(t)  (second derivative/acceleration)

Where:
- mentions = normalized count across all sources
- Δ(t) = time window (default: 15 minutes)
- momentum > 1.0 → growing stage
- velocity > 2.0 → likely going viral
```

### 6.3 Cross-Platform Correlation

```python
def correlation_score(story):
    """
    Calculate cross-platform correlation score.

    If a story appears on X, Reddit, and news simultaneously within 30 min,
    that is a strong signal of genuine virality.
    """
    platforms_seen = 0
    time_spread_hours = max_time - min_time

    for platform in news, social, video, trends, community:
        if platform.has_story(story):
            platforms_seen += 1

    time_bonus = max(0, 1.0 - (time_spread_hours / 24.0))  # Closer in time = better
    platform_score = platforms_seen / 5.0

    return 0.6 * platform_score + 0.4 * time_bonus
```

---

## 7. Virality Prediction Engine

### 7.1 Model Architecture

Two-stage prediction:

**Stage 1: Heuristic Scoring (online, fast)**  
Rule-based scoring using engagement metrics, sentiment, cross-platform spread.  
Returns score in <500ms. Used for real-time filtering.  
Accuracy: ~65% baseline.

**Stage 2: ML Prediction (batch, accurate)**  
XGBoost model trained on historical Instagram performance data.  
Features: all heuristic features + NLP embeddings + temporal features.  
Returns probability score 0-1 + SHAP explanations.  
Accuracy target: >85% AUC-ROC.

### 7.2 Feature Engineering

```python
FEATURES = {
    # Engagement features
    "mention_velocity": "mentions/references per hour",
    "engagement_rate": "(likes + shares + comments) / views",
    "share_ratio": "shares / (likes + comments)",  # High share ratio = viral potential
    "sentiment_intensity": "abs(sentiment - 0.5) * 2",  # Strong polarity

    # Content features
    "visual_availability": "0/1 if images/videos available",
    "emotion_score": "NLP-detected emotional intensity (0-1)",
    "narrative_depth": "Named entities count / body length",
    "surprise_factor": "NLP-based unexpected event detection",

    # Social features
    "platform_count": "unique platforms covering story",
    "platform_diversity": "entropy of platform distribution",
    "cross_platform_correlation": "correlation_score()",

    # Temporal features
    "time_since_publication_hours": "age of story",
    "hour_of_day": "24-hour format",
    "day_of_week": "0-6",

    # Competition features
    "competition_count": "other posts covering same story on IG",
    "competition_engagement_avg": "avg engagement of competition",

    # Sport-specific features
    "sport_popularity_index": "pre-computed sport popularity weight",
    "tournament_stage": "group/knockout/final/between",
    "team_fan_base_size": "estimated from memory graph",
    "player_star_power": "IG follower count from memory graph",

    # Historical features (from memory system)
    "similar_story_avg_engagement": "avg engagement of similar past stories",
    "creator_performance_history": "avg performance of @lets_c_you in this sport",
}
```

### 7.3 Model Training Pipeline

```python
# Pseudo-code for training pipeline
def train_virality_model():
    # 1. Collect labeled data from Instagram performance
    df = load_instagram_performance_data()
    # Columns: story_features, actual_engagement, actual_reach

    # 2. Feature engineering
    X = compute_all_features(df)
    y = compute_target_variable(df)
    # target = weighted(engagement_rate, reach, shares, saves)

    # 3. Train/validation split
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, time_based=True)

    # 4. Train XGBoost
    model = xgb.XGBClassifier(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.01,
        subsample=0.8,
        colsample_bytree=0.8,
        objective='binary:logistic',
        eval_metric='auc'
    )
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], early_stopping_rounds=50)

    # 5. SHAP explainability
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_val)

    return model, explainer
```

---

## 8. Scoring Engine

### 8.1 Metric Definitions

All scores normalized to 0-100 range.

**Virality Score (0-100)**
```
Virality = 0.30 * Shareability + 0.25 * EngagementGrowth + 0.20 * CrossPlatformMomentum
         + 0.15 * EmotionalImpact + 0.10 * Recency

Where:
  Shareability = (shares / max(1, views)) * 100  (normalized)
  EngagementGrowth = velocity(engagement) over last 1 hour (normalized)
  CrossPlatformMomentum = platforms_count * time_window_factor * 20
  EmotionalImpact = sentiment_intensity * 100
  Recency = max(0, 100 - (hours_since_publication * 4.17))  // decays over 24h
```

**Emotional Score (0-100)**
```
Emotional = 0.30 * Intensity + 0.25 * Surprise + 0.20 * Relatability
          + 0.15 * NarrativeHook + 0.10 * VisualImpact

Where:
  Intensity = NLP emotion classifier output (0-1) * 100
  Surprise = unexpected event classifier confidence * 100
  Relatability = audience demographic overlap score
  NarrativeHook = narrative completeness (setup-conflict-resolution)
  VisualImpact = 80 if video available, 60 if image, 20 if text-only
```

**Engagement Score (0-100)**
```
Engagement = 0.35 * InteractionRate + 0.30 * GrowthRate + 0.20 * ShareRate
           + 0.15 * ConversationDepth

Where:
  InteractionRate = (likes + comments + shares + saves) / followers * 1000
  GrowthRate = percentage increase in engagement over last hour
  ShareRate = shares / total_engagement * 100
  ConversationDepth = avg comment length / avg post comment length
```

**Instagram Score (0-100)**
```
InstagramScore = 0.25 * VisualQuality + 0.20 * TrendingHashtagFit + 0.20 * AudienceFit
                + 0.15 * CompetitionGap + 0.10 * FormatFit + 0.10 * TimeOfDayFit

Where:
  VisualQuality = video/image quality score (resolution + composition heuristic)
  TrendingHashtagFit = overlap with current trending hashtags
  AudienceFit = expected overlap with @lets_c_you audience demographics
  CompetitionGap = 100 - min(100, competitor_coverage * 20)
  FormatFit = 90 if reel-able, 70 if carousel-able, 50 if static post
  TimeOfDayFit = optimal posting time fit (peak IG usage ~7-9 PM)
```

**Opportunity Score (0-100) — Primary Rank Metric**
```
Opportunity = 0.35 * InstagramScore + 0.25 * ViralityScore + 0.20 * EmotionalScore
            + 0.10 * EvergreenScore + 0.10 * CompetitionScore

Where:
  EvergreenScore = likelihood story remains relevant >48h
  CompetitionScore = 100 - normalized_competition_intensity
```

### 8.2 Scoring Pipeline

```python
def compute_all_scores(story, context):
    scores = {}

    # Parallel compute
    scores['virality'] = compute_virality_score(story)
    scores['emotional'] = compute_emotional_score(story)
    scores['engagement'] = compute_engagement_score(story)
    scores['shareability'] = compute_shareability_score(story)
    scores['instagram'] = compute_instagram_score(story, context)
    scores['evergreen'] = compute_evergreen_score(story)
    scores['competition'] = compute_competition_score(story, context)
    scores['confidence'] = compute_confidence_score(story)
    scores['audience_relevance'] = compute_audience_relevance(story, context)

    # Composite
    scores['opportunity'] = (
        0.35 * scores['instagram'] +
        0.25 * scores['virality'] +
        0.20 * scores['emotional'] +
        0.10 * scores['evergreen'] +
        0.10 * scores['competition']
    )

    return scores
```

### 8.3 Confidence Scoring

```python
def compute_confidence_score(story):
    """
    Confidence that this story is real and worth covering.

    Factors:
    - Number of independent sources covering
    - Source credibility scores (pre-assigned)
    - Official source confirmation
    - Fact-check result
    - Cross-platform verification
    """
    source_count = len(story.sources)
    source_credibility = avg(s.credibility_score for s in story.sources)
    has_official = any(s.type == 'official' for s in story.sources)
    has_multiple_platforms = len(set(s.platform for s in story.sources)) > 1
    fact_check = story.fact_check_result  # confirmed = 1.0, unverified = 0.5, disputed = 0.0

    score = (
        0.20 * min(1.0, source_count / 5) +
        0.25 * source_credibility +
        0.20 * (1.0 if has_official else 0.3) +
        0.15 * (1.0 if has_multiple_platforms else 0.5) +
        0.20 * fact_check
    ) * 100

    return score
```

---

## 9. Content Recommendation Engine

### 9.1 Daily Output Structure

```json
{
  "date": "2026-07-05",
  "generated_at": "2026-07-05T06:00:00Z",
  "instagram_handle": "lets_c_you",
  "top_5_stories": [
    {
      "rank": 1,
      "headline": "India Stuns Australia in WTC Final: Kohli Scores Historic 150",
      "opportunity_score": 94.2,
      "scores": {
        "virality": 91,
        "emotional": 88,
        "engagement": 85,
        "instagram": 92,
        "confidence": 95,
        "audience_relevance": 89,
        "evergreen": 45,
        "competition": 78
      },
      "recommendation": "post_immediately",
      "urgency": "high",
      "content_angle": "Comeback story: Kohli silenced critics with a masterclass under pressure",
      "reel_idea": "Kohli's century celebration → cut to his emotional reaction → split screen with trolls eating their words",
      "carousel_idea": "Slide 1: Scorecard | Slide 2: Kohli's milestone timeline | Slide 3: Key shots | Slide 4: Records broken",
      "story_idea": "Polls: Is Kohli back? vs Was he never gone?",
      "caption_suggestion": "\"They wrote him off. He wrote history. 💙\"",
      "hashtag_suggestions": {
        "broad": ["#Cricket", "#INDvAUS", "#WTC25"],
        "niche": ["#KingKohli", "#ComebackKing", "#TestCricket"]
      },
      "evidence": {
        "sources": [
          {"name": "ESPN Cricinfo", "url": "https://...", "relevance": "match report"},
          {"name": "X/Twitter", "url": "https://...", "relevance": "1.2M posts in 2h"},
          {"name": "Reddit r/cricket", "url": "https://...", "relevance": "3rd trending post"}
        ],
        "community_sentiment": {
          "positive": 0.78,
          "negative": 0.08,
          "neutral": 0.14
        },
        "key_quotes": [
          "\"This is the greatest knock I've ever seen in a final\" - Shane Warne"
        ],
        "interesting_stats": [
          "Highest score by an Indian in a WTC final",
          "Kohli's 30th Test century - equals Don Bradman"
        ],
        "images_available": ["https://...", 8],
        "videos_available": ["https://...", 3],
        "trending_hashtags": ["#Kohli", "#WTC25", "#INDvAUS"],
        "trending_keywords": ["Kohli", "WTC Final", "Century", "Comeback", "India"],
        "faqs": ["Is Kohli back to his best?", "What records did Kohli break?"]
      },
      "timeline": "Match concluded 3h ago | Trending on X within 10min | Reddit thread @ 15min | News articles @ 20min",
      "trend_stage": "viral",
      "momentum": "8.2 mentions/min (accelerating)",
      "tournament": "ICC World Test Championship Final",
      "sport": "cricket",
      "teams": ["India", "Australia"],
      "players": ["Virat Kohli", "Pat Cummins"],
      "estimated_urgency": "post_within_3_hours"
    }
    // ... 4 more stories
  ],
  "trending_section": {
    "breaking_news": [...],
    "fastest_growing": [...],
    "emotional_stories": [...],
    "player_stories": [...],
    "transfer_news": [...],
    "trending_tournaments": [
      {"name": "ICC WTC Final", "stories_count": 12, "total_engagement": 3450000}
    ],
    "trending_athletes": [
      {"name": "Virat Kohli", "story_count": 8, "engagement_growth": "+340%"}
    ],
    "trending_hashtags": ["#Kohli", "#WTC25", "#Cricket", "#UEFAEuro"],
    "trending_keywords": ["Kohli", "Transfer", "Salah", "WTC", "F1"],
    "emerging_stories": [
      {
        "title": "Potential Neymar return to Santos",
        "reasons_to_watch": "Only 2 sources covering, high emotional hook, huge fanbase"
      }
    ],
    "saturated_stories_to_skip": [
      "Messi 2022 World Cup rehashes (all major accounts already covered)"
    ]
  }
}
```

### 9.2 Recommendation Engine Logic

```python
def select_top_stories(scored_stories, top_n=5):
    """
    Select top N stories balancing:
    1. Opportunity score (primary sort)
    2. Diversity (avoid 5 stories from same sport)
    3. Freshness (prefer 1-2 emerging/growing stories)
    4. Urgency (stories that will expire vs stories that can wait)
    """

    # Diversity constraint: max 2 from same sport
    selected = []
    sport_count = defaultdict(int)

    for story in sorted(scored_stories, key=lambda s: s.opportunity_score, reverse=True):
        if len(selected) >= top_n:
            break
        if sport_count[story.sport] >= 2:
            continue
        selected.append(story)
        sport_count[story.sport] += 1

    return selected
```

---

## 10. Dashboard

### 10.1 Dashboard Pages

| Page | Content | Update Frequency | Access |
|---|---|---|---|
| **Live Trends** | Real-time trending graph, top 10 stories with scores | Real-time (websocket) | Main view |
| **Trend Explorer** | Search, filter (sport, tournament, time), story details | On demand | Power users |
| **Scores View** | Sortable table of all scored stories with all metrics | Every 15 min | Daily review |
| **Source Explorer** | Browse stories by source, view source credibility | On demand | Verification |
| **Evidence Viewer** | Full evidence package for any story | On demand | Deep research |
| **Heatmap** | Time x Sport heatmap of story volume/virality | Every 1 hour | Pattern discovery |
| **Athlete Tracker** | Trending athletes with engagement growth graphs | Every 1 hour | Talent monitoring |
| **Reports** | Daily report archive, date browser | Read-only | History |
| **Settings** | Source config, weights, notification prefs | Manual | Admin |

### 10.2 Dashboard Wireframe (Mermaid)

```mermaid
graph TD
    subgraph "Dashboard Layout"
        A[Header: Logo + Date + Search Bar + User Menu]
        B[Left Sidebar: Navigation]
        C[Main Content Area]
        D[Right Panel: Quick Stats]

        A --> B
        A --> C
        A --> D
    end

    subgraph "Sidebar Navigation"
        NAV0[Live Trends]
        NAV1[Trend Explorer]
        NAV2[Scores]
        NAV3[Sources]
        NAV4[Evidence]
        NAV5[Heatmap]
        NAV6[Athletes]
        NAV7[Reports]
        NAV8[Settings]
    end

    subgraph "Main Content - Live Trends"
        M1[Top 5 Stories Cards]
        M2[Trending Graph - Line Chart]
        M3[Emerging Stories Panel]
        M4[Breaking News Ticker]
    end

    subgraph "Right Panel"
        R1[Today's Stats Summary]
        R2[Trending Tournaments List]
        R3[Trending Athletes List]
        R4[Momentum Gauge]
    end
```

### 10.3 Key Dashboard Components

**Story Card (the core component):**

```
┌──────────────────────────────────────────────────────────────┐
│  #1  🔴 VIRAL    Virat Kohli Scores 150 in WTC Final      │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  🏏 Cricket · ICC WTC Final · India vs Australia            │
│  ─────────────────────────────────────────────────────────── │
│  Opportunity: 94.2  Virality: 91  Emotional: 88            │
│  Engagement: +340% in 1h  Platforms: 6 of 7                │
│  ─────────────────────────────────────────────────────────── │
│  📸 8 images  🎬 3 videos  💬 1.2M posts on X             │
│  ─────────────────────────────────────────────────────────── │
│  🎯 Post within 3 hours  |  📋 View Evidence  |  📥 Save   │
└──────────────────────────────────────────────────────────────┘
```

### 10.4 Real-Time Updates

- WebSocket connection for live score updates
- Server-Sent Events (SSE) for story recommendation updates
- Polling (30s) for non-critical data

---

## 11. Database Schema

### 11.1 PostgreSQL Schema (Relational Data)

```sql
-- Core Stories Table
CREATE TABLE stories (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title           TEXT NOT NULL,
    summary         TEXT,
    body            TEXT,
    sport           VARCHAR(50) NOT NULL,
    tournament_id   UUID REFERENCES tournaments(id),
    trend_stage     VARCHAR(20) CHECK (trend_stage IN ('emerging','growing','viral','peak','declining')),
    momentum        FLOAT DEFAULT 0.0,
    status          VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active','archived','duplicate','low_quality')),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    published_at    TIMESTAMPTZ,
    collected_at    TIMESTAMPTZ DEFAULT NOW(),
    language        VARCHAR(10) DEFAULT 'en'
);

-- Story Sources (many-to-many)
CREATE TABLE story_sources (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    source_id       UUID NOT NULL REFERENCES sources(id),
    source_url      TEXT NOT NULL,
    external_id     VARCHAR(255),
    relevance       VARCHAR(50),
    collected_at    TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(story_id, source_id, source_url)
);

-- Sources Registry
CREATE TABLE sources (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(100) NOT NULL,
    type            VARCHAR(50) CHECK (type IN ('official','news','social','community','trends','api','rss')),
    platform        VARCHAR(50),
    credibility_score FLOAT DEFAULT 0.5,
    is_active       BOOLEAN DEFAULT true,
    rate_limit      INT,
    api_key_required BOOLEAN DEFAULT false,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Tournaments / Competitions
CREATE TABLE tournaments (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    sport           VARCHAR(50) NOT NULL,
    season          VARCHAR(50),
    status          VARCHAR(20) DEFAULT 'upcoming' CHECK (status IN ('upcoming','active','completed')),
    start_date      DATE,
    end_date        DATE,
    priority        INT DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Teams
CREATE TABLE teams (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    sport           VARCHAR(50) NOT NULL,
    short_name      VARCHAR(10),
    country         VARCHAR(100),
    logo_url        TEXT,
    instagram_handle VARCHAR(100),
    follower_count  BIGINT DEFAULT 0,
    metadata        JSONB,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Players
CREATE TABLE players (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    sport           VARCHAR(50) NOT NULL,
    country         VARCHAR(100),
    team_id         UUID REFERENCES teams(id),
    instagram_handle VARCHAR(100),
    follower_count  BIGINT DEFAULT 0,
    role            VARCHAR(100),
    metadata        JSONB,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Scores (computed metrics for each story)
CREATE TABLE story_scores (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    virality        FLOAT CHECK (virality >= 0 AND virality <= 100),
    emotional       FLOAT CHECK (emotional >= 0 AND emotional <= 100),
    engagement      FLOAT CHECK (engagement >= 0 AND engagement <= 100),
    shareability    FLOAT CHECK (shareability >= 0 AND shareability <= 100),
    instagram       FLOAT CHECK (instagram >= 0 AND instagram <= 100),
    evergreen       FLOAT CHECK (evergreen >= 0 AND evergreen <= 100),
    competition     FLOAT CHECK (competition >= 0 AND competition <= 100),
    confidence      FLOAT CHECK (confidence >= 0 AND confidence <= 100),
    audience_relevance FLOAT CHECK (audience_relevance >= 0 AND audience_relevance <= 100),
    opportunity     FLOAT CHECK (opportunity >= 0 AND opportunity <= 100),
    computed_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Daily Rankings
CREATE TABLE daily_rankings (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_date     DATE NOT NULL,
    rank            INT NOT NULL,
    story_id        UUID NOT NULL REFERENCES stories(id),
    opportunity_score FLOAT NOT NULL,
    recommendation  VARCHAR(50),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(report_date, rank)
);

-- Platform Engagement Metrics
CREATE TABLE platform_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    platform        VARCHAR(50) NOT NULL,
    post_url        TEXT,
    views           BIGINT DEFAULT 0,
    likes           BIGINT DEFAULT 0,
    comments        BIGINT DEFAULT 0,
    shares          BIGINT DEFAULT 0,
    saves           BIGINT DEFAULT 0,
    collected_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Hashtags
CREATE TABLE hashtags (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tag             VARCHAR(100) NOT NULL UNIQUE,
    sport           VARCHAR(50),
    category        VARCHAR(50),
    current_trending_rank INT,
    velocity        FLOAT DEFAULT 0.0,
    last_tracked_at TIMESTAMPTZ DEFAULT NOW(),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Story-Hashtag mapping
CREATE TABLE story_hashtags (
    story_id        UUID NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    hashtag_id      UUID NOT NULL REFERENCES hashtags(id) ON DELETE CASCADE,
    relevance_score FLOAT DEFAULT 0.5,
    PRIMARY KEY (story_id, hashtag_id)
);

-- Saved Insights (user bookmarks)
CREATE TABLE saved_insights (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES stories(id),
    notes           TEXT,
    saved_at        TIMESTAMPTZ DEFAULT NOW()
);

-- Trend History (time series for graphs)
CREATE TABLE trend_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    platform        VARCHAR(50),
    mention_count   INT,
    engagement_sum  BIGINT,
    momentum        FLOAT,
    recorded_at     TIMESTAMPTZ DEFAULT NOW()
);
-- Index on trend_history for time-series queries
CREATE INDEX idx_trend_history_story_time ON trend_history(story_id, recorded_at);
CREATE INDEX idx_trend_history_recorded_at ON trend_history(recorded_at);

-- Agent Execution Logs
CREATE TABLE agent_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trace_id        UUID NOT NULL,
    agent_name      VARCHAR(100) NOT NULL,
    action          VARCHAR(100),
    status          VARCHAR(20) CHECK (status IN ('success','failure','retry','timeout')),
    duration_ms     INT,
    tokens_used     INT,
    error_message   TEXT,
    input_summary   TEXT,
    output_summary  TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_agent_logs_trace ON agent_logs(trace_id);
CREATE INDEX idx_agent_logs_agent_time ON agent_logs(agent_name, created_at);

-- Performance Feedback (from actual Instagram posts)
CREATE TABLE performance_feedback (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID REFERENCES stories(id),
    instagram_post_id VARCHAR(255),
    post_type       VARCHAR(20) CHECK (post_type IN ('reel','carousel','story','static')),
    caption         TEXT,
    hashtags_used   TEXT[],
    posted_at       TIMESTAMPTZ,
    views           BIGINT DEFAULT 0,
    likes           BIGINT DEFAULT 0,
    comments        BIGINT DEFAULT 0,
    shares          BIGINT DEFAULT 0,
    saves           BIGINT DEFAULT 0,
    reach           BIGINT DEFAULT 0,
    engagement_rate FLOAT,
    predicted_scores JSONB,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 11.2 Neo4j Graph Schema (Knowledge Graph)

```cypher
// Node Labels
(:Story {id, title, sport, trend_stage, momentum, created_at})
(:Team {id, name, sport, country})
(:Player {id, name, sport, country, role})
(:Tournament {id, name, sport, season, status})
(:Source {id, name, type, credibility})
(:Hashtag {id, tag, velocity})
(:Keyword {id, word, frequency})

// Relationships
(:Player)-[:PLAYS_FOR]->(:Team)
(:Player)-[:PARTICIPATES_IN]->(:Tournament)
(:Team)-[:COMPETES_IN]->(:Tournament)
(:Story)-[:MENTIONS_PLAYER]->(:Player)
(:Story)-[:MENTIONS_TEAM]->(:Team)
(:Story)-[:RELATES_TO]->(:Tournament)
(:Story)-[:HAS_SOURCE]->(:Source)
(:Story)-[:HAS_HASHTAG]->(:Hashtag)
(:Story)-[:MENTIONS]->(:Keyword)
(:Story)-[:NEXT_STORY|SIMILAR_TO]->(:Story)

// For trend propagation:
(:Story)-[:FOLLOWED_BY]->(:Story)  // temporal sequence of stories on same topic
(:Player)-[:SIMILAR_TO]->(:Player)  // by sport, role, popularity
```

### 11.3 Qdrant Vector Schema (Semantic Search)

```python
# Collection: story_embeddings
{
    "vectors": {
        "size": 768,  # text-embedding-3-small
        "distance": "Cosine"
    },
    "payload": {
        "story_id": "uuid",
        "title": "string",
        "sport": "string",
        "tournament": "string",
        "published_at": "datetime",
        "sentiment": "float[3]"  # [pos, neg, neu]
    }
}
```

---

## 12. Technology Stack

### 12.1 Recommended Stack

| Layer | Technology | Justification | Cost |
|---|---|---|---|
| **Frontend Dashboard** | Next.js 14+ (React) + Tailwind CSS + Recharts | SSR for SEO, real-time via WebSocket, component ecosystem | Free |
| **Backend API** | FastAPI (Python 3.11+) | Async, auto-docs, high perf, Python ML integration | Free |
| **AI Services** | Python 3.11+ with LangChain/LlamaIndex | Agent orchestration, LLM integration, tool use | Free |
| **LLM (Primary)** | GPT-4o-mini (summarization, scoring) | Best cost-per-token for structured output; ~$0.15/1M input tokens | $0.15/M input tokens |
| **LLM (Complex)** | GPT-4o (sentiment, captions) | Higher quality for creative tasks | $2.50/M input tokens |
| **LLM (Fallback)** | Claude 3.5 Sonnet (via API) | Alternative when OpenAI is down | $3.00/M input tokens |
| **LLM (Local)** | Llama 3 70B (via Groq/Perplexity) | Low-cost, fast inference for simple tasks | ~$0.60/M tokens |
| **Embedding Model** | text-embedding-3-small | 1536-dim, $0.02/M tokens | Negligible |
| **Vector Database** | Qdrant (self-hosted) | Best perf/cost for medium-scale, FastEmbed integration | Free (self) / $25/m (cloud) |
| **Graph Database** | Neo4j (self-hosted with Aura free tier) | Natural for interconnected sports entities | Free / $65/m Aura |
| **Relational DB** | PostgreSQL 16 (with pgvector) | ACID, JSONB, full-text search, vector extension | Free |
| **Cache** | Redis 7 | Session, rate limits, job queue, pub/sub | Free |
| **Queue** | Celery + Redis | Distributed task queue for agent pipelines | Free |
| **Scheduler** | Celery Beat / APScheduler | Cron-based daily report generation | Free |
| **Search** | Typesense (self-hosted) or Meilisearch | Blazing fast full-text search for dashboard | Free |
| **Monitoring** | Prometheus + Grafana | Standard OSS monitoring stack | Free |
| **Logging** | Loki + Grafana | Centralized log aggregation | Free |
| **APM** | Sentry | Error tracking, performance monitoring | Free tier |
| **Cloud** | AWS (primary) / GCP (fallback) | ECS/EKS for containers, RDS for PG, ElastiCache for Redis | Variable |
| **Deployment** | Docker + Docker Compose (dev) / Kubernetes (prod) | Standard container orchestration | Free |
| **CI/CD** | GitHub Actions | Free for public repos, 2000 min/mo | Free |

### 12.2 Build vs Buy

| Component | Decision | Rationale |
|---|---|---|
| Sports Data Aggregation | **Build** | No off-the-shelf solution covers all 15 sports with Instagram virality scoring |
| Multi-Agent Orchestration | **Build** (LangChain) | LangGraph provides framework; need custom agent logic |
| Virality Prediction | **Build** | Proprietary data from @lets_c_you; generic models don't account for IG-specific factors |
| Sentiment Analysis | **Build** (HuggingFace) | RoBERTa/finetuned sports models; cheaper than API and data stays local |
| News API | **Buy** (NewsAPI + Sportmonks) | $49-$449/m for comprehensive coverage vs building scrapers |
| Social Media Monitoring | **Build** (APIs) | Official APIs are cheap; scraping is maintenance burden |
| LLM | **Buy** (OpenAI API) | Building/training own LLM is $10M+ |
| Dashboard Frontend | **Build** (Next.js) | Standard web development; no ready-made sports IG dashboard |
| Image/Video Analysis | **Buy** (Google Cloud Vision) | $1.50/1000 images; building vision models not worth it |
| Google Trends | **Build** (pytrends) | Free wrapper; no commercial alternative needed |

### 12.3 Sports APIs Comparison

| API | Sports | Cost | Rate Limit | Quality |
|---|---|---|---|---|
| **Sportmonks** | Football, Cricket, Tennis, NBA, F1, more | Free: 1k/d, Pro: $49/m | 1000 req/d (free) | Excellent |
| **TheSportsDB** | 20+ sports | Free | No limit (community) | Good |
| **OpenLigaDB** | Football (European leagues) | Free | No limit | Good |
| **Cricket Data API** | Cricket (international, IPL) | Free/Paid | 1000 req/d | Excellent |
| **API-FOOTBALL** | Football (800+ leagues) | Free: 100/d, Pro: $29/m | 100/d free | Excellent |
| **NBA API** | NBA | Free | 600 req/min | Official |
| **F1 Data** | Formula 1 | Free | 250 req/h | Community |
| **ESPN API** | Multi-sport | Free (no auth) | Unclear | Good (unofficial) |
| **NewsAPI** | News (sports filter) | Free: 100/d, Dev: $449/m | 100/d free | Good |

**Recommended:** Sportmonks Pro ($49/m) + NewsAPI Developer ($449/m) + official free APIs + RSS feeds.

---

## 13. API Specifications

### 13.1 Internal API (FastAPI)

```
Base URL: https://api.sports-intel.internal/v1
Auth:     Internal API key (header: X-API-Key)
Format:   JSON
```

**Endpoints:**

```
GET    /stories                    - List stories (paginated, filterable)
GET    /stories/{id}               - Get story with scores and evidence
POST   /stories/search             - Semantic search stories
GET    /stories/{id}/scores        - Get computed scores for story
GET    /stories/{id}/sources       - Get source evidence for story
GET    /stories/{id}/timeline      - Get trend timeline data

GET    /daily-report               - Get latest daily report
GET    /daily-report/{date}        - Get report for specific date

GET    /trends/live                - Current live trends (SSE stream)
GET    /trends/heatmap             - Sport x Time heatmap data
GET    /trends/emerging            - Emerging stories (low competition)

GET    /tournaments                - List tournaments
GET    /tournaments/{id}           - Tournament detail with stories
GET    /tournaments/active         - Currently active tournaments

GET    /teams                      - List teams
GET    /teams/{id}                 - Team detail with stories and stats
GET    /players                    - List players
GET    /players/{id}               - Player detail with stories and stats

GET    /hashtags/trending          - Trending hashtags
GET    /keywords/trending          - Trending keywords

POST   /reports/generate           - Trigger manual report generation
GET    /reports/status/{id}        - Report generation status

POST   /performance/feedback       - Submit Instagram post performance data
GET    /performance/analytics      - Get performance analytics

GET    /health                     - Health check (all services)
GET    /metrics                    - Prometheus metrics
```

### 13.2 External Webhook (Instagram Performance)

```
POST /webhooks/instagram/performance
Auth: HMAC signature (SHA-256)
Body:
{
  "post_id": "string",
  "post_type": "reel|carousel|story|static",
  "caption": "string",
  "hashtags": ["string"],
  "posted_at": "ISO datetime",
  "metrics": {
    "views": int,
    "likes": int,
    "comments": int,
    "shares": int,
    "saves": int,
    "reach": int
  },
  "story_id": "uuid (optional, if linked to a detected story)"
}
```

### 13.3 Agent Service API (Internal)

```
POST /agents/planner/dispatch      - Dispatch daily work
POST /agents/scorer/compute        - Compute scores for a story
POST /agents/report/generate       - Generate daily report
POST /agents/memory/query          - Query knowledge graph
POST /agents/factcheck             - Fact-check a story
```

---

## 14. Implementation Roadmap

### Phase 1: Sports Aggregation Engine (Weeks 1-2)

**Objective:** Core data pipeline that ingests, normalizes, and deduplicates sports stories from RSS feeds and news APIs.

**Architecture:**
```
[RSS Feeds] → [Feedparser] → [Normalizer] → [Dedup] → [PostgreSQL]
[NewsAPI]   → [Requests]   → [Normalizer] ↗
```

**Milestones:**
- Week 1: RSS ingestion from 20 sports sources (ESPN, Cricbuzz, BBC, Goal, etc.)
- Week 2: NewsAPI integration; deduplication pipeline; basic story schema; PostgreSQL storage

**Risks:**
- RSS feeds format changes → Need resilient parsing
- NewsAPI rate limits (100/day free) → Need fallback or paid tier

**Dependencies:** None  
**Complexity:** Low (2 engineers)  
**Timeline:** 2 weeks  
**Cost:** $0 (free tier APIs)

---

### Phase 2: Multi-Source Collection (Weeks 3-4)

**Objective:** Add social platform monitoring, Google Trends, YouTube, and special sport-specific agents.

**Architecture:**
```
[Phase 1 Pipeline]
       ↓
[Social Ingestors] → [X API, Reddit API, YouTube Data API]
[Trends Ingestors] → [Google Trends (pytrends)]
[Sport Agents]     → [Cricket, Football, Esports agents]
```

**Milestones:**
- Week 3: X API integration (trending topics); Reddit Pushshift fallback; YouTube trending sports
- Week 4: Google Trends agent; Cricket Agent (Cricbuzz+ICC); Football Agent (UEFA+Premier League); Esports Agent (HLTV+Liquipedia)

**Risks:**
- X API pricing changes ($100/m Basic) → Budget impact
- Reddit API changes → Pushshift as fallback
- YouTube quota exhausted → Use RSS/CORS fallback

**Dependencies:** Phase 1  
**Complexity:** Medium (2-3 engineers)  
**Timeline:** 2 weeks  
**Cost:** ~$200/m (X API Basic $100 + some proxy costs)

---

### Phase 3: Trend Detection (Weeks 5-6)

**Objective:** Implement momentum detection, cross-platform correlation, trend stage classification, and deduplication across sources.

**Architecture:**
```
[All Ingestors] → [Trend Detector] → [Momentum Calc] → [Correlation] → [Stage Classifier]
                                                              ↓
                                                    [Knowledge Graph Update]
```

**Milestones:**
- Week 5: Momentum calculation engine; cross-platform correlation algorithm
- Week 6: Trend stage classifier (Emerging/Growing/Viral/Peak/Declining); basic scoring heuristic; Neo4j knowledge graph setup

**Risks:**
- Momentum calculation noise → Need smoothing (moving average)
- False positives from bots → Rate-limit and account-quality filtering

**Dependencies:** Phase 2  
**Complexity:** Medium-High (2 engineers, 1 data scientist)  
**Timeline:** 2 weeks  
**Cost:** $0 (compute only)

---

### Phase 4: Virality Prediction (Weeks 7-9)

**Objective:** Build ML model for virality prediction, sentiment analysis, and comprehensive scoring engine.

**Architecture:**
```
[Stories + Features] → [Feature Pipeline] → [XGBoost Model] → [Virality Score]
                                            [Sentiment Model] → [Emotional Score]
                                            [Scoring Engine]  → [All Scores]
```

**Milestones:**
- Week 7: Feature engineering pipeline; collect historical data from Instagram (manual initial dataset)
- Week 8: Train XGBoost model; build SHAP explainability; sentiment analysis (HuggingFace RoBERTa)
- Week 9: Comprehensive scoring engine with all 10+ metrics; model evaluation (target: >85% AUC-ROC)

**Risks:**
- Insufficient historical training data → Start with heuristic-only, add ML in Phase 7-8
- Concept drift as Instagram algorithm changes → Monthly model retraining
- Sentiment model accuracy for sports context → Fine-tune on sports data

**Dependencies:** Phase 3  
**Complexity:** High (2 MLE, 1 data scientist, 1 engineer)  
**Timeline:** 3 weeks  
**Cost:** ~$50-100 (GPU training, OpenAI API for labeling)

---

### Phase 5: Multi-Agent Orchestration (Weeks 10-12)

**Objective:** Implement all 25+ agents with LangChain/LangGraph, agent communication, retry logic, circuit breaker, and memory sharing.

**Architecture:**
```
[Planner Agent] → [Task Queue] → [All Specialized Agents] → [Orchestrator]
                                            ↓
                                   [Memory Manager] → [Neo4j + PostgreSQL]
                                            ↓
                                   [Report Generator]
```

**Milestones:**
- Week 10: Planner Agent, Sports News, Cricket, Football, Esports, Tournament, Match Analysis agents
- Week 11: Social agents (Reddit, X, YouTube, IG, Google Trends); Verification agents (Official, Journalist, Fact Checker)
- Week 12: Analysis agents (Sentiment, Virality, Trend Scoring); Content agents (Recommendation, Caption, Hashtag); Memory Manager; Report Generator; Notification Agent

**Risks:**
- LLM latency in agent decision-making → Use local Llama 3 for simple decisions, GPT-4 for complex
- Agent coordination complexity → Start with sequential orchestration, add parallel later
- Token cost explosion → Implement token budgeting per agent

**Dependencies:** Phase 3, Phase 4  
**Complexity:** High (3-4 engineers)  
**Timeline:** 3 weeks  
**Cost:** ~$300-500/m (LLM API costs for agent orchestration)

---

### Phase 6: Dashboard (Weeks 13-14)

**Objective:** Build production dashboard with live trends, filtering, evidence viewer, heatmap, and athlete tracking.

**Architecture:**
```
[Next.js Frontend] ←→ [FastAPI Backend] ←→ [PostgreSQL + Redis + Typesense]
                          ↕
                     [WebSocket Server (SSE)]
```

**Milestones:**
- Week 13: Next.js project setup with Tailwind; Top 5 stories cards; trend explorer with filters; real-time updates via SSE
- Week 14: Evidence viewer; source explorer; heatmap; athlete/tournament tracker; saved reports; responsive design

**Risks:**
- Real-time data volume → Efficient pagination, lazy loading, React virtualized
- Filter performance → Typesense for full-text search, PostgreSQL indexes

**Dependencies:** Phase 5  
**Complexity:** Medium (2 engineers: 1 frontend, 1 backend)  
**Timeline:** 2 weeks  
**Cost:** $0 (compute only)

---

### Phase 7: Memory System (Week 15)

**Objective:** Implement persistent knowledge graph, entity resolution, story deduplication, and temporal reasoning.

**Architecture:**
```
[Memory Manager Agent]
       ↓
[Entity Resolution] → [Deduplication] → [Graph Update] → [Neo4j + Qdrant]
       ↓
[Temporal Reasoning] → [Trend History] → [PostgreSQL + Redis]
```

**Milestones:**
- Entity resolution pipeline (player/team/tournament name disambiguation)
- Story deduplication with fuzzy matching (MinHash + LSH)
- Knowledge graph update with temporal edges (story → follow-up story)
- Qdrant vector storage for semantic story search

**Risks:**
- Entity resolution accuracy → Multi-stage: exact match → fuzzy → LLM-based
- Graph size growth → Archival policy for stories > 30 days old

**Dependencies:** Phase 5  
**Complexity:** Medium-High (2 engineers)  
**Timeline:** 1 week  
**Cost:** $0 (compute only)

---

### Phase 8: Automated Daily Reports & Feedback Loop (Week 16)

**Objective:** Automated 6 AM daily report, notification system, Instagram performance feedback loop, and model retraining.

**Architecture:**
```
[Celery Beat 6AM] → [Report Generator] → [Notification Agent] → [Slack/Telegram/Email]
                                                    ↓
[Instagram Performance Data] → [Performance Feedback Handler] → [Model Retraining]
                                                    ↓
                                           [Personalization Engine]
```

**Milestones:**
- Celery Beat schedule for 6 AM daily report generation
- Notification Agent (Slack, email, Telegram)
- Performance feedback webhook + analytics
- Initial model retraining with ground truth data
- Personalization engine for time-of-day, sport preference optimization

**Risks:**
- Report generation taking > 30 min → Parallel agent execution, timeouts per agent
- Feedback loop requires manual post-performance entry → Build simple API endpoint; automate later

**Dependencies:** Phase 5, Phase 6, Phase 7  
**Complexity:** Medium (2 engineers)  
**Timeline:** 1 week  
**Cost:** $0 (compute only)

---

## 15. Cost Estimates

### 15.1 MVP (Phases 1-3, basic dashboard, heuristic scoring only)

| Category | Item | Monthly Cost |
|---|---|---|
| Compute | AWS EC2 (t3.medium x 2) | $60 |
| Database | AWS RDS PostgreSQL (db.t3.small) | $30 |
| Cache | AWS ElastiCache Redis (t3.micro) | $15 |
| Storage | AWS S3 (logs, backups) | $5 |
| APIs | NewsAPI Developer | $449 |
| APIs | X API Basic | $100 |
| APIs | Sportmonks Free | $0 |
| LLM | OpenAI (GPT-4o-mini, light usage) | $50 |
| Monitoring | Grafana Cloud Free | $0 |
| Error Tracking | Sentry Free | $0 |
| **Total** | | **~$709/m** |

### 15.2 Growth (All phases, ML model, all agents)

| Category | Item | Monthly Cost |
|---|---|---|
| Compute | AWS ECS (4x t3.large) | $240 |
| Database | AWS RDS PostgreSQL (db.t3.medium) | $60 |
| Graph DB | Neo4j Aura Professional | $65 |
| Vector DB | Qdrant Cloud (1GB) | $25 |
| Cache | AWS ElastiCache Redis (t3.small) | $30 |
| Storage | AWS S3 + EBS | $20 |
| APIs | NewsAPI Developer | $449 |
| APIs | X API Basic | $100 |
| APIs | Sportmonks Pro | $49 |
| APIs | YouTube Data API extra quota | $50 |
| LLM | OpenAI (GPT-4o + GPT-4o-mini) | $400 |
| LLM | Groq (Llama 3 for simple tasks) | $50 |
| Monitoring | Grafana Cloud Pro | $30 |
| Error Tracking | Sentry Team | $30 |
| CI/CD | GitHub Actions (upgrade) | $0 |
| CDN | Cloudflare Pro | $20 |
| **Total** | | **~$1,618/m** |

### 15.3 Production (Scaled, all features, multiple accounts)

| Category | Item | Monthly Cost |
|---|---|---|
| Compute | AWS ECS/K8s (8x t3.xlarge + spot) | $800 |
| Database | AWS RDS PostgreSQL (db.r6g.large multi-AZ) | $300 |
| Graph DB | Neo4j Aura Enterprise | $295 |
| Vector DB | Qdrant Cloud (10GB) | $199 |
| Cache | AWS ElastiCache Redis (r6g.large) | $150 |
| Storage | AWS S3 + EBS | $100 |
| APIs | NewsAPI Business | $999 |
| APIs | X API Pro | $5,000 |
| APIs | Sportmonks Enterprise | $299 |
| APIs | YouTube Data API | $200 |
| APIs | Google Trends (enterprise) | $500 |
| LLM | OpenAI (GPT-4o bulk) | $1,500 |
| LLM | Groq (Llama 3 bulk) | $200 |
| Monitoring | Grafana Cloud Pro | $60 |
| Error Tracking | Sentry Business | $100 |
| CI/CD | GitHub Actions | $0 |
| CDN | Cloudflare Business | $200 |
| Support | 24/7 on-call rotation | - |
| **Total** | | **~$10,802/m** |

---

## 16. Risk Analysis

### 16.1 Risk Matrix

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| API rate limits / source blocking | High | Medium | Multiple fallback sources; caching; distributed scraping |
| LLM hallucination in agent decisions | Medium | High | Fact-checking agent; confidence thresholds; source citations required |
| Instagram algorithm changes | Medium | High | Performance feedback loop; monthly model retraining |
| Insufficient training data for ML | High | Medium | Start with heuristic-only scoring; collect data for 3 months before training |
| Data source goes offline/changes | Medium | High | Monitor source health; alert on failures; maintain fallback sources |
| Token cost overruns | Medium | Medium | Token budgets per agent; local LLM fallback; prompt optimization |
| Knowledge graph complexity | Medium | Medium | Start with minimal schema; iterate based on query patterns |
| Sports data normalization complexity | High | Medium | Adaptable schema; manual override for edge cases |
| Cross-platform correlation false positives | Medium | Medium | Temporal clustering; source credibility weighting |
| Regulatory/compliance (GDPR, platform ToS) | Low | High | No PII storage; respect robots.txt; API ToS compliance |

### 16.2 Fallback Strategy

```
Primary Source Available? → Yes → Use it
                         → No  → Fallback Source Available? → Yes → Use it
                                                            → No  → Cache stale data with warning
                                                                 → Notify operations team
```

---

## 17. Scalability Strategy

### 17.1 Horizontal Scaling Points

| Component | Scaling Strategy | Trigger |
|---|---|---|
| **Ingestors** | Add more worker pods per source type | Queue depth > 1000 |
| **Agents** | Increase Celery worker concurrency | Agent processing latency > 30s |
| **LLM Calls** | Multiple API keys round-robin; local LLM fallback | Rate limit errors |
| **Database** | Read replicas (PostgreSQL); sharding by sport | Query latency > 100ms |
| **Dashboard** | Next.js ISR + CDN caching | Page load > 2s |
| **Vector Search** | Qdrant horizontal sharding | Latency > 50ms |

### 17.2 Database Scaling

- **PostgreSQL:** Read replicas for dashboard queries; partitioning `trend_history` by month; `stories` by sport
- **Neo4j:** Causal clustering for reads; federation for writes
- **Qdrant:** Multi-node with replication factor 2

### 17.3 Caching Strategy

```
Layer 1: Redis (in-memory)
  - Story scores (TTL: 5 min)
  - Trending hashtags (TTL: 15 min)
  - Session data
  - Rate limit counters

Layer 2: CDN (Cloudflare)
  - Dashboard static assets
  - Daily report JSON (TTL: 1 hour)
  - Trending athletes/tournaments (TTL: 15 min)

Layer 3: Database-level
  - Materialized views for daily reports
  - Trend history aggregation tables
```

---

## 18. Monitoring & Observability

### 18.1 Key Metrics

| Category | Metric | Target | Alert |
|---|---|---|---|
| **Pipeline Health** | Stories ingested per hour | > 100/h | < 50/h |
| **Pipeline Health** | Ingestion success rate | > 99% | < 95% |
| **Agent Performance** | Agent execution duration p95 | < 30s | > 60s |
| **Agent Performance** | Agent success rate | > 95% | < 90% |
| **LLM** | Token usage per day | < 10M tokens/d | > 15M tokens/d |
| **LLM** | LLM API cost per day | < $20/d | > $50/d |
| **Score Quality** | Score compute latency | < 5s | > 10s |
| **Dashboard** | Dashboard page load p95 | < 2s | > 4s |
| **Dashboard** | API response time p95 | < 500ms | > 1s |
| **Data Freshness** | Time from event to story in DB | < 15 min | > 30 min |
| **Feedback** | Prediction accuracy (vs actual) | > 80% | < 70% |
| **Infrastructure** | CPU/Memory utilization | < 70% | > 85% |

### 18.2 Dashboard Health Endpoint

```
GET /health

Response:
{
  "status": "healthy|degraded|unhealthy",
  "version": "1.0.0",
  "services": {
    "postgresql": { "status": "healthy", "latency_ms": 2 },
    "redis": { "status": "healthy", "latency_ms": 1 },
    "neo4j": { "status": "healthy", "latency_ms": 5 },
    "qdrant": { "status": "healthy", "latency_ms": 3 },
    "celery": { "status": "healthy", "queue_depth": 12 },
    "openai_api": { "status": "healthy", "remaining_tokens": 4500000 },
    "x_api": { "status": "healthy", "remaining_calls": 250 },
    "newsapi": { "status": "healthy", "remaining_calls": 45 }
  },
  "uptime_seconds": 86400,
  "stories_today": 1450,
  "last_report_generated": "2026-07-05T06:00:00Z"
}
```

### 18.3 Alerting Rules (Prometheus)

```yaml
groups:
  - name: sports-intel-alerts
    rules:
      - alert: HighTokenUsage
        expr: openai_token_usage_daily > 10000000
        for: 1h
        annotations:
          summary: "Daily token usage exceeded 10M"

      - alert: PipelineSlowdown
        expr: rate(stories_ingested_total[30m]) < 50
        for: 5m
        annotations:
          summary: "Story ingestion rate dropped below 50/h"

      - alert: AgentSuccessRateDrop
        expr: rate(agent_failures_total[1h]) / rate(agent_executions_total[1h]) > 0.10
        for: 5m
        annotations:
          summary: "Agent success rate below 90%"

      - alert: DataFreshnessLag
        expr: time() - max(story_collected_timestamp) > 1800
        for: 5m
        annotations:
          summary: "No new stories collected in 30 minutes"

      - alert: HighAPILatency
        expr: api_request_duration_ms > 1000
        for: 5m
        annotations:
          summary: "API response time > 1s"
```

---

## 19. Evaluation Metrics

### 19.1 System Performance Metrics

| Metric | Target | Measurement |
|---|---|---|
| **Precision@5** | > 80% | Of Top 5 recommendations, how many were actually good IG posts? |
| **Recall@10** | > 70% | Of all stories that performed well, how many were in Top 10? |
| **MAP@5** (Mean Avg Precision) | > 75% | Average precision across daily recommendations |
| **nDCG@5** (Normalized Discounted Cumulative Gain) | > 0.85 | Ranking quality (highly ranked highly relevant) |
| **Coverage** | > 80% | % of sports/tournaments with at least 1 story in top 10 weekly |
| **Freshness** | < 30 min avg | Time from event to appearance in dashboard |
| **Diversity** | > 3 sports/day | Unique sports in Top 5 (enforced by diversity constraint) |
| **User Satisfaction** | > 4/5 | Monthly @lets_c_you satisfaction survey |

### 19.2 Business Impact Metrics

| Metric | Target | How to Measure |
|---|---|---|
| **Engagement Rate Increase** | +20% in 3 months | Compare avg engagement before/after using recommendations |
| **Follower Growth Rate** | +15% per month | Instagram analytics |
| **Content Velocity** | 2x increase | Posts created per week using AI recommendations |
| **Time Saved** | 80% reduction | Hours spent on research vs. using the system |
| **ROI** | 3x within 6 months | Value of engagement growth / cost of system |

### 19.3 A/B Testing Framework

```python
def ab_test_recommendations():
    """
    Test AI recommendations vs. manual selection.

    Group A: Posts based on AI recommendation (Top 5 from system)
    Group B: Posts based on traditional manual content selection

    Measure over 2 weeks:
    - Average engagement rate
    - Share rate
    - Follower growth
    - Saves / bookmark rate
    """
    group_a = [ai_recommended_stories for days 1,3,5,7,9,11,13]
    group_b = [manually_selected_stories for days 2,4,6,8,10,12,14]

    # Statistical significance test
    t_stat, p_value = stats.ttest_ind(group_a.engagement_rates, group_b.engagement_rates)

    return {
        'group_a_mean': mean(group_a.engagement_rates),
        'group_b_mean': mean(group_b.engagement_rates),
        'improvement_pct': (mean_a - mean_b) / mean_b * 100,
        'statistically_significant': p_value < 0.05,
        'p_value': p_value
    }
```

---

## 20. Future Features

### 20.1 Phase 9+ Advanced Capabilities

| Feature | Description | Complexity | Timeline |
|---|---|---|---|
| **Predictive Virality** | Predict that Story X will go viral before it does (based on early signals) | High | Month 5 |
| **Instagram Performance Learning** | Full feedback loop: actual post performance → feature engineering → model retraining | Medium | Month 5 |
| **Competitor Tracking** | Monitor 10 similar sports pages; identify content gaps; benchmark against competitors | Medium | Month 6 |
| **Content Opportunity Finder** | "No one is covering X angle of Y story" — NLP-based gap analysis | High | Month 6 |
| **Auto Script Generation** | Generate 60-second Reel narrative from story data | Medium | Month 7 |
| **Auto Reel Storyboard** | Visual storyboard: scene breakdown, timing, text overlays | High | Month 7 |
| **Auto Thumbnail Generation** | Generate optimal thumbnails using vision AI (face detection, text overlay, color optimization) | Medium | Month 7 |
| **Auto Caption Optimization** | A/B test caption variants; learn which styles perform best | Medium | Month 8 |
| **Personalized Recommendations** | Multi-account support: different sports focus per account | Medium | Month 8 |
| **Multi-Language Support** | Hindi, Spanish, Arabic content recommendation | Medium | Month 9 |
| **Real-Time Alerting** | Push notification: "Breaking story in your primary sport — recommended to post now" | Low | Month 9 |
| **Cross-Platform Publishing** | Direct publish to Instagram, Threads, Facebook, YouTube Shorts via API | High | Month 10 |

### 20.2 Architectural Extensions for Future Features

```
Current:
[System] → [Recommendations] → [Human Reviews] → [Posts to Instagram]

Future:
[System] → [Recommendations] → [Auto-Generate Content] → [Human Approves] → [Auto-Publish]

Even further:
[System] → [Monitor Performance] → [Self-Optimize] → [Auto-Publish with Personalized Timing]
```

---

## Appendices

### A. Folder Structure

```
sports-intelligence-agent/
├── README.md
├── SPECIFICATION.md
├── ARCHITECTURE.md
├── DATABASE.md
├── API.md
├── DEPLOYMENT.md
├── docker-compose.yml
├── Dockerfile
├── Makefile
├── pyproject.toml
├── .env.example
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py          # Pydantic settings
│   │   └── agents.yaml          # Agent configurations
│   ├── ingestors/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── rss_ingestor.py
│   │   ├── api_ingestor.py
│   │   ├── social_ingestor.py
│   │   ├── trends_ingestor.py
│   │   ├── scraping_ingestor.py
│   │   └── webhook_ingestor.py
│   ├── normalizers/
│   │   ├── __init__.py
│   │   ├── news_normalizer.py
│   │   ├── social_normalizer.py
│   │   └── trends_normalizer.py
│   ├── dedup/
│   │   ├── __init__.py
│   │   ├── exact_dedup.py
│   │   ├── fuzzy_dedup.py
│   │   └── temporal_dedup.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── planner_agent.py
│   │   ├── sports_news_agent.py
│   │   ├── cricket_agent.py
│   │   ├── football_agent.py
│   │   ├── esports_agent.py
│   │   ├── tournament_agent.py
│   │   ├── match_analysis_agent.py
│   │   ├── breaking_news_agent.py
│   │   ├── official_source_agent.py
│   │   ├── journalist_verification_agent.py
│   │   ├── community_monitoring_agent.py
│   │   ├── instagram_trend_agent.py
│   │   ├── reddit_agent.py
│   │   ├── x_agent.py
│   │   ├── youtube_agent.py
│   │   ├── google_trends_agent.py
│   │   ├── sentiment_analysis_agent.py
│   │   ├── virality_prediction_agent.py
│   │   ├── trend_scoring_agent.py
│   │   ├── content_recommendation_agent.py
│   │   ├── caption_generator.py
│   │   ├── hashtag_generator.py
│   │   ├── fact_checker.py
│   │   ├── memory_manager.py
│   │   ├── report_generator.py
│   │   └── notification_agent.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── story.py
│   │   ├── source.py
│   │   ├── tournament.py
│   │   ├── team.py
│   │   ├── player.py
│   │   ├── scores.py
│   │   └── report.py
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── features.py
│   │   ├── virality_model.py
│   │   ├── sentiment_model.py
│   │   └── trainer.py
│   ├── scoring/
│   │   ├── __init__.py
│   │   ├── virality_score.py
│   │   ├── emotional_score.py
│   │   ├── engagement_score.py
│   │   ├── instagram_score.py
│   │   ├── opportunity_score.py
│   │   └── confidence_score.py
│   ├── memory/
│   │   ├── __init__.py
│   │   ├── neo4j_client.py
│   │   ├── qdrant_client.py
│   │   └── cache.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app
│   │   ├── routes/
│   │   │   ├── stories.py
│   │   │   ├── reports.py
│   │   │   ├── trends.py
│   │   │   ├── tournaments.py
│   │   │   ├── teams.py
│   │   │   ├── players.py
│   │   │   ├── hashtags.py
│   │   │   ├── feedback.py
│   │   │   ├── health.py
│   │   │   └── webhooks.py
│   │   ├── middleware/
│   │   │   ├── auth.py
│   │   │   └── rate_limit.py
│   │   └── schemas/
│   │       ├── story_schema.py
│   │       ├── report_schema.py
│   │       └── feedback_schema.py
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── celery_app.py
│   │   ├── ingestion_tasks.py
│   │   ├── agent_tasks.py
│   │   ├── scoring_tasks.py
│   │   └── report_tasks.py
│   ├── dashboard/
│   │   ├── pages/
│   │   │   ├── index.tsx
│   │   │   ├── explore.tsx
│   │   │   ├── scores.tsx
│   │   │   ├── sources.tsx
│   │   │   ├── evidence.tsx
│   │   │   ├── heatmap.tsx
│   │   │   ├── athletes.tsx
│   │   │   ├── reports.tsx
│   │   │   └── settings.tsx
│   │   ├── components/
│   │   │   ├── StoryCard.tsx
│   │   │   ├── TrendGraph.tsx
│   │   │   ├── SourceList.tsx
│   │   │   ├── ScoreBadge.tsx
│   │   │   ├── Heatmap.tsx
│   │   │   ├── AthleteCard.tsx
│   │   │   ├── Navigation.tsx
│   │   │   └── Layout.tsx
│   │   ├── hooks/
│   │   │   ├── useStories.ts
│   │   │   ├── useTrends.ts
│   │   │   └── useSSE.ts
│   │   └── lib/
│   │       ├── api.ts
│   │       └── types.ts
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── generate_report.py
│   │   ├── test_sources.py
│   │   ├── retrain_model.py
│   │   └── health_check.py
│   └── utils/
│       ├── __init__.py
│       ├── text.py
│       ├── date_utils.py
│       ├── url_utils.py
│       └── rate_limiter.py
├── tests/
│   ├── test_ingestors/
│   ├── test_agents/
│   ├── test_scoring/
│   ├── test_models/
│   ├── test_api/
│   └── test_utils/
├── scripts/
│   ├── seed_data.py
│   ├── migrate_db.py
│   └── deploy.sh
└── docs/
    ├── agents.md
    ├── scoring.md
    ├── data_sources.md
    └── deployment.md
```

### B. Daily Report Generation Schedule (Celery Beat)

```python
from celery.schedules import crontab

beat_schedule = {
    # Generate daily report every day at 6:00 AM
    'generate-daily-report': {
        'task': 'src.tasks.report_tasks.generate_daily_report',
        'schedule': crontab(hour=6, minute=0),
    },
    # Refresh trending data every 15 minutes
    'refresh-trending': {
        'task': 'src.tasks.agent_tasks.refresh_trending',
        'schedule': crontab(minute='*/15'),
    },
    // Ingest news every 5 minutes
    'ingest-news': {
        'task': 'src.tasks.ingestion_tasks.ingest_all_sources',
        'schedule': crontab(minute='*/5'),
    },
    // Retrain model weekly on Sunday at 3 AM
    'retrain-model': {
        'task': 'src.tasks.agent_tasks.retrain_virality_model',
        'schedule': crontab(hour=3, minute=0, day_of_week=0),
    },
}
```

### C. Agent Retry Decorator (Python Implementation)

```python
import asyncio
from functools import wraps
import time
import logging

logger = logging.getLogger(__name__)

def agent_retry(max_retries=3, base_delay=1.0, max_delay=30.0, backoff=2.0):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except (TimeoutError, ConnectionError, RateLimitError) as e:
                    last_exception = e
                    delay = min(base_delay * (backoff ** attempt), max_delay)
                    logger.warning(
                        f"Agent {func.__name__} attempt {attempt + 1}/{max_retries} "
                        f"failed: {e}. Retrying in {delay:.1f}s"
                    )
                    await asyncio.sleep(delay)
            raise last_exception
        return wrapper
    return decorator
```

### D. Circuit Breaker Implementation

```python
class CircuitBreaker:
    def __init__(self, name, failure_threshold=5, cooldown=300, half_open_max=3):
        self.name = name
        self.failure_threshold = failure_threshold
        self.cooldown = cooldown
        self.half_open_max = half_open_max
        self.state = 'closed'  # closed, open, half_open
        self.failure_count = 0
        self.last_failure_time = None
        self.half_open_requests = 0

    async def call(self, func, *args, **kwargs):
        if self.state == 'open':
            if time.time() - self.last_failure_time > self.cooldown:
                self.state = 'half_open'
                self.half_open_requests = 0
            else:
                raise CircuitBreakerOpenError(f"Circuit breaker {self.name} is open")

        try:
            result = await func(*args, **kwargs)
            if self.state == 'half_open':
                self.half_open_requests += 1
                if self.half_open_requests >= self.half_open_max:
                    self.state = 'closed'
                    self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
                logger.error(f"Circuit breaker {self.name} opened after {self.failure_count} failures")
            raise e
```

### E. Sample .env Configuration

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/sports_intel
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
QDRANT_URL=http://localhost:6333

# Cache
REDIS_URL=redis://localhost:6379/0

# LLM
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk_...
ANTHROPIC_API_KEY=sk-ant-...

# Sports APIs
NEWSAPI_KEY=...
SPORTMONKS_API_KEY=...
X_API_KEY=...
X_API_SECRET=...
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
YOUTUBE_API_KEY=...
INSTAGRAM_ACCESS_TOKEN=...

# Monitoring
SENTRY_DSN=...
GRAFANA_API_KEY=...

# Account
INSTAGRAM_HANDLE=lets_c_you
INSTAGRAM_USER_ID=...

# Notification
SLACK_WEBHOOK_URL=...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...

# App
ENVIRONMENT=development
LOG_LEVEL=INFO
SECRET_KEY=...
```

---

*End of Specification Document. This document is implementation-ready for a senior engineering team.*
