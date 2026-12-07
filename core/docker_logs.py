import os
import re
from typing import Literal

import httpx

from common.config import settings

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
ERROR_RE = re.compile(r"(ERROR|CRITICAL|Exception|Traceback|HTTP/1\.1\" 5|FATAL)", re.IGNORECASE)
API_RE = re.compile(r"(uvicorn|POST /api/|GET /api/|PUT /api/|PATCH /api/|DELETE /api/)")

CONTAINER_ALIASES: dict[str, tuple[str, ...]] = {
    "app": ("aitu-gaming-hub", "app"),
    "db": ("aitu-gaming-postgres", "postgres", "db"),
    "redis": ("aitu-gaming-redis", "redis"),
    "caddy": ("aitu-gaming-caddy", "caddy"),
}


class DockerSocketUnavailableError(RuntimeError):
    pass


def _secret_values() -> list[str]:
    candidates = [
        getattr(settings, "BOT_TOKEN", ""),
        getattr(settings, "DATABASE_URL", ""),
        getattr(settings, "JWT_SECRET", ""),
        getattr(settings, "JWT_SECRET_KEY", ""),
        getattr(settings, "INTERNAL_API_KEY", ""),
        getattr(settings, "MC_INTERNAL_TOKEN", ""),
        getattr(settings, "MC_SERVER_API_SECRET", ""),
        getattr(settings, "MINECRAFT_MOD_API_SECRET", ""),
        getattr(settings, "RESEND_API_KEY", ""),
        getattr(settings, "STEAM_API_KEY", ""),
        getattr(settings, "WEBHOOK_SECRET", ""),
    ]
    return [v.strip() for v in candidates if v and len(v.strip()) >= 6 and v.strip() != "mock_token_for_tests"]


def mask_secrets(text: str) -> str:
    masked = text
    for secret in _secret_values():
        if secret in masked:
            masked = masked.replace(secret, "***")
    return masked


def clean_log_line(line: str) -> str:
    return mask_secrets(ANSI_RE.sub("", line))


def decode_docker_log_stream(raw: bytes) -> str:
    if not raw:
        return ""
    lines: list[str] = []
    idx = 0
    total = len(raw)
    looks_multiplexed = total >= 8 and raw[0] in (0, 1, 2) and raw[1:4] == b"\x00\x00\x00"
    if not looks_multiplexed:
        return raw.decode("utf-8", errors="replace")

    while idx + 8 <= total:
        stream_type = raw[idx]
        if stream_type not in (0, 1, 2) or raw[idx + 1 : idx + 4] != b"\x00\x00\x00":
            lines.append(raw[idx:].decode("utf-8", errors="replace"))
            break
        frame_len = int.from_bytes(raw[idx + 4 : idx + 8], "big")
        idx += 8
        chunk = raw[idx : idx + frame_len]
        lines.append(chunk.decode("utf-8", errors="replace"))
        idx += frame_len
    return "".join(lines)


def filter_log_lines(
    raw_text: str,
    mode: Literal["all", "errors", "api"] = "all",
    max_lines: int = 50,
) -> list[str]:
    cleaned = [clean_log_line(line) for line in raw_text.splitlines() if line.strip()]
    if mode == "errors":
        cleaned = [line for line in cleaned if ERROR_RE.search(line)]
    elif mode == "api":
        cleaned = [line for line in cleaned if API_RE.search(line)]
    if max_lines > 0:
        return cleaned[-max_lines:]
    return cleaned


async def resolve_container_name(alias: str, socket_path: str = "/var/run/docker.sock") -> str:
    if not os.path.exists(socket_path):
        raise DockerSocketUnavailableError("Docker socket (/var/run/docker.sock) недоступен в этом окружении.")

    candidates = CONTAINER_ALIASES.get(alias, (alias,))
    transport = httpx.AsyncHTTPTransport(uds=socket_path)
    async with httpx.AsyncClient(transport=transport, base_url="http://docker", timeout=5.0) as client:
        resp = await client.get("/containers/json?all=1")
        resp.raise_for_status()
        containers = resp.json()

    for c in containers:
        names = [n.lstrip("/") for n in c.get("Names", [])]
        labels = c.get("Labels") or {}
        service_name = labels.get("com.docker.compose.service", "")
        for cand in candidates:
            if cand in names or cand == service_name:
                return names[0] if names else c["Id"]

    return candidates[0]


async def fetch_container_logs(
    alias: str,
    mode: Literal["all", "errors", "api"] = "all",
    tail: int = 50,
    socket_path: str = "/var/run/docker.sock",
) -> str:
    container = await resolve_container_name(alias, socket_path=socket_path)
    fetch_tail = max(tail, 400) if mode in ("errors", "api") and tail < 400 else tail
    transport = httpx.AsyncHTTPTransport(uds=socket_path)
    async with httpx.AsyncClient(transport=transport, base_url="http://docker", timeout=10.0) as client:
        resp = await client.get(
            f"/containers/{container}/logs",
            params={"stdout": "true", "stderr": "true", "tail": str(fetch_tail), "timestamps": "true"},
        )
        if resp.status_code == 404:
            raise DockerSocketUnavailableError(f"Контейнер '{container}' не найден.")
        resp.raise_for_status()
        decoded = decode_docker_log_stream(resp.content)
        lines = filter_log_lines(decoded, mode=mode, max_lines=tail)
        return "\n".join(lines)

