# Kaitab Backend Service

Welcome to the **Kaitab** backend codebase — a high-performance REST API built with **FastAPI**, **SQLModel / SQLAlchemy**, and **PostgreSQL**. The platform incorporates AI-powered book processing and content generation via Google GenAI (Gemini), payment processing with Stripe, background task scheduling, realtime feeds, notifications, and file management.

---

## 🏗️ Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.11+)
- **ORM & Database**: [SQLModel](https://sqlmodel.tiangolo.com/) / [SQLAlchemy](https://www.sqlalchemy.org/) with [PostgreSQL](https://www.postgresql.org/) (Cloud SQL / Supabase)
- **Migrations**: [Alembic](https://alembic.sqlalchemy.org/)
- **AI & LLM Services**: [Google GenAI (Gemini SDK)](https://ai.google.dev/)
- **Caching & KV Store**: [Upstash Redis](https://upstash.com/)
- **Payments & Subscriptions**: [Stripe](https://stripe.com/)
- **Containerization & Deployment**: Docker, Google Cloud Run (`deploy.sh`)

---

## 📁 Repository Structure

```text
backend/
├── alembic.ini              # Alembic migration configuration
├── Dockerfile               # Docker container configuration
├── deploy.sh                # Automated GCP Cloud Run deployment script
├── requirements.txt         # Python dependency manifest
├── .env.example             # Template for required environment variables
├── .gitignore               # Git ignore rules for secrets and build artifacts
├── migrations/              # Alembic database revision scripts
├── app/
│   ├── main.py              # Application entrypoint & FastAPI initialization
│   ├── core/                # Core configurations, database engine, & middleware
│   │   ├── config.py        # Centralized environment variable loader
│   │   ├── database.py      # Database session & engine setup
│   │   ├── middleware.py    # CORS & custom request middlewares
│   │   └── lifespan.py      # App lifecycle hooks & background schedulers
│   └── features/            # Feature-based modular structure
│       ├── auth/            # Authentication, JWT handling, OTP & security
│       ├── authors/         # Author profile management & expertise
│       ├── books/           # Book processing, extraction & chapter AI operations
│       ├── cortex/          # AI feed generation, article automation & LLM engine
│       ├── feed/            # Aggregated activity & content feeds
│       ├── feedback/        # User feedback & issue reports
│       ├── files/           # GCP/Supabase file storage integration
│       ├── mail/            # Email notifications & SMTP/API service
│       ├── notifications/   # User notification triggers & updates
│       ├── posts/           # Author posts, interactions & comments
│       ├── subscriptions/   # Stripe monetization & creator subscriptions
│       ├── topics/          # Topic discovery & taxonomy
│       └── users/           # User management & account settings
└── tests/                   # Integration and utility tests
```

---

## 🔒 Security & Environment Secrets

> **IMPORTANT SECURITY POLICY**
> - **Never commit secret keys, API keys, passwords, or service account credentials into this repository.**
> - All sensitive values **must** be supplied via environment variables (`.env`, `.gcp.env`, or environment secret managers).
> - Files matching `.env*`, `*.env`, `service-account*.json`, `*.key`, `*.pem` are strictly ignored by `.gitignore`.

### Setting Up Environment Variables

1. Copy the example environment template:
   ```bash
   cp .env.example .env
   ```
2. Populate `.env` with your environment-specific secrets and settings:
   - **Database Connection**: Configured via `LOCAL_DB_*`, `GCLOUD_DB_*`, or `SUPABASE_DB_*`.
   - **JWT Tokens**: Set strong random strings for `JWT_SECRET_KEY` and `JWT_REFRESH_SECRET_KEY`.
   - **Google GenAI**: Provide your key under `GOOGLE_AI_API_KEY`.
   - **Stripe**: Provide `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`.
   - **Upstash Redis**: Set `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`.

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+** installed
- **PostgreSQL** database (Local instance, Google Cloud SQL, or Supabase)

### 1. Installation

Create and activate a virtual environment, then install the dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Linux/macOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Migrations

Apply the database schema using Alembic:

```bash
# Run pending migrations
alembic upgrade head
```

To create a new database revision after updating models:

```bash
alembic revision --autogenerate -m "Describe database schema change"
```

### 3. Running Locally

Start the local development server with FastAPI CLI or Uvicorn:

```bash
# Option A: FastAPI CLI
fastapi run app/main.py --reload --port 8000

# Option B: Uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Once running, interactive API documentation is accessible at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🚢 Deployment

### Google Cloud Run

Deployments to GCP Cloud Run can be executed using `deploy.sh`:

1. Ensure Google Cloud SDK (`gcloud`) and Docker are installed and authorized.
2. Configure `.gcp.env` with target GCP settings (`CLOUD_SERVICE_NAME`, `CLOUD_REGION`, `CLOUD_PROJECT_ID`).
3. Run the deployment script:
   ```bash
   bash deploy.sh
   ```

### Docker Containerization

To build and run the Docker container locally:

```bash
# Build image
docker build -t kaitab-backend .

# Run container with environment file
docker run -p 8000:8000 --env-file .env kaitab-backend
```

---

## 🛡️ Code Guidelines & Security Best Practices

1. **Environment Variables**: Always retrieve configurations via `app/core/config.py` using `os.getenv()`.
2. **Database Sessions**: Always utilize dependency injection for DB sessions (`get_db` / `AsyncSession`).
3. **Pydantic / SQLModel Schemas**: Keep domain schemas under respective feature directories (`app/features/<feature>/schemas.py`).

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

