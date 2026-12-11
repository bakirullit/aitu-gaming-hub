from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class MinecraftRequestCodePayload(BaseModel):
    telegram_tag: Optional[str] = Field(None, description="Telegram handle (e.g. @username or username)")
    tag: Optional[str] = Field(None, description="Alternative tag field")
    minecraft_nickname: Optional[str] = Field(None, description="Minecraft Java player nickname")
    mc_nick: Optional[str] = Field(None, description="Minecraft nickname alias")


class MinecraftRequestCodeResponse(BaseModel):
    status: str = "code_sent"
    message: str = "Verification code sent to Telegram"


class MinecraftVerifyPayload(BaseModel):
    telegram_tag: Optional[str] = Field(None, description="Telegram handle (e.g. @username or username)")
    tag: Optional[str] = Field(None, description="Alternative tag field")
    code: Optional[str] = Field(None, description="6-digit verification code")
    pin: Optional[str] = Field(None, description="6-digit verification PIN")
    minecraft_nickname: Optional[str] = Field(None, description="Minecraft Java player nickname")
    mc_nick: Optional[str] = Field(None, description="Minecraft nickname alias")


class MinecraftVerifyResponse(BaseModel):
    status: str = "success"
    session_token: str
    token: Optional[str] = None
    telegram_id: int
    username: str
    telegram_tag: Optional[str] = None
    tag: Optional[str] = None
    minecraft_nickname: Optional[str] = None
    nickname: Optional[str] = None
    uuid: Optional[str] = None
    allowed: bool = True
    reason: Optional[str] = None


class MinecraftServerInfoResponse(BaseModel):
    ip: str = "mc.aitu-gaming.y-not-devs.com:25565"
    name: str = "AITU Official SMP / Create"
    online: int = 14
    max_players: int = 50
    motd: str = "Welcome to AITU Gaming Network!"
    tps: Optional[float] = None
    servers: list[dict] = Field(default_factory=list)


class MinecraftFriendItem(BaseModel):
    nickname: str
    telegram_tag: str
    status: str = "online"
    activity: str = "Playing on AITU SMP"


class MinecraftFriendsListResponse(BaseModel):
    friends: list[MinecraftFriendItem] = Field(default_factory=list)


class MinecraftFriendRequestItem(BaseModel):
    request_id: Optional[int] = None
    id: Optional[int] = None
    from_nickname: Optional[str] = None
    from_tag: Optional[str] = None
    status: str = "pending"


class MinecraftFriendRequestsResponse(BaseModel):
    requests: list[MinecraftFriendRequestItem] = Field(default_factory=list)


class MinecraftFriendSendRequestPayload(BaseModel):
    query: str = Field(..., description="@friend_tag or email or nickname")


class MinecraftFriendActionPayload(BaseModel):
    request_id: Optional[int] = None
    target_tag: Optional[str] = None


class MinecraftStatusResponse(BaseModel):
    status: str


class MinecraftTokenVerifyPayload(BaseModel):
    token: Optional[str] = Field(None, description="Client session token")
    session_token: Optional[str] = Field(None, description="Alternative token field")
    launcher_nickname: Optional[str] = Field(None, description="Optional launcher username reported by client")
    player_name: Optional[str] = Field(None, description="Player nickname alias")
    username: Optional[str] = Field(None, description="Username alias")


class MinecraftTokenVerifyResponse(BaseModel):
    valid: bool
    status: Optional[str] = None
    telegram_id: Optional[int] = None
    telegram_tag: Optional[str] = None
    minecraft_nickname: Optional[str] = None
    nickname: Optional[str] = None
    uuid: Optional[str] = None
    allowed: bool = False
    reason: Optional[str] = None
    player_name: Optional[str] = None
    is_whitelisted: bool = False
    role: Optional[str] = None
    error: Optional[str] = None


class MinecraftServerPlayerTelemetry(BaseModel):
    uuid: str
    name: Optional[str] = None
    mc_nickname: Optional[str] = None
    ping: int = 0
    telegram_id: Optional[int] = None
    telegram_tag: Optional[str] = None
    role: Optional[str] = None


class MinecraftServerRegisterPayload(BaseModel):
    server_id: str = Field(..., min_length=1, max_length=64)
    server_name: str = Field(default="AITU Gaming Server", max_length=128)
    public_address: str = Field(default="mc.y-not-devs.com", max_length=255)
    public_host: Optional[str] = Field(default=None, max_length=128)
    game_port: int = Field(default=25565, ge=1, le=65535)
    http_port: int = Field(default=22287, ge=1, le=65535)
    max_players: int = Field(default=50, ge=1, le=10000)
    version: Optional[str] = Field(default=None, max_length=128)


class MinecraftServerHeartbeatPayload(BaseModel):
    server_id: str = Field(default="aitu-mc-1", min_length=1, max_length=64)
    online: bool = True
    uptime_sec: int = 0
    tps: float = 20.0
    mspt: float = 0.0
    online_count: int = 0
    max_players: int = 50
    players: list[MinecraftServerPlayerTelemetry] = Field(default_factory=list)


class MinecraftServerUnregisterPayload(BaseModel):
    server_id: str = Field(..., min_length=1, max_length=64)


class MinecraftEventPlayer(BaseModel):
    uuid: str = Field(..., min_length=1, max_length=36, description="Player UUID as seen by the server")
    name: Optional[str] = Field(None, max_length=32, description="In-game nickname")
    telegram_id: Optional[int] = Field(None, description="Hub Telegram ID, if the plugin/mod knows it")


MinecraftEventType = Literal[
    "player_join",
    "player_quit",
    "server_started",
    "server_stopping",
    "backup_completed",
]


class MinecraftServerEventPayload(BaseModel):
    """Push event from a Minecraft server plugin/mod (POST /api/server/events)."""

    event: MinecraftEventType
    server_id: str = Field(..., min_length=1, max_length=64)
    timestamp: Optional[datetime] = Field(None, description="When it happened (ISO 8601). Defaults to receive time.")
    player: Optional[MinecraftEventPlayer] = None
    # server_stopping
    reason: Optional[Literal["restart", "stop"]] = None
    grace_period_sec: Optional[int] = Field(None, ge=0, le=3600)
    # backup_completed
    size_mb: Optional[float] = Field(None, ge=0)
    status: Optional[Literal["success", "failed"]] = None
    message: Optional[str] = Field(None, max_length=500)

    @model_validator(mode="after")
    def _check_event_fields(self) -> "MinecraftServerEventPayload":
        if self.event in ("player_join", "player_quit") and self.player is None:
            raise ValueError(f"'player' is required for {self.event}")
        return self
