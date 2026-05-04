# FastAPI Blog API

A **complete, production-ready REST API** built with FastAPI, covering all
fundamental patterns you need to build professional APIs.

## What's included

| Feature | Tool / Pattern |
|---|---|
| Fast HTTP framework | FastAPI |
| Auto Swagger / ReDoc docs | FastAPI built-in |
| ORM & CRUD | SQLAlchemy 2.0 |
| Database migrations | Alembic |
| Data validation & serialisation | Pydantic v2 |
| JWT authentication | python-jose |
| Password hashing | passlib / bcrypt |
| Modular routing | `APIRouter` |
| Custom exceptions & status codes | `HTTPException` subclasses |
| Model relationships | SQLAlchemy `relationship()` |
| API metadata & tags | FastAPI `openapi_tags` |
| Linting + formatting | Ruff |
| Static type checking | Mypy |
| Tests | pytest + httpx |
| Coverage | pytest-cov |
| Git hooks | pre-commit |

---

## Project structure

```
fastapi-blog-api/
├── app/
│   ├── main.py            ← FastAPI app, metadata, exception handlers, routers
│   ├── config.py          ← Pydantic-settings (reads .env)
│   ├── database.py        ← SQLAlchemy engine, session, Base
│   ├── dependencies.py    ← Reusable FastAPI dependencies (get_db, get_current_user)
│   ├── core/
│   │   ├── security.py    ← JWT creation/decoding, password hashing
│   │   └── exceptions.py  ← Custom HTTPException subclasses
│   ├── models/            ← SQLAlchemy ORM models (User, Post, Comment)
│   ├── schemas/           ← Pydantic request / response schemas
│   ├── crud/              ← DB operations: create, read, update, delete
│   └── routers/           ← Route handlers split by resource
├── tests/
│   ├── conftest.py        ← In-memory SQLite fixtures, TestClient
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_posts.py
│   └── test_comments.py
├── alembic/               ← Migration scripts
├── alembic.ini
├── pyproject.toml         ← Ruff, Mypy, pytest config
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

---

## Docker (recommended)

### One-command start

```bash
docker compose up --build
```

Then open:
- **Swagger UI** → http://localhost:8000/docs
- **ReDoc** → http://localhost:8000/redoc

Alembic migrations run automatically before the server starts.
The SQLite database is stored in a named Docker volume (`blog_data`) so it
survives container restarts.

### Common Docker commands

```bash
# Build only
docker build -t fastapi-blog-api .

# Run in background
docker compose up -d

# View logs
docker compose logs -f

# Stop and remove containers (keep the volume)
docker compose down

# Stop and remove everything including the database volume
docker compose down -v
```

### Switch to PostgreSQL

Uncomment the `db` service block in [docker-compose.yml](docker-compose.yml)
and change the `DATABASE_URL` environment variable:

```yaml
DATABASE_URL: "postgresql+psycopg2://bloguser:blogpassword@db:5432/blogdb"
```

Then also add `psycopg2-binary` to [requirements.txt](requirements.txt).

---

## Quick start (without Docker)

```bash
# 1. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS

# 2. Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 3. Configure environment
copy .env.example .env        # Windows
# cp .env.example .env        # Linux / macOS
# Edit .env — at minimum change SECRET_KEY

# 4. Start the server
uvicorn app.main:app --reload
```

Then open:
- **Swagger UI** → http://localhost:8000/docs
- **ReDoc** → http://localhost:8000/redoc

---

## API endpoints

### Authentication
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/auth/login` | — | Login → JWT token |

### Users
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/users/` | — | Register |
| `GET` | `/api/v1/users/` | ✅ | List users |
| `GET` | `/api/v1/users/me` | ✅ | Current user |
| `GET` | `/api/v1/users/{id}` | ✅ | Get user |
| `PUT` | `/api/v1/users/{id}` | ✅ | Update user (own or superuser) |
| `DELETE` | `/api/v1/users/{id}` | ✅ | Delete user (own or superuser) |

### Posts
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/posts/` | ✅ | Create post |
| `GET` | `/api/v1/posts/` | — | List posts |
| `GET` | `/api/v1/posts/{id}` | — | Get post |
| `PUT` | `/api/v1/posts/{id}` | ✅ | Update post (owner only) |
| `DELETE` | `/api/v1/posts/{id}` | ✅ | Delete post (owner only) |

### Comments
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/posts/{post_id}/comments/` | ✅ | Create comment |
| `GET` | `/api/v1/posts/{post_id}/comments/` | — | List comments |
| `PUT` | `/api/v1/posts/{post_id}/comments/{id}` | ✅ | Update comment (owner only) |
| `DELETE` | `/api/v1/posts/{post_id}/comments/{id}` | ✅ | Delete comment (owner only) |

---

## Authentication flow

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret123"}'

# 2. Login (form data — OAuth2 spec)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -F "username=alice" -F "password=secret123"
# → {"access_token": "eyJ...", "token_type": "bearer"}

# 3. Use token
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer eyJ..."
```

---

## Running tests

```bash
pytest                                  # all tests
pytest -v                               # verbose
pytest --cov=app                        # with coverage
pytest --cov=app --cov-report=html      # HTML report → htmlcov/index.html
```

---

## Code quality

```bash
ruff check .           # lint
ruff check . --fix     # lint + auto-fix
ruff format .          # format
mypy app/              # type checking
```

---

## Database migrations (Alembic)

```bash
# Auto-generate a migration from model changes
alembic revision --autogenerate -m "add table xyz"

# Apply all pending migrations
alembic upgrade head

# Roll back one migration
alembic downgrade -1
```

> **Note:** The app uses `Base.metadata.create_all()` on startup for development
> convenience. Switch to `alembic upgrade head` in production.

---

## Data model relationships

```
User 1──* Post 1──* Comment
User 1──*──────────────────* Comment
```

- A **User** has many **Posts** and many **Comments**
- A **Post** has many **Comments** and belongs to a **User**
- A **Comment** belongs to a **User** and a **Post**
