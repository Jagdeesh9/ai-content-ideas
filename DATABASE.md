# Database Schema Documentation

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    STORIES ||--o{ STORY_SOURCES : has
    STORIES ||--o{ STORY_SCORES : scored
    STORIES ||--o{ PLATFORM_METRICS : tracked
    STORIES ||--o{ STORY_HASHTAGS : tagged
    STORIES ||--o{ TREND_HISTORY : history
    STORIES ||--o{ DAILY_RANKINGS : ranked
    STORIES ||--o{ PERFORMANCE_FEEDBACK : feedback
    STORIES ||--|| TOURNAMENTS : belongs_to

    SOURCES ||--o{ STORY_SOURCES : linked

    TOURNAMENTS ||--o{ STORIES : contains

    TEAMS ||--o{ STORIES : mentioned
    PLAYERS ||--o{ STORIES : mentioned
    TEAMS ||--o{ PLAYERS : has

    HASHTAGS ||--o{ STORY_HASHTAGS : used

    STORIES {
        uuid id PK
        text title
        text summary
        text body
        varchar sport
        uuid tournament_id FK
        varchar trend_stage
        float momentum
        varchar status
        timestamptz created_at
        timestamptz updated_at
        timestamptz published_at
        timestamptz collected_at
        varchar language
    }

    STORY_SOURCES {
        uuid id PK
        uuid story_id FK
        uuid source_id FK
        text source_url
        varchar external_id
        varchar relevance
        timestamptz collected_at
    }

    SOURCES {
        uuid id PK
        varchar name
        varchar type
        varchar platform
        float credibility_score
        boolean is_active
        int rate_limit
        boolean api_key_required
        timestamptz created_at
    }

    STORY_SCORES {
        uuid id PK
        uuid story_id FK
        float virality
        float emotional
        float engagement
        float shareability
        float instagram
        float evergreen
        float competition
        float confidence
        float audience_relevance
        float opportunity
        timestamptz computed_at
    }

    TOURNAMENTS {
        uuid id PK
        varchar name
        varchar sport
        varchar season
        varchar status
        date start_date
        date end_date
        int priority
        timestamptz created_at
    }

    TEAMS {
        uuid id PK
        varchar name
        varchar sport
        varchar short_name
        varchar country
        text logo_url
        varchar instagram_handle
        bigint follower_count
        jsonb metadata
        timestamptz created_at
    }

    PLAYERS {
        uuid id PK
        varchar name
        varchar sport
        varchar country
        uuid team_id FK
        varchar instagram_handle
        bigint follower_count
        varchar role
        jsonb metadata
        timestamptz created_at
    }

    PLATFORM_METRICS {
        uuid id PK
        uuid story_id FK
        varchar platform
        text post_url
        bigint views
        bigint likes
        bigint comments
        bigint shares
        bigint saves
        timestamptz collected_at
    }

    HASHTAGS {
        uuid id PK
        varchar tag UK
        varchar sport
        varchar category
        int current_trending_rank
        float velocity
        timestamptz last_tracked_at
        timestamptz created_at
    }

    STORY_HASHTAGS {
        uuid story_id FK
        uuid hashtag_id FK
        float relevance_score
    }

    DAILY_RANKINGS {
        uuid id PK
        date report_date
        int rank
        uuid story_id FK
        float opportunity_score
        varchar recommendation
        timestamptz created_at
    }

    TREND_HISTORY {
        uuid id PK
        uuid story_id FK
        varchar platform
        int mention_count
        bigint engagement_sum
        float momentum
        timestamptz recorded_at
    }

    PERFORMANCE_FEEDBACK {
        uuid id PK
        uuid story_id FK
        varchar instagram_post_id
        varchar post_type
        text caption
        text[] hashtags_used
        timestamptz posted_at
        bigint views
        bigint likes
        bigint comments
        bigint shares
        bigint saves
        bigint reach
        float engagement_rate
        jsonb predicted_scores
        timestamptz created_at
    }

    SAVED_INSIGHTS {
        uuid id PK
        uuid story_id FK
        text notes
        timestamptz saved_at
    }

    AGENT_LOGS {
        uuid id PK
        uuid trace_id
        varchar agent_name
        varchar action
        varchar status
        int duration_ms
        int tokens_used
        text error_message
        text input_summary
        text output_summary
        timestamptz created_at
    }
```

## 2. Index Strategy

```sql
-- Performance-critical indexes
CREATE INDEX idx_stories_sport_created ON stories(sport, created_at DESC);
CREATE INDEX idx_stories_trend_stage ON stories(trend_stage) WHERE trend_stage IN ('growing', 'viral');
CREATE INDEX idx_stories_status ON stories(status) WHERE status = 'active';
CREATE INDEX idx_stories_sport_tournament ON stories(sport, tournament_id);

CREATE INDEX idx_story_scores_opportunity ON story_scores(opportunity DESC) WHERE opportunity > 70;
CREATE INDEX idx_story_scores_story ON story_scores(story_id);

CREATE INDEX idx_platform_metrics_platform_time ON platform_metrics(platform, collected_at DESC);
CREATE INDEX idx_platform_metrics_story ON platform_metrics(story_id);

CREATE INDEX idx_trend_history_time ON trend_history(recorded_at DESC);
CREATE INDEX idx_trend_history_story_time ON trend_history(story_id, recorded_at);

CREATE INDEX idx_daily_rankings_date ON daily_rankings(report_date DESC, rank);

CREATE INDEX idx_agent_logs_trace ON agent_logs(trace_id);
CREATE INDEX idx_agent_logs_agent_time ON agent_logs(agent_name, created_at DESC);
CREATE INDEX idx_agent_logs_status ON agent_logs(status) WHERE status IN ('failure', 'timeout');

CREATE INDEX idx_performance_feedback_posted ON performance_feedback(posted_at DESC);
CREATE INDEX idx_performance_feedback_story ON performance_feedback(story_id);

-- Full-text search index
CREATE INDEX idx_stories_fts ON stories USING GIN(to_tsvector('english', title || ' ' || COALESCE(summary, '')));

-- Partial indexes for common queries
CREATE INDEX idx_stories_recent_active ON stories(created_at DESC)
    WHERE status = 'active' AND collected_at > NOW() - INTERVAL '24 hours';

CREATE INDEX idx_stories_breaking ON stories(created_at DESC)
    WHERE trend_stage IN ('emerging', 'growing') AND status = 'active';
```

## 3. Partitioning Strategy

```sql
-- Partition trend_history by month
CREATE TABLE trend_history (
    id UUID NOT NULL,
    story_id UUID NOT NULL,
    platform VARCHAR(50),
    mention_count INT,
    engagement_sum BIGINT,
    momentum FLOAT,
    recorded_at TIMESTAMPTZ NOT NULL
) PARTITION BY RANGE (recorded_at);

CREATE TABLE trend_history_2026_07 PARTITION OF trend_history
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');
CREATE TABLE trend_history_2026_08 PARTITION OF trend_history
    FOR VALUES FROM ('2026-08-01') TO ('2026-09-01');
-- ... monthly partitions

-- Partition stories by month of collected_at
CREATE TABLE stories (
    id UUID NOT NULL,
    -- ... other columns
    collected_at TIMESTAMPTZ NOT NULL
) PARTITION BY RANGE (collected_at);

CREATE TABLE stories_2026_07 PARTITION OF stories
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');
```

## 4. Data Retention Policy

| Table | Retention | Cleanup Strategy |
|---|---|---|
| stories | 90 days active, 1 year total | Archive to S3 as Parquet; soft-delete after 90d; hard-delete after 1y |
| story_scores | 90 days | Cascade delete with stories |
| trend_history | 6 months | Partition drop; summarized daily aggregates kept forever |
| platform_metrics | 90 days | Aggregate into hourly summaries; drop raw data |
| agent_logs | 30 days | Drop partitions older than 30d |
| performance_feedback | Forever | Training data; never delete |
| daily_rankings | Forever | Historical record; never delete |

## 5. Materialized Views

```sql
-- Daily sport performance summary
CREATE MATERIALIZED VIEW mv_daily_sport_summary AS
SELECT
    DATE(s.created_at) as report_date,
    s.sport,
    COUNT(DISTINCT s.id) as story_count,
    AVG(sc.opportunity) as avg_opportunity,
    MAX(sc.opportunity) as max_opportunity,
    AVG(sc.virality) as avg_virality,
    AVG(sc.emotional) as avg_emotional,
    SUM(pm.views) as total_views,
    SUM(pm.likes) as total_likes
FROM stories s
LEFT JOIN story_scores sc ON s.id = sc.story_id
LEFT JOIN platform_metrics pm ON s.id = pm.story_id
WHERE s.status = 'active'
GROUP BY DATE(s.created_at), s.sport
WITH DATA;

REFRESH MATERIALIZED VIEW mv_daily_sport_summary;

-- Trending athletes (last 24h)
CREATE MATERIALIZED VIEW mv_trending_athletes AS
SELECT
    p.id,
    p.name,
    p.sport,
    p.follower_count,
    COUNT(DISTINCT s.id) as story_count,
    SUM(
        CASE WHEN s.trend_stage IN ('viral', 'growing') THEN 1 ELSE 0 END
    ) as viral_story_count,
    AVG(sc.opportunity) as avg_opportunity
FROM players p
JOIN story_entities se ON p.id = se.entity_id AND se.entity_type = 'player'
JOIN stories s ON se.story_id = s.id
JOIN story_scores sc ON s.id = sc.story_id
WHERE s.created_at > NOW() - INTERVAL '24 hours'
GROUP BY p.id, p.name, p.sport, p.follower_count
ORDER BY avg_opportunity DESC
LIMIT 50
WITH DATA;
```
