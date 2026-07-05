# Architecture Diagrams

## 1. System Architecture Overview

```mermaid
graph TB
    subgraph "Data Sources Layer"
        RSS[RSS Feeds]
        API[REST APIs]
        SOC[Social Platforms]
        TREND[Google Trends]
        WEB[Web Scraping]
    end

    subgraph "Ingestion Layer"
        RI[RSS Ingestor]
        AI[API Ingestor]
        SI[Social Ingestor]
        TI[Trends Ingestor]
        WI[Web Scraper]
        QB[Message Queue<br/>Redis/Celery]
    end

    subgraph "Processing Layer"
        NORM[Normalizer]
        DEDUP[Deduplicator]
        ENT[Entity Extractor]
        ENRICH[Enrichment Pipeline]
    end

    subgraph "Agent Layer"
        PLAN[Planner Agent]
        SPORTS[Sports Agents<br/>Cricket, Football, Esports...]
        SOCAG[Social Agents<br/>Reddit, X, YT, IG]
        ANAL[Analysis Agents<br/>Sentiment, Virality, Scoring]
        VERIF[Verification Agents<br/>Fact Check, Official Source]
        MEM[Memory Manager]
    end

    subgraph "Storage Layer"
        PG[(PostgreSQL<br/>Relational)]
        NEO[(Neo4j<br/>Knowledge Graph)]
        QDR[(Qdrant<br/>Vector Store)]
        RED[(Redis<br/>Cache & Queue)]
    end

    subgraph "API Layer"
        FAST[FastAPI Backend]
        WS[WebSocket/SSE]
    end

    subgraph "Dashboard"
        NXT[Next.js Frontend]
        CHARTS[Recharts Graphs]
        LIVE[Live Updates]
    end

    subgraph "Output"
        RPT[Daily Report]
        NOTIF[Notifications<br/>Slack/Telegram/Email]
        REC[Recommendations]
    end

    RSS --> RI
    API --> AI
    SOC --> SI
    TREND --> TI
    WEB --> WI

    RI --> QB
    AI --> QB
    SI --> QB
    TI --> QB
    WI --> QB

    QB --> NORM
    NORM --> DEDUP
    DEDUP --> ENT
    ENT --> ENRICH

    ENRICH --> PLAN
    PLAN --> SPORTS
    PLAN --> SOCAG
    SPORTS --> ANAL
    SOCAG --> ANAL
    ENRICH --> VERIF
    VERIF --> ANAL
    ANAL --> MEM

    MEM --> PG
    MEM --> NEO
    MEM --> QDR
    MEM --> RED

    ANAL --> FAST
    PG --> FAST
    NEO --> FAST
    QDR --> FAST
    RED --> FAST

    FAST --> WS
    FAST --> RPT
    FAST --> NOTIF
    FAST --> REC

    WS --> NXT
    NXT --> CHARTS
    NXT --> LIVE

    RPT --> NXT
    REC --> NXT
```

## 2. Multi-Agent Communication Flow

```mermaid
sequenceDiagram
    participant C as Celery Beat
    participant P as Planner Agent
    participant SN as Sports News Agent
    participant SA as Social Agents
    participant TA as Trend Analysis
    participant VA as Virality Agent
    participant SC as Scoring Engine
    participant MM as Memory Manager
    participant RG as Report Generator
    participant NA as Notification Agent

    C->>P: Trigger: "Generate Daily Report"
    P->>P: Decompose into tasks

    P->>SN: Task: Collect last 24h sports news
    P->>SA: Task: Collect last 24h social trends

    SN->>SA: Share collected story IDs
    SN->>TA: Pass: Story list for trend analysis
    SA->>TA: Pass: Social engagement data

    TA->>TA: Compute momentum, cross-platform correlation
    TA->>VA: Pass: Scored stories with features

    VA->>VA: Predict virality (ML model)
    VA->>SC: Pass: Predicted scores

    SC->>SC: Compute all composite scores
    SC->>RG: Pass: Fully scored stories

    RG->>MM: Query: Similar past stories for comparison
    MM-->>RG: Return: Historical performance data

    RG->>RG: Select Top 5, generate content angles

    RG->>MM: Store: New recommendations for feedback
    RG->>NA: Send: Daily report

    NA->>NA: Push to Slack, Telegram, email
```

## 3. Data Pipeline Flow

```mermaid
flowchart LR
    subgraph "Collection"
        S1[Source 1]
        S2[Source 2]
        S3[Source N]
    end

    subgraph "Ingestion"
        I1[Ingestor 1]
        I2[Ingestor 2]
        I3[Ingestor N]
    end

    subgraph "Processing"
        N[Normalizer]
        D[Deduplicator]
        E[Entity Extractor]
    end

    subgraph "Storage"
        PG[(PostgreSQL)]
        NEO[(Neo4j)]
        QD[(Qdrant)]
    end

    subgraph "Scoring"
        TS[Trend Score]
        VS[Virality Score]
        ES[Emotional Score]
        IS[Instagram Score]
        OS[Opportunity Score]
    end

    subgraph "Output"
        DR[Daily Report]
        NV[Notification]
    end

    S1 --> I1
    S2 --> I2
    S3 --> I3

    I1 --> N
    I2 --> N
    I3 --> N

    N --> D
    D --> E

    E --> PG
    E --> NEO
    E --> QD

    PG --> TS
    PG --> VS
    PG --> ES
    PG --> IS

    TS --> OS
    VS --> OS
    ES --> OS
    IS --> OS

    OS --> DR
    OS --> NV
```

