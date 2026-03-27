# Robot Settings API

A REST API for managing default settings across multiple robots, built with Python and FastAPI.

---

## Features

- Full CRUD for robots
- Per-robot settings management (get, replace, patch, reset to defaults)
- Bulk update or reset settings across multiple robots at once
- Input validation with descriptive error messages
- Rate limiting per IP address (tiered by operation type)
- Auto-initialized default settings on robot creation

---

## Requirements

- Python 3.11+
- pip

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Running the server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.
Interactive docs (Swagger UI): `http://localhost:8000/docs`

---

## Project Structure

```
settingsAPI/
├── main.py                          # App entry point
├── requirements.txt
└── app/
    ├── limiter.py                   # Rate limiter config
    ├── dependencies.py              # Dependency injection wiring
    ├── exceptions.py                # Custom exceptions and handlers
    ├── models/
    │   ├── robot.py                 # Robot domain model
    │   └── settings.py             # RobotSettings domain model + defaults
    ├── schemas/
    │   ├── robot.py                 # Robot request/response schemas
    │   └── settings.py             # Settings request/response schemas
    ├── repositories/
    │   ├── base.py                  # Abstract repository interfaces
    │   ├── robot_repository.py      # In-memory robot storage
    │   └── settings_repository.py  # In-memory settings storage
    ├── services/
    │   ├── robot_service.py         # Robot business logic
    │   └── settings_service.py     # Settings business logic
    └── routers/
        ├── robots.py               # /robots endpoints
        └── settings.py             # /settings endpoints
```

---

## API Reference

All endpoints are prefixed with `/api/v1`.

### Robots

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/robots` | List all robots |
| `POST` | `/robots` | Create a robot |
| `GET` | `/robots/{id}` | Get a robot |
| `PUT` | `/robots/{id}` | Full update of a robot |
| `PATCH` | `/robots/{id}` | Partial update of a robot |
| `DELETE` | `/robots/{id}` | Delete a robot and its settings |

**Query parameters for `GET /robots`:**
- `skip` — number of records to skip (default: `0`)
- `limit` — max records to return, up to `100` (default: `20`)
- `name` — case-insensitive partial name filter

### Settings

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/robots/{id}/settings` | Get current settings |
| `PUT` | `/robots/{id}/settings` | Replace all settings |
| `PATCH` | `/robots/{id}/settings` | Update specific fields only |
| `POST` | `/robots/{id}/settings/reset` | Reset to default settings |

### Bulk Operations

| Method | Path | Description |
|--------|------|-------------|
| `PATCH` | `/settings/bulk` | Apply a settings patch to multiple robots |
| `POST` | `/settings/bulk/reset` | Reset settings for multiple robots |

Bulk endpoints use partial-success semantics — if one robot ID is invalid, the rest still succeed. The response includes `succeeded`, `failed`, and `updated_count`.

---

## Settings Fields

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `speed` | float | `50.0` | 0.0 – 100.0 |
| `mode` | string | `"idle"` | `autonomous`, `manual`, `idle` |
| `language` | string | `"en-US"` | BCP-47 code, 2–10 chars |
| `volume` | int | `70` | 0 – 100 |
| `brightness` | int | `80` | 0 – 100 |
| `sleep_timeout` | int | `300` | 0 – 86400 (seconds) |
| `wifi_enabled` | bool | `true` | `true` / `false` |

---

## Rate Limiting

Limits are applied per IP address. Exceeding a limit returns `429 Too Many Requests`.

| Tier | Limit | Applies to |
|------|-------|-----------|
| Read | 60 / minute | `GET` endpoints |
| Write | 30 / minute | `POST`, `PUT`, `PATCH`, `DELETE` |
| Bulk | 10 / minute | Bulk patch and bulk reset |

---

## Example Usage

**Create a robot:**
```bash
curl -X POST http://localhost:8000/api/v1/robots \
  -H "Content-Type: application/json" \
  -d '{"name": "Alpha", "model": "R2"}'
```

**Update a single setting:**
```bash
curl -X PATCH http://localhost:8000/api/v1/robots/{id}/settings \
  -H "Content-Type: application/json" \
  -d '{"wifi_enabled": false}'
```

**Bulk update speed for multiple robots:**
```bash
curl -X PATCH http://localhost:8000/api/v1/settings/bulk \
  -H "Content-Type: application/json" \
  -d '{
    "robot_ids": ["id-1", "id-2", "id-3"],
    "settings": {"speed": 75.0, "mode": "autonomous"}
  }'
```

**Reset a robot to defaults:**
```bash
curl -X POST http://localhost:8000/api/v1/robots/{id}/settings/reset
```

---

## Running Tests

```bash
pytest tests/ -v
```

The test suite covers CRUD operations, settings validation, bulk operations, and rate limiting (76 tests).

---

## Natural Language Assistant

Control robots using plain English via the Claude-powered assistant.

**Terminal 1 — start the API:**
```bash
uvicorn main:app --reload
```

**Terminal 2 — start the assistant:**
```bash
set ANTHROPIC_API_KEY=sk-ant-...   # Windows
python nl_assistant.py
```

Example commands:
```
You: show all robots
You: turn off wifi for Alpha and set speed to 90
You: put Beta and Gamma into autonomous mode
You: reset Gamma to defaults
You: give me a summary of all robots
```

**Run the automated demo** (starts the server, seeds 3 robots, and runs 6 queries):
```bash
set ANTHROPIC_API_KEY=sk-ant-...   # Windows
python demo.py
```

See `demo.md` for the full recorded demo output.

---

## Adding a Database

The project uses the repository pattern. To swap in-memory storage for a real database:

1. Implement `AbstractRobotRepository` and `AbstractSettingsRepository` from `app/repositories/base.py`
2. Replace the in-memory instances in `app/dependencies.py` with your new implementations

No other files need to change.
