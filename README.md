## FastAPI + MongoDB (Motor) Cars API

Web API for managing cars using FastAPI and MongoDB (Motor driver).

### Entity

- number (license number)
- year (year of production)
- make (brand)
- color
- condition
- owner_last_name
- address

### Quick start (Docker)

1. Copy environment: `cp env.example .env`
2. Start services: `docker compose up --build`
3. API docs: `http://localhost:8000/docs`

### Run locally (without Docker)

1. Create virtual env and install deps
   - `python -m venv .venv && source .venv/bin/activate` (Windows: `./.venv/Scripts/activate`)
   - `pip install -r requirements.txt`
2. Create `.env` (see `env.example`). For local MongoDB: `MONGODB_URI=mongodb://localhost:27017`
3. Run app: `uvicorn app.main:app --reload`
4. Open docs: `http://localhost:8000/docs`

### Endpoints

- GET `/health` – health check
- CRUD under `/cars`
  - GET `/cars` – list with optional filters
  - POST `/cars` – create
  - GET `/cars/{id}` – get by id
  - PATCH `/cars/{id}` – partial update
  - DELETE `/cars/{id}` – delete

### Notes

- Index ensures `number` is unique.
- Uses Pydantic v2 models and Motor for async MongoDB access.