## 4. Trend Detection Architecture

```mermaid
graph TB
    subgraph "Input Stream"
        NEWS[News Articles]
        SOCIAL[Social Posts]
        SEARCH[Search Trends]
        VIDEO[Video Metrics]
    end

    subgraph "Momentum Engine"
        MW[Sliding Window<br/>15min buckets]
        MV[Mention Velocity<br/>∂mentions/∂t]
        MA[Momentum Acceleration<br/>∂²mentions/∂t²]
    end

    subgraph "Correlation Engine"
        CP[Cross-Platform<br/>Correlation]
        TS[Time Sync<br/>±30min window]
        SC[Source Credibility<br/>Weighting]
    end

    subgraph "Stage Classifier"
        EM[Emerging<br/>1-2 sources]
        GR[Growing<br/>3-5 sources]
        VI[Viral<br/>5+ sources]
        PK[Peak<br/>Max velocity]
        DE[Declining<br/>Negative momentum]
    end

    subgraph "Output"
        TAGS[Trend Tags]
        SCORES[Temporal Scores]
        ALERTS[Breaking Alerts]
    end

    NEWS --> MW
    SOCIAL --> MW
    SEARCH --> MW
    VIDEO --> MW

    MW --> MV
    MV --> MA

    MA --> CP
    NEWS --> CP
    SOCIAL --> CP
    SEARCH --> CP
    VIDEO --> CP

    CP --> TS
    TS --> SC

    SC --> EM
    SC --> GR
    SC --> VI
    SC --> PK
    SC --> DE

    EM --> TAGS
    GR --> TAGS
    VI --> SCORES
    PK --> SCORES
    DE --> ALERTS
```

## 5. Container Architecture

```mermaid
graph TB
    subgraph "Docker Compose / Kubernetes"
        subgraph "Frontend"
            NXT[Next.js<br/>:3000]
        end

        subgraph "Backend"
            API[FastAPI<br/>:8000]
        end

        subgraph "Workers"
            CEL[Celery Worker<br/>x N pods]
            BEAT[Celery Beat<br/>Scheduler]
        end

        subgraph "Databases"
            PG[(PostgreSQL<br/>:5432)]
            NEO[(Neo4j<br/>:7687)]
            QD[(Qdrant<br/>:6333)]
            RD[(Redis<br/>:6379)]
        end

        subgraph "Monitoring"
            PROM[Prometheus<br/>:9090]
            GRA[Grafana<br/>:3001]
            LOKI[Loki<br/>:3100]
        end

        subgraph "Storage"
            S3[S3/MinIO<br/>:9000]
        end
    end

    subgraph "External"
        IG[Instagram API]
        X[X API]
        REDDIT[Reddit API]
        YT[YouTube API]
        GT[Google Trends]
        NEWS[News APIs]
        LLM[OpenAI / Groq]
    end

    NXT --> API
    API --> PG
    API --> NEO
    API --> QD
    API --> RD

    API --> IG
    API --> X
    API --> REDDIT
    API --> YT
    API --> GT
    API --> NEWS
    API --> LLM

    CEL --> API
    CEL --> PG
    CEL --> NEO
    CEL --> QD
    CEL --> RD
    CEL --> IG
    CEL --> X
    CEL --> REDDIT
    CEL --> YT
    CEL --> GT
    CEL --> NEWS
    CEL --> LLM

    BEAT --> CEL

    API --> PROM
    CEL --> PROM
    PG --> PROM
    RD --> PROM

    PROM --> GRA
    LOKI --> GRA
```

## 6. Knowledge Graph Schema

```mermaid
erDiagram
    STORY ||--o{ MENTIONS_PLAYER : mentions
    STORY ||--o{ MENTIONS_TEAM : mentions
    STORY ||--o{ RELATES_TO : relates
    STORY ||--o{ HAS_SOURCE : has
    STORY ||--o{ HAS_HASHTAG : tagged
    STORY ||--o{ MENTIONS_KEYWORD : contains
    STORY ||--o{ FOLLOWED_BY : temporal
    STORY ||--o{ SIMILAR_TO : similar

    PLAYER ||--o{ PLAYS_FOR : represents
    PLAYER ||--o{ PARTICIPATES_IN : competes
    PLAYER ||--o{ SIMILAR_TO : similar

    TEAM ||--o{ COMPETES_IN : participates
    TEAM ||--o{ HAS_PLAYER : has

    TOURNAMENT ||--o{ HAS_TEAM : includes
    TOURNAMENT ||--o{ HAS_PLAYER : includes

    STORY {
        uuid id PK
        string title
        string sport
        string trend_stage
        float momentum
        datetime created_at
    }

    PLAYER {
        uuid id PK
        string name
        string sport
        string country
        string role
        bigint follower_count
    }

    TEAM {
        uuid id PK
        string name
        string sport
        string country
        string short_name
    }

    TOURNAMENT {
        uuid id PK
        string name
        string sport
        string season
        string status
    }

    SOURCE {
        uuid id PK
        string name
        string type
        float credibility
    }

    HASHTAG {
        uuid id PK
        string tag
        float velocity
    }

    KEYWORD {
        uuid id PK
        string word
        float frequency
    }
```
