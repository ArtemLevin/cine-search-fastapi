# Async Movie Search API

[![Python](https://img.shields.io/badge/python-3.10-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111.0-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Elasticsearch](https://img.shields.io/badge/Elasticsearch-8.x-005571?logo=elasticsearch&logoColor=white)](https://www.elastic.co/elasticsearch/)
[![Redis](https://img.shields.io/badge/Redis-6.2-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-3.8-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)

An asynchronous **FastAPI** service for searching films, persons, and genres backed by **Elasticsearch**, with **Redis** caching and ETL jobs that build derived indices from the films dataset.

---

## ✨ Features

- **Movie search** by title, description, actor, writer, director, and genre.
- **People & genres** lookups by UUID + list endpoints.
- **Redis-powered caching** for frequently used search queries.
- **ETL** jobs to create `persons` and `genres` indices from the `films` index.
- **Docker-first** local setup; functional tests run in containers.
- **OpenAPI docs** served at `/api/openapi` and `/api/openapi.json`.

---

## 🧭 API Overview

Base URL (local): `http://localhost:8000`

### Health
- `GET /health` → `{"status": "OK"}`

### Films
- `GET /api/v1/films/{film_uuid}` – fetch a film by UUID
- `GET /api/v1/films/` – list all films

### Persons
- `GET /api/v1/persons/persons_by_uuid/{person_uuid}` – fetch a person by UUID  
- `GET /api/v1/persons/` – list all persons  
- `GET /api/v1/persons/persons_by_full_name/?search=Tom&page_size=5&page_number=1` – search persons by full name  
- `GET /api/v1/persons/persons_films_uuids/?search=Tom&page_size=5&page_number=1` – map of film UUIDs for a person

### Search (films)
- `GET /api/v1/search/films_by_title/?search=Star&page_size=5&page_number=1`
- `GET /api/v1/search/films_by_description/?search=space&page_size=5&page_number=1`
- `GET /api/v1/search/films_by_actor/?search=Tom%20Hanks&page_size=5&page_number=1`
- `GET /api/v1/search/films_by_writer/?search=Nora&page_size=5&page_number=1`
- `GET /api/v1/search/films_by_director/?search=Ridley%20Scott&page_size=5&page_number=1`
- `GET /api/v1/search/films_by_genre/?search=Action&page_size=5&page_number=1`

> 💡 All search endpoints support pagination via `page_size` and `page_number` query params.

---

## 🚀 Quickstart (Docker)

> Requires: Docker & Docker Compose.

1. **Clone & configure env**  
   Create a `.env` in the project root (a sample is left in the repo). Minimal working values for Docker:
   ```env
   PROJECT_NAME=Async Movie Search API
   REDIS_HOST=redis
   REDIS_PORT=6379
   ELASTIC_HOST=elasticsearch
   ELASTIC_PORT=9200
   ELASTIC_INDEX=films
   # NOTE: due to current entrypoint logic, set to "false" to run seed & ETL on start
   RUN_PRE_SCRIPTS=false
   ```

2. **Start the stack**  
   ```bash
   docker compose up --build
   ```

3. **Open the docs**  
   - Swagger UI: http://localhost:8000/api/openapi  
   - OpenAPI JSON: http://localhost:8000/api/openapi.json

> 📦 The app container waits for Redis and Elasticsearch (healthchecks). Elasticsearch & Redis are internal-only by default (ports are not published to the host).

---

## 🧪 Running Functional Tests

Functional tests live under `tests/functional` and run inside containers.

```bash
# from repo root
docker compose -f tests/functional/docker-compose.yml up --build --abort-on-container-exit
```

**Host mapping used by tests (in-container):**
```python
# tests/functional/settings.py
APP_IP = "app"
ELASTIC_IP = "elasticsearch"
REDIS_IP = "redis"
SERVICE_URL = f"http://{APP_IP}:8000"
```

**Testing locally (without Docker):**
- Update `tests/functional/settings.py` so the service URL points to your local app:
  ```python
  APP_IP = "0.0.0.0"  # or "localhost"
  ELASTIC_IP = "localhost"
  REDIS_IP = "localhost"
  SERVICE_URL = f"http://{APP_IP}:8000"
  ```
- Run Elasticsearch and Redis locally, then start the app:
  ```bash
  pip install -r requirements.txt
  uvicorn src.main:app --host 0.0.0.0 --port 8000
  pytest tests/functional/src -v
  ```

---

## ⚙️ Configuration

The application reads its settings from environment variables (via Pydantic Settings). Common ones:

| Variable        | Description                                   | Example (Docker)      |
|-----------------|-----------------------------------------------|-----------------------|
| `PROJECT_NAME`  | Name shown in FastAPI docs                    | `Async Movie Search API` |
| `REDIS_HOST`    | Redis host                                    | `redis`               |
| `REDIS_PORT`    | Redis port                                    | `6379`                |
| `ELASTIC_HOST`  | Elasticsearch host                            | `elasticsearch`       |
| `ELASTIC_PORT`  | Elasticsearch port                            | `9200`                |
| `ELASTIC_INDEX` | Base films index name                         | `films`               |
| `RUN_PRE_SCRIPTS` | When set to **`false`**, runs ETL & seeding at startup | `false` |

### Caching

Search endpoints cache results in Redis (default TTL ~300s). Keys are namespaced per method; payloads are serialized to JSON for storage.

---

## 🏗️ Architecture (High Level)

```
FastAPI (ASGI, uvicorn)
   ├── /api/v1/films
   ├── /api/v1/persons
   └── /api/v1/search
        ├── title / description
        ├── actor / writer / director
        └── genre
        ↓
Elasticsearch (indices: films, persons, genres)
        ↑
ETL jobs (from films → persons, genres)
        ↓
Redis (response cache for search endpoints)
```

---

## 🗂️ Project Structure

```
src/
  api/v1/            # Routers: films, persons, genres, search
  core/              # settings, logging config, exceptions
  db/                # ES/Redis clients, seed scripts
  etl/               # ETL for persons & genres
  models/            # Pydantic models (Film, Person, Genre)
  services/          # Business logic + cache integration
  utils/             # Cache, ES wrapper, serialization, decorators
tests/functional/    # Pytest-based functional test suite (Dockerized)
docker-compose.yml
Dockerfile
```

---

## 🔌 Example Requests

```bash
# Search by title
curl "http://localhost:8000/api/v1/search/films_by_title/?search=Star&page_size=5&page_number=1"

# Get film by UUID
curl "http://localhost:8000/api/v1/films/00000000-0000-0000-0000-000000000000"

# Persons by full name
curl "http://localhost:8000/api/v1/persons/persons_by_full_name/?search=John&page_size=5&page_number=1"
```

---

## 🤝 Contributing

1. Fork the repo and create a feature branch.
2. Write tests for your changes (functional tests where applicable).
3. Run linters/formatters and the test suite.
4. Open a PR with a clear description and screenshots/logs if relevant.

> Tip: consider adding a pre-commit config and CI to run tests automatically.

---

## 📜 License

Specify a license for your project (e.g., MIT). Add a `LICENSE` file in the repo root.

---

## 📣 Acknowledgements

- Built with [FastAPI](https://fastapi.tiangolo.com/), [Elasticsearch](https://www.elastic.co/elasticsearch/), and [Redis](https://redis.io/).
- Sample data generation via `faker`.
