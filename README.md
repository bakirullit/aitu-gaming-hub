# AITU Gaming Hub — Modular Monolith

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Aiogram](https://img.shields.io/badge/Aiogram-3.x-2CA5E0.svg)](https://docs.aiogram.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%20Async-D71F00.svg)](https://docs.sqlalchemy.org/)
[![Redis](https://img.shields.io/badge/Redis-aioredis-DC382D.svg)](https://redis.io/)

High-performance, modular Telegram platform for the **Astana IT University Esports Club**. Runs as an asynchronous **Modular Monolith** inside a single Python process.

---

## 🏛️ Architectural Foundations

### 1. Application Core & Plugin Architecture
- **Application Core (`core/`)**: Lightweight runtime owning the Telegram Bot, Dispatcher, Lifespan context, and Ingress routing. Avoids premature DI containers.
- **Narrow Plugin Manager (`core/plugin_manager.py`)**: Responsible strictly for 3 things: registering plugins, executing `await plugin.setup(core)` on startup, and `await plugin.teardown()` on shutdown.
- **Strict Isolation**: Plugins communicate **exclusively** through an In-Memory Domain Event Bus. Cross-plugin module imports are prohibited.

### 2. Strictly Domain Events (`core/event_bus.py`)
- The event bus is reserved exclusively for past-tense business events between domains (e.g. `UserVerifiedEvent`, `TicketCreatedEvent`, `TicketRepliedEvent`).
- UI lifecycle events (`ButtonClicked`, `ScreenRendered`) remain localized in handlers.
- Circuit breaker boundaries: an unhandled exception in one event subscriber is logged and isolated, never crashing the event loop or stopping other subscribers.

### 3. Anchor Wizard UI Engine (`core/navigation/`)
- **Single-Message Navigation**: The user interacts with the bot inside a single persistent visual message. Chat history spam is eliminated.
- **Redis Session & History**:
  - `anchor:user:{user_id}:message_id`: ID of the visual anchor.
  - `anchor:user:{user_id}:stack`: Redis-backed LIFO stack for deterministic "Back" navigation.
  - `lock:user:{user_id}`: Distributed lock (`timeout=2.0s`) on incoming callbacks to prevent race conditions and duplicate clicks.
- **Declarative Screen DTO**:
  ```python
  @dataclass(frozen=True)
  class Screen:
      text: str
      reply_markup: InlineKeyboardMarkup | None = None
      parse_mode: str = "HTML"
  ```
- **Silent Recovery**: Silently ignores Telegram's `"message is not modified"` errors and automatically recreates deleted anchor messages without breaking the user session.

### 4. Garbage Collector Middleware (`core/middlewares/garbage_collector.py`)
- When a student enters text (e.g. Student ID, Barcode, Minecraft nickname, or support question):
  1. Global middleware intercepts and executes `bot.delete_message(chat.id, message.message_id)`.
  2. The text is passed to the active FSM state handler.
  3. The persistent anchor message updates in-place.

### 5. Kubernetes-Ready Probes
- **`/healthz` (Liveness)**: Fast 200 OK check confirming the Python asyncio loop is responsive.
- **`/ready` (Readiness)**: Probes PostgreSQL (`SELECT 1`) and Redis (`PING`). Returns 200 OK or 503 Service Unavailable if dependencies are down.

---

## 📁 Project Structure

```
aitu-gaming-hub/
├── alembic/                # Async database migrations
├── common/                 # Shared domain models, DTOs, and configuration
│   ├── config.py           # Pydantic BaseSettings
│   ├── enums.py            # UserRole, TicketStatus
│   ├── dtos/               # Screen DTO & Domain Events
│   ├── database/           # Async SQLAlchemy engine & sessionmaker
│   └── models/             # User, MinecraftWhitelist, HelpdeskTicket
├── core/                   # Application Core Runtime
│   ├── context.py          # CoreContext injected into plugins
│   ├── protocols.py        # PluginProtocol, EventBusProtocol, NavigatorProtocol
│   ├── event_bus.py        # In-memory typed domain event bus
│   ├── plugin_manager.py   # Narrow plugin lifecycle manager
│   ├── navigation/         # Anchor Wizard UI engine & Redis LIFO stack
│   ├── middlewares/        # Garbage Collector, User Lock, DB Session
│   └── lifespan.py         # FastAPI lifespan, /healthz, /ready, and webhook
├── plugins/                # Isolated Domain Modules
│   ├── auth/               # Student ID & Barcode verification wizard
│   ├── minecraft/          # Campus Minecraft server status, sessions, whitelist
│   └── helpdesk/           # Support ticketing & admin channel reply bridge
├── tests/                  # Pytest test suite (100% passing)
├── main.py                 # Application entry point
├── pyproject.toml          # Project configuration & pytest settings
└── requirements.txt        # Production dependencies
```

---

## 🎮 Minecraft Server Integration Contract

This section is for whoever develops the **PaperMC plugin** and the **NeoForge mod**. The hub talks to a game server in two directions:

| Direction | Endpoint | Purpose |
|---|---|---|
| server → hub | `POST /api/server/register` | Server start: announce itself (existing) |
| server → hub | `POST /api/server/heartbeat` | Every 15–30 s: TPS, MSPT, online players (existing) |
| server → hub | `POST /api/server/events` | **New.** Push events: join/quit, start/stop, backups |
| server → hub | `POST /api/server/unregister` | Clean shutdown (existing, optional once `server_stopping` is sent) |
| hub → server | `POST {MC_SERVER_API_URL}/internal/message` | **New.** Private chat message to an online player |
| hub → server | `POST {MC_SERVER_API_URL}/internal/whitelist`, `/internal/ban`, `/internal/unban`, `/internal/kick` | Existing moderation calls |

### Authentication

Every server → hub request carries the shared secret from the hub's `MC_SERVER_API_SECRET`:

```
Authorization: Bearer <MC_SERVER_API_SECRET>
Content-Type: application/json
```

Missing or wrong secret → `401`. Secret not configured on the hub → `503`. Hub → server requests carry the same secret twice, in `Authorization: Bearer <secret>` and in `X-Server-Secret: <secret>`; the server must reject anything else with `401`.

### How play sessions are counted

The hub records every stay of a player on a server (join → quit) for statistics and leaderboards. It works in two modes, chosen **per `server_id` automatically**:

1. **Heartbeat mode (fallback, default).** While a server has never sent `player_join` / `player_quit`, the hub compares the player lists of consecutive heartbeats: a new UUID opens a session, a missing UUID closes it. Accuracy equals the heartbeat interval.
2. **Push mode.** The first `player_join` or `player_quit` from a server switches it to precise event tracking; heartbeat diffing stops for that server (the flag lives in Redis as `mc:push_events:{server_id}` for 30 days and is refreshed by every join/quit event).

In both modes **keep sending heartbeats**: they feed the live status, the TPS/online charts and crash detection. If a server is silent for more than **3 minutes**, the hub closes all its open sessions at the time of the last heartbeat.

### `POST /api/server/events`

Common fields:

| Field | Type | Required | Notes |
|---|---|---|---|
| `event` | string | yes | `player_join`, `player_quit`, `server_started`, `server_stopping`, `backup_completed` |
| `server_id` | string (1–64) | yes | Same id as in `register` / `heartbeat` |
| `timestamp` | ISO 8601 | no | When it happened, preferably UTC (`2026-12-11T18:30:00Z`). Defaults to receive time. Values more than 1 hour old or more than 60 s in the future are replaced by the receive time. |

Response: `200` with `{"status": "ok", "event": "...", "server_id": "..."}` (plus `closed_sessions` where relevant). Invalid payload → `422` with details. Events are safe to retry.

#### `player_join` / `player_quit`

| Field | Type | Required | Notes |
|---|---|---|---|
| `player.uuid` | string (≤36) | yes | The UUID the server uses for the player |
| `player.name` | string (≤32) | no | In-game nickname (Bedrock players keep their `.` prefix) |
| `player.telegram_id` | integer | no | Send it if the plugin/mod knows the hub account; otherwise the hub matches by UUID and nickname |

```json
{
  "event": "player_join",
  "server_id": "northgrid-vanilla",
  "timestamp": "2026-12-11T18:30:00Z",
  "player": { "uuid": "3f1c2a8e-5b7d-4e2a-9c11-7d0e4b6a9f21", "name": "SteveCraft", "telegram_id": 123456789 }
}
```

```json
{
  "event": "player_quit",
  "server_id": "northgrid-vanilla",
  "player": { "uuid": "3f1c2a8e-5b7d-4e2a-9c11-7d0e4b6a9f21", "name": "SteveCraft" }
}
```

A second `player_join` without a `player_quit` closes the previous session and opens a new one, so after a plugin reload it is fine to send `player_join` for everyone online.

#### `server_stopping`

Send it **before** players are kicked.

| Field | Type | Required | Notes |
|---|---|---|---|
| `reason` | `restart` \| `stop` | no | Default `restart` |
| `grace_period_sec` | integer 0–3600 | no | Expected downtime, default `300`. While it lasts the hub knows the outage is planned and will not raise a "server down" alert. |

```json
{ "event": "server_stopping", "server_id": "northgrid-vanilla", "reason": "restart", "grace_period_sec": 120 }
```

The hub then closes all open sessions on this server, sets the `stopping` flag for `grace_period_sec`, and sends a Telegram DM to players subscribed to restart notifications (once per shutdown, repeats are ignored).

#### `server_started`

Send it when the server is ready to accept players (after `register`).

```json
{ "event": "server_started", "server_id": "northgrid-vanilla" }
```

The hub clears the `stopping` flag, closes sessions left open by the previous run (at the last heartbeat time) and tells subscribers the server is back online.

#### `backup_completed`

| Field | Type | Required | Notes |
|---|---|---|---|
| `status` | `success` \| `failed` | no | Default `success` |
| `size_mb` | number ≥ 0 | no | Archive size |
| `message` | string (≤500) | no | Archive name or error text |

```json
{ "event": "backup_completed", "server_id": "northgrid-vanilla", "status": "success", "size_mb": 1834.6, "message": "world-2026-12-11_04-00.tar.zst" }
```

```json
{ "event": "backup_completed", "server_id": "northgrid-vanilla", "status": "failed", "message": "No space left on device" }
```

#### Recommended order on the server side

1. Startup: `POST /api/server/register` → `POST /api/server/events` (`server_started`) → heartbeats every 15–30 s.
2. Player joins/leaves: `player_join` / `player_quit` right away (async, never block the game thread; on failure retry a few times with backoff, then drop).
3. Planned restart/stop: `server_stopping` → kick players → shut down.
4. After each backup: `backup_completed`.

Example with curl:

```bash
curl -X POST https://aitu-gaming-hub.y-not-devs.com/api/server/events \
  -H "Authorization: Bearer $MC_SERVER_API_SECRET" \
  -H "Content-Type: application/json" \
  -d '{"event":"server_started","server_id":"northgrid-vanilla"}'
```

### `POST {MC_SERVER_API_URL}/internal/message` (implemented by the plugin/mod)

The hub calls it to show a private message to one online player (for example, a note from an admin). `MC_SERVER_API_URL` is the server's internal HTTP API configured in the hub's `.env`.

Request headers: `Authorization: Bearer <secret>`, `X-Server-Secret: <secret>`, `Content-Type: application/json`.

```json
{
  "telegram_id": 123456789,
  "uuid": "3f1c2a8e-5b7d-4e2a-9c11-7d0e4b6a9f21",
  "mc_nickname": "SteveCraft",
  "message": "Please move your farm away from spawn, it is lagging the server.",
  "sender": "AITU Gaming Hub"
}
```

| Field | Type | Notes |
|---|---|---|
| `uuid` | string | Look the player up by UUID first |
| `mc_nickname` | string \| null | Fallback lookup by name |
| `telegram_id` | integer \| null | For logging |
| `message` | string (≤256) | Plain text. Show it only to that player, e.g. `[AITU Gaming Hub] <message>` |
| `sender` | string (≤64) | Label for the prefix |

Expected responses:

| Code | Meaning |
|---|---|
| `200` | Delivered, body `{"delivered": true}` |
| `401` | Wrong secret |
| `409` | Player is not online, body `{"delivered": false, "error": "player_offline"}` |
| `404` | Endpoint not implemented (the hub shows "not supported by the server yet") |

The hub waits at most 3 seconds, so answer right after queueing the message on the main thread.

### `POST {MC_SERVER_API_URL}/internal/kick` (implemented by the plugin/mod)

Used by the **Kick** button in the admin panel. Same headers and status codes as `/internal/message` (`409` when the player is offline).

```json
{
  "telegram_id": 123456789,
  "uuid": "3f1c2a8e-5b7d-4e2a-9c11-7d0e4b6a9f21",
  "reason": "AFK on spawn"
}
```

### Admin alerts sent by the hub

The hub checks every server once a minute and writes to `ADMIN_CHAT_ID` (or `ADMINISTRATION_CHAT_ID`, or the Minecraft staff chat):

| Alert | When | Muted while |
|---|---|---|
| Server not responding | No heartbeat for more than 2 minutes | `server_stopping` grace period |
| Low TPS | TPS below 15 for 3 minutes in a row | — |
| No fresh backup | No successful `backup_completed` for 26 hours (only for servers that report backups) | — |
| Backup failed | `backup_completed` with `"status": "failed"` | — |

A firing alert repeats at most every 30 minutes; a recovery message follows when it clears. Servers silent for more than 24 hours are no longer watched.

---

## 🚀 Quick Start

### 1. Environment Setup
```bash
# Clone and enter directory
cd aitu-gaming-hub

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

### 3. Database Migrations
```bash
alembic upgrade head
```

### 4. Running the Platform
```bash
# Start FastAPI and Aiogram in a single process
python main.py
```

### 5. Running Tests
```bash
pytest -v
```
