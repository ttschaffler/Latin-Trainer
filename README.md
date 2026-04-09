# Expense Tracker AI

AI-powered expense tracking API with smart categorization, spending insights, and natural language expense parsing — built with FastAPI, SQLAlchemy, and the Anthropic Claude API.

## Features

- **Expense CRUD** — Create, read, update, and delete expenses with filtering by category and date range
- **Category Management** — Organize expenses with customizable categories (10 defaults included)
- **AI Categorization** — Automatically categorize expenses using Claude
- **Spending Insights** — Get AI-generated summaries, trends, and recommendations from your spending data
- **Natural Language Parsing** — Describe expenses in plain text and let AI extract structured data
- **Interactive API Docs** — Swagger UI at `/docs`

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive documentation.

## API Endpoints

### Expenses

| Method   | Endpoint                     | Description                        |
|----------|------------------------------|------------------------------------|
| `POST`   | `/api/v1/expenses/`          | Create an expense                  |
| `GET`    | `/api/v1/expenses/`          | List expenses (with filters)       |
| `GET`    | `/api/v1/expenses/{id}`      | Get a single expense               |
| `PATCH`  | `/api/v1/expenses/{id}`      | Update an expense                  |
| `DELETE` | `/api/v1/expenses/{id}`      | Delete an expense                  |

### Categories

| Method   | Endpoint                       | Description            |
|----------|--------------------------------|------------------------|
| `POST`   | `/api/v1/categories/`          | Create a category      |
| `GET`    | `/api/v1/categories/`          | List all categories    |
| `GET`    | `/api/v1/categories/{id}`      | Get a single category  |
| `PATCH`  | `/api/v1/categories/{id}`      | Update a category      |
| `DELETE` | `/api/v1/categories/{id}`      | Delete a category      |

### AI Features

| Method | Endpoint                       | Description                          |
|--------|--------------------------------|--------------------------------------|
| `POST` | `/api/v1/ai/categorize`        | AI-categorize expenses by ID         |
| `GET`  | `/api/v1/ai/insights`          | Get AI spending insights             |
| `POST` | `/api/v1/ai/parse-expenses`    | Parse free-text into expenses        |

## Examples

### Create an expense with auto-categorization

```bash
curl -X POST http://localhost:8000/api/v1/expenses/ \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 45.99,
    "description": "Weekly grocery run at Whole Foods",
    "merchant": "Whole Foods",
    "date": "2026-04-09T12:00:00",
    "auto_categorize": true
  }'
```

### Parse expenses from natural language

```bash
curl -X POST http://localhost:8000/api/v1/ai/parse-expenses \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Spent $12.50 on lunch at Chipotle yesterday, $45 on gas at Shell, and $120 on new running shoes from Nike"
  }'
```

## Running Tests

```bash
pytest tests/ -v
```

## Tech Stack

- **FastAPI** — async web framework
- **SQLAlchemy 2.0** — ORM with mapped column syntax
- **SQLite** — default database (swap via `DATABASE_URL`)
- **Pydantic v2** — request/response validation
- **Anthropic Claude** — AI categorization and insights
- **pytest** — test suite with in-memory SQLite

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI application & lifespan
│   ├── config.py            # Settings via pydantic-settings
│   ├── database.py          # SQLAlchemy engine & session
│   ├── models.py            # Expense & Category ORM models
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── routers/
│   │   ├── expenses.py      # Expense CRUD endpoints
│   │   ├── categories.py    # Category CRUD endpoints
│   │   └── insights.py      # AI insights endpoints
│   └── services/
│       ├── ai_service.py    # Claude AI integration
│       ├── expense_service.py
│       └── category_service.py
├── tests/
│   ├── conftest.py          # Test fixtures
│   ├── test_expenses.py
│   ├── test_categories.py
│   └── test_health.py
├── requirements.txt
├── pyproject.toml
└── .env.example
```

## License

MIT
