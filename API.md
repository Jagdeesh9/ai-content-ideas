# API Specification

## Base URL

- **Development:** `http://localhost:8000/v1`
- **Production:** `https://api.sports-intel.internal/v1`

## Authentication

All API requests require `X-API-Key` header for internal services. Webhook endpoints use HMAC-SHA256 signature verification.

## Endpoints

### Health

```http
GET /v1/health
Response: { "status": "healthy", "services": { ... }, "uptime": 86400 }
```

### Stories

```http
GET /v1/stories
  Query: ?sport=cricket&tournament_id=uuid&trend_stage=viral&status=active
         &limit=20&offset=0&sort_by=created_at&sort_order=desc
         &from=2026-07-04T00:00:00Z&to=2026-07-05T00:00:00Z
  Response: { "data": [Story], "pagination": { "total": 150, "limit": 20, "offset": 0 } }

GET /v1/stories/{id}
  Response: { "data": Story, "scores": StoryScores, "sources": [Source] }

POST /v1/stories/search
  Body: { "query": "Kohli century WTC final", "sport": "cricket", "limit": 10 }
  Response: { "data": [Story with relevance_score] }

GET /v1/stories/{id}/scores
  Response: { "data": StoryScores }

GET /v1/stories/{id}/sources
  Response: { "data": [StorySource with evidence] }

GET /v1/stories/{id}/timeline
  Query: ?granularity=15m
  Response: { "data": [TimelinePoint] }

GET /v1/stories/{id}/evidence
  Response: {
    "sources": [Source],
    "community_sentiment": { "positive": 0.78, "negative": 0.08, "neutral": 0.14 },
    "key_quotes": ["..."],
    "statistics": ["..."],
    "images": ["url"],
    "videos": ["url"],
    "trending_hashtags": ["#..."]
  }
```

### Daily Reports

```http
GET /v1/daily-report
  Response: { "data": DailyReport }

GET /v1/daily-report/{date}
  Example: /v1/daily-report/2026-07-05
  Response: { "data": DailyReport }

POST /v1/reports/generate
  Response: { "task_id": "uuid", "status": "processing" }
```

### Trends

```http
GET /v1/trends/live
  Response: SSE stream of { "stories": [Story with scores], "timestamp": "..." }

GET /v1/trends/heatmap
  Query: ?sport=cricket&from=24h
  Response: { "data": [{ "hour": 0, "sport": "cricket", "count": 12, "avg_virality": 72 }] }

GET /v1/trends/emerging
  Response: { "data": [Story with low competition score] }
```

### Tournaments

```http
GET /v1/tournaments
  Query: ?sport=cricket&status=active
  Response: { "data": [Tournament] }

GET /v1/tournaments/{id}
  Response: { "data": Tournament, "stories_count": 24 }

GET /v1/tournaments/active
  Response: { "data": [Tournament] }
```

### Teams & Players

```http
GET /v1/teams?sort_by=trending
GET /v1/teams/{id}?include=stories,players
GET /v1/players?sort_by=follower_count
GET /v1/players/{id}?include=stories,team
```

### Hashtags & Keywords

```http
GET /v1/hashtags/trending?limit=20
  Response: { "data": [{ "tag": "#Kohli", "velocity": 8.5, "rank": 1 }] }

GET /v1/keywords/trending?limit=20
  Response: { "data": [{ "keyword": "Kohli", "velocity": 9.2 }] }
```

### Performance Feedback

```http
POST /v1/performance/feedback
  Body: {
    "story_id": "uuid",
    "instagram_post_id": "...",
    "post_type": "reel",
    "caption": "...",
    "hashtags_used": ["#Kohli"],
    "posted_at": "2026-07-05T18:00:00Z",
    "views": 50000,
    "likes": 8500,
    "comments": 420,
    "shares": 1800,
    "saves": 920,
    "reach": 120000
  }

GET /v1/performance/analytics
  Query: ?from=2026-06-01&to=2026-07-05&sport=cricket
  Response: {
    "avg_engagement_rate": 0.042,
    "best_performing_sports": [{"sport": "cricket", "avg_engagement": 0.058}],
    "prediction_accuracy": 0.82,
    "recommendations_followed": 45,
    "total_recommendations": 55
  }
```

### Webhooks

```http
POST /v1/webhooks/instagram/performance
  Headers: X-Signature: sha256-hmac
  Body: { ... performance data ... }
```
