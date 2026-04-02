# Candidate Management API

A small **recruitment-style** backend: recruiters can **add candidates**, **list them** (optionally filtered by hiring status), and **update a candidate’s status**. Data is stored in **SQLite** and the HTTP API is built with **FastAPI**.

---

## What it does

| Capability | Endpoint |
|------------|----------|
| Create a candidate | `POST /candidates` |
| List all candidates, or filter by status | `GET /candidates` · `GET /candidates?status=…` |
| Update status only | `PUT /candidates/{id}/status` |

**Validation**

- **Email** must be a valid address (`EmailStr`).
- **Status** must be one of: `applied`, `interview`, `selected`, `rejected`.

**Sample data**

On first run (empty database), the app inserts **synthetic candidates** defined in `seed.py` so you can try the API immediately. If the `candidates` table already has rows, seeding is skipped.

---

## How it works

1. **FastAPI** exposes the routes and uses **Pydantic** models for request/response validation and OpenAPI docs.
2. **SQLAlchemy 2.x** maps the `candidates` table to a `Candidate` model (`models.py`).
3. **SQLite** file **`candidates.db`** lives in the project directory (see `database.py`: `sqlite:///./candidates.db`). `check_same_thread=False` is set so the server can use the engine across threads safely with SQLite.
4. **Startup (lifespan)** in `main.py`:
   - Creates tables if they do not exist (`Base.metadata.create_all`).
   - Opens a session and runs **`seed_if_empty`** so an empty DB gets demo rows.
5. Each request that touches the DB uses **`get_db`** (`database.py`): a new session is opened, passed to the route, then closed after the response.

```text
Client  →  FastAPI routes  →  SQLAlchemy Session  →  SQLite (candidates.db)
                ↓
           Pydantic validation (body/query)
```

---

## Prerequisites

- **Python 3.10+** recommended (3.9+ generally works with `from __future__ import annotations` already in `main.py`).

---

## Install and run

```powershell
Set-Location e:\takeleap
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

- **Interactive docs (Swagger):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  
- **OpenAPI JSON:** [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

---

## API reference

### `POST /candidates`

Creates a candidate. Server assigns **`id`**. Email must be unique (database constraint).

**Body (JSON):**

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "skill": "Python",
  "status": "applied"
}
```

**Response:** `201` — candidate including `id`.

### `GET /candidates`

Returns all candidates, ordered by `id`.

**Query (optional):** `status` — same allowed values as above. Example: `/candidates?status=interview`.

**Response:** `200` — JSON array of candidates.

### `PUT /candidates/{id}/status`

**Body (JSON):**

```json
{
  "status": "interview"
}
```

**Response:** `200` — updated candidate, or **`404`** if `id` does not exist.

---

## Example calls (PowerShell)

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/candidates
Invoke-RestMethod -Method Get -Uri "http://127.0.0.1:8000/candidates?status=interview"
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/candidates -ContentType "application/json" -Body '{"name":"Jane Doe","email":"jane@example.com","skill":"Python","status":"applied"}'
Invoke-RestMethod -Method Put -Uri http://127.0.0.1:8000/candidates/1/status -ContentType "application/json" -Body '{"status":"interview"}'
```

Replace `1` in the `PUT` with a real `id` from your list.

---

## Reset the database

Delete the SQLite file and restart the server. Tables are recreated and seed data is loaded again if the table is empty.

```powershell
Set-Location e:\takeleap
Remove-Item .\candidates.db -ErrorAction SilentlyContinue
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

---

## Project layout

| File | Role |
|------|------|
| `main.py` | FastAPI app, routes, Pydantic schemas, startup lifespan |
| `database.py` | SQLite URL, engine, `SessionLocal`, `get_db` |
| `models.py` | SQLAlchemy `Candidate` model (plural filename; matches `from models import …` in `main.py` / `seed.py`) |
| `seed.py` | Synthetic rows and `seed_if_empty` |
| `requirements.txt` | Python dependencies |
| `candidates.db` | SQLite database (created at runtime; optional to commit to git) |

---

## Dependencies

- **fastapi** — web framework and validation integration  
- **uvicorn** — ASGI server  
- **pydantic[email]** — `EmailStr` for emails  
- **sqlalchemy** — ORM and database access  
