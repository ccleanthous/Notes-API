# Notes API

A REST API for creating, searching, and organizing notes, built with **FastAPI** and **SQLite**. It includes input validation, tag filtering, text search, pagination, and an automated test suite.

## Features

- Full CRUD for notes (create, read, update, delete)
- Tag filtering and text search across titles and content
- Pagination with `limit` and `offset`
- Input validation with clear error responses (422 for bad input, 404 for missing notes)
- Interactive API docs generated automatically (Swagger UI)
- Automated tests with pytest, using an isolated in-memory database

## Tech stack

- Python 3.10+
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [SQLModel](https://sqlmodel.tiangolo.com/) (SQLAlchemy + Pydantic) for models and database access
- SQLite for storage
- pytest + httpx for testing

## Getting started

### 1. Clone the repo and create a virtual environment

```bash
git clone https://github.com/ccleanthous/Notes-API.git
cd Notes-API
python -m venv venv
```

Activate it:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# Mac / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000. Open http://127.0.0.1:8000/docs for the interactive Swagger UI, where you can try every endpoint. The SQLite database file (`notes.db`) is created automatically on first run.

## API endpoints

| Method | Endpoint | Description | Success |
|--------|----------|-------------|---------|
| POST | `/notes` | Create a note | 201 |
| GET | `/notes` | List notes (supports filtering and pagination) | 200 |
| GET | `/notes/{id}` | Get a single note | 200 |
| PATCH | `/notes/{id}` | Update any fields of a note | 200 |
| DELETE | `/notes/{id}` | Delete a note | 204 |

### Query parameters for `GET /notes`

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tag` | Only return notes with this exact tag | none |
| `q` | Search text in title and content | none |
| `limit` | Number of results per page (1 to 100) | 20 |
| `offset` | Number of results to skip | 0 |

### Example requests

Create a note:

```bash
curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "First note", "content": "Hello, world", "tag": "ideas"}'
```

Example response:

```json
{
  "id": 1,
  "title": "First note",
  "content": "Hello, world",
  "tag": "ideas",
  "created_at": "2026-12-02T15:30:00.000000"
}
```

Search and filter:

```bash
curl "http://127.0.0.1:8000/notes?tag=ideas&q=first&limit=10"
```

Update part of a note:

```bash
curl -X PATCH http://127.0.0.1:8000/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title"}'
```

Delete a note:

```bash
curl -X DELETE http://127.0.0.1:8000/notes/1
```

## Running the tests

```bash
python -m pytest -v
```

The tests use a separate in-memory SQLite database, so they never touch your real data. They cover creating and retrieving notes, validation errors, 404 handling, tag filtering, and updating and deleting.

## Project structure

```
Notes-API/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI app and route handlers
│   ├── models.py      # Database model and request schemas
│   └── database.py    # Engine, table creation, session dependency
├── tests/
│   └── test_notes.py
├── requirements.txt
└── README.md
```

## Design notes

- **Separate schemas for input and storage.** `NoteCreate` and `NoteUpdate` define what clients can send, while `Note` is the database table. This keeps clients from setting fields like `id` or `created_at`.
- **PATCH for partial updates.** Only the fields included in the request are changed.
- **Dependency injection for the database session.** Tests swap in an in-memory database without changing any application code.

## Possible next steps

- Authentication and per-user notes (JWT)
- Switch to PostgreSQL and add Alembic migrations
- Dockerfile and docker-compose setup
- GitHub Actions workflow to run the tests on every push

## License

MIT
