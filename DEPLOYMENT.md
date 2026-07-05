# Deployment Guide

## 1. Infrastructure Overview

| Environment | Purpose | Spec |
|---|---|---|
| **Development** | Local testing | Docker Compose on dev machine |
| **Staging** | Integration testing | Single node Docker Compose |
| **Production** | Live system | AWS ECS Fargate / EKS |

## 2. Docker Compose (Development)

```yaml
version: '3.8'
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: sports_intel
      POSTGRES_USER: sports
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pg_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  neo4j:
    image: neo4j:5-community
    environment:
      NEO4J_AUTH: neo4j/${NEO4J_PASSWORD}
    ports:
      - "7474:7474"
      - "7687:7687"
    volumes:
      - neo4j_data:/data

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage

  api:
    build: .
    command: uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      - postgres
      - redis
      - neo4j
      - qdrant

  celery_worker:
    build: .
    command: celery -A src.tasks.celery_app worker --loglevel=info --concurrency=4
    env_file: .env
    depends_on:
      - redis
      - postgres

  celery_beat:
    build: .
    command: celery -A src.tasks.celery_app beat --loglevel=info
    env_file: .env
    depends_on:
      - redis

  dashboard:
    build: ./src/dashboard
    ports:
      - "3000:3000"
    env_file: .env
    depends_on:
      - api

  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  pg_data:
  neo4j_data:
  qdrant_data:
  grafana_data:
```

## 3. Production Deployment (AWS)

### Architecture

```mermaid
graph TB
    subgraph "AWS Cloud"
        subgraph "Networking"
            CF[CloudFront CDN]
            ALB[Application Load Balancer]
        end

        subgraph "ECS Fargate"
            API_SVC[API Service<br/>2x t3.large]
            CEL_SVC[Celery Worker<br/>4x t3.large]
            BEAT_SVC[Celery Beat<br/>1x t3.small]
        end

        subgraph "Databases"
            RDS[(RDS PostgreSQL<br/>db.r6g.large)]
            ES[(ElastiCache Redis<br/>r6g.large)]
            NEO4J[(Neo4j Aura<br/>Professional)]
            QDR[(Qdrant Cloud<br/>1GB)]
        end

        subgraph "Storage"
            S3[S3 Bucket<br/>logs + backups + models]
        end

        subgraph "Monitoring"
            CW[CloudWatch]
            PROM[Prometheus<br/>Sidecar]
        end
    end

    subgraph "External"
        IG[Instagram]
        X[X/Twitter]
        YT[YouTube]
        GT[Google Trends]
        NEWS[News APIs]
        LLM[OpenAI]
    end

    CF --> ALB
    ALB --> API_SVC
    API_SVC --> RDS
    API_SVC --> ES
    API_SVC --> NEO4J
    API_SVC --> QDR
    API_SVC --> S3

    CEL_SVC --> RDS
    CEL_SVC --> ES
    CEL_SVC --> NEO4J
    CEL_SVC --> QDR
    CEL_SVC --> S3

    API_SVC --> IG
    API_SVC --> X
    API_SVC --> YT
    CEL_SVC --> GT
    CEL_SVC --> NEWS
    API_SVC --> LLM
    CEL_SVC --> LLM

    API_SVC --> CW
    CEL_SVC --> CW
    PROM --> CW
```

### Terraform Snippet

```hcl
# ECS Fargate Service
resource "aws_ecs_service" "api" {
  name            = "sports-intel-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = aws_subnet.private[*].id
    security_groups = [aws_security_group.api.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 8000
  }
}

# RDS PostgreSQL
resource "aws_db_instance" "postgres" {
  engine         = "postgres"
  engine_version = "16"
  instance_class = "db.r6g.large"
  db_name        = "sports_intel"
  username       = "sports"
  password       = var.db_password
  storage_type   = "gp3"
  allocated_storage = 100
  multi_az       = true
  backup_retention_period = 30
  deletion_protection = true
}

# ElastiCache Redis
resource "aws_elasticache_replication_group" "redis" {
  replication_group_description = "Sports Intel Redis"
  engine                        = "redis"
  engine_version                = "7.x"
  node_type                     = "cache.r6g.large"
  num_cache_clusters            = 2
  automatic_failover_enabled    = true
}
```

## 4. CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install poetry && poetry install
      - run: poetry run pytest tests/
      - run: poetry run mypy src/

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_ROLE }}
      - run: aws ecr get-login-password | docker login --username AWS --password-stdin ${{ secrets.ECR_REGISTRY }}
      - run: docker build -t sports-intel-api:${{ github.sha }} .
      - run: docker push ${{ secrets.ECR_REGISTRY }}/sports-intel-api:${{ github.sha }}
      - run: aws ecs update-service --cluster sports-intel --service api --force-new-deployment
```

## 5. Monitoring Dashboard (Grafana)

Pre-built dashboards:

1. **Pipeline Health:** Ingestion rates, source status, queue depths
2. **Agent Performance:** Success rates, latencies, token usage per agent
3. **LLM Costs:** Daily/monthly cost breakdown, tokens by model
4. **Stories Overview:** Daily story counts by sport, trend stage distribution
5. **Scoring Distribution:** Histogram of opportunity scores, score trends
6. **Instagram Performance:** Engagement rates, prediction accuracy, top sports
