# Butterbot AI Research - Technology Stack

**Last Updated:** September 2024
**Maintained by:** Engineering Team

## Overview

This document describes the technology stack powering Butterbot's products and infrastructure.

## Machine Learning

### Frameworks
- **PyTorch 2.0.1** (primary ML framework)
  - Note: CVE-2024-31580 identified, upgrade to 2.1.0 planned
  - Used across ATLAS, BRIDGE, CASCADE, PRISM
- **Hugging Face Transformers 4.28.1**
  - Model hub for pre-trained models
  - Custom model development
- **TorchServe 0.7.1** (model serving)

### Training Infrastructure
- **Compute:** AWS EC2 (p4d.24xlarge with A100 GPUs)
- **Orchestration:** Kubernetes 1.26
- **Experiment Tracking:** Weights & Biases
- **Data:** S3 for datasets, EFS for shared storage

### Key Models
- Transformer-based (Vaswani et al., 2017, arXiv:1706.03762)
- BERT variants (Devlin et al., 2018, arXiv:1810.04805)
- Vision Transformers (Dosovitskiy et al., 2020, arXiv:2010.11929)
- Custom ATLAS architecture (patented)

## Backend Services

### Languages
- **Python 3.10** (primary)
- **Go 1.20** (high-performance services)
- **TypeScript/Node.js** (API gateways)

### Frameworks
- **FastAPI 0.95.1** (Python APIs)
- **Gin** (Go web framework)
- **Express.js** (Node services)

### Databases
- **PostgreSQL 14** (primary datastore)
  - Customer data, metadata
  - References: Postgres open-source project
- **Redis 7.0** (caching, queues)
  - Session management
  - Job queues for async processing
- **Elasticsearch 8.x** (search, analytics)

### Message Queues
- **AWS SQS** (async job processing)
- **Redis Streams** (real-time events)

## Frontend

### Web Applications
- **React 18** (UI framework)
- **Next.js 13** (web framework)
- **TypeScript 5.0**
- **Tailwind CSS** (styling)

### Dashboard & Admin
- **React Admin** (admin interface)
- **Recharts** (data visualization)

## Infrastructure

### Cloud Platform
- **AWS** (primary cloud provider)
- Multi-region deployment (us-west-2, us-east-1)

### Container Orchestration
- **Kubernetes 1.26**
- **Helm** (package management)
- **ArgoCD** (GitOps deployments)

### CI/CD
- **GitHub Actions** (CI/CD pipelines)
- **Docker** (containerization)
- **Terraform** (infrastructure as code)

### Monitoring & Observability
- **Prometheus** (metrics)
- **Grafana** (dashboards)
- **ELK Stack** (logging)
  - Elasticsearch, Logstash, Kibana
- **Sentry** (error tracking)
- **DataDog** (APM)

## Security

### Authentication & Authorization
- **Auth0** (identity management)
- **JWT** (API authentication)
- **OAuth 2.0** (third-party integrations)

### Secrets Management
- **AWS Secrets Manager**
- **HashiCorp Vault** (planned migration)

### Compliance
- **SOC 2 Type II** (in progress)
- **GDPR** compliant
- **HIPAA** readiness (2025 goal)

## SDKs & Client Libraries

### Official SDKs
- **Python SDK** (most popular)
  - Published on PyPI: `butterbot`
  - GitHub: github.com/butterbotai/python-sdk
- **JavaScript/TypeScript SDK**
  - Published on NPM: `@butterbot/api`
- **Go SDK**
  - GitHub: github.com/butterbotai/go-sdk

### API Standards
- **REST** (primary API style)
- **OpenAPI 3.0** (API documentation)
- **GraphQL** (planned for 2025)

## Development Tools

### Code Quality
- **Black** (Python formatting)
- **Pylint, Flake8** (Python linting)
- **ESLint** (JavaScript linting)
- **Prettier** (JS/TS formatting)
- **mypy** (Python type checking)

### Testing
- **pytest** (Python unit tests)
- **Jest** (JavaScript tests)
- **Locust** (load testing)
- **Playwright** (E2E testing)

### Version Control
- **Git** (GitHub Enterprise)
- **Trunk-based development**
- **Feature flags** (LaunchDarkly)

## Data Processing

### ETL & Pipelines
- **Apache Airflow** (workflow orchestration)
- **dbt** (data transformation)
- **Pandas, Polars** (data processing)

### Vector Databases
- **Pinecone** (production vector search)
- **FAISS** (development/testing)
- **Weaviate** (evaluation)

## Third-Party Services

### AI/ML Services (Evaluation)
- OpenAI API (benchmarking)
- Anthropic Claude API (benchmarking)
- Cohere (embeddings)

### Communication
- **SendGrid** (email)
- **Twilio** (SMS, phone)
- **Slack API** (internal notifications)

### Payment Processing
- **Stripe** (billing & subscriptions)

## Related Technologies

Our stack builds on industry-standard open-source projects:
- Transformer architecture (Vaswani et al., arXiv:1706.03762)
- PyTorch deep learning framework
- Hugging Face model hub
- LangChain (RAG applications)
- Many others in the ecosystem

---

**Document Owner:** Engineering Leadership
**Last Review:** September 2024
**Next Review:** March 2025