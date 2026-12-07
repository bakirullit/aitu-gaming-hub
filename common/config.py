from typing import Literal
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables or .env file."""
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Environment
    ENVIRONMENT: Literal["development", "production", "testing"] = "development"
    LOG_LEVEL: str = "INFO"
    HOST: str = "0.0.0.0"
    PORT: int = 5000

    # Telegram Bot
    BOT_TOKEN: str = Field(default="mock_token_for_tests")
    BOT_USERNAME: str = Field(default="aitu_gaming_bot")
    WEBAPP_URL: str = Field(default="https://aitu-gaming-hub.y-not-devs.com")
    WEBHOOK_URL: str | None = None
    WEBHOOK_PATH: str = "/webhook"
    WEBHOOK_SECRET: str | None = None

    # PostgreSQL Database
    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/aitu_gaming_hub")

    # Redis Cache & Sessions
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # Minecraft Server Settings (Public Server Info)
    ENABLE_MINECRAFT: bool = True
    MINECRAFT_HOST: str = "127.0.0.1"
    MINECRAFT_SERVER_IP: str = "mc.aitu-gaming.y-not-devs.com:25565"
    MINECRAFT_SERVER_NAME: str = "AITU [Create 1.21.1 NeoForge]"
    MINECRAFT_SERVER_VERSION: str = "Create 1.21.1 NeoForge"
    MINECRAFT_SERVER_MOTD: str = "Welcome to AITU Gaming Network!"
    MINECRAFT_MAX_PLAYERS: int = 50
    MINECRAFT_DEFAULT_ONLINE: int = 14
    MINECRAFT_MODPACK_URL: str = "https://github.com/bakirullit/velvet-launcher/releases/tag/v1.0.0"
    MINECRAFT_CHANNEL_URL: str = "https://t.me/aitu_minecraft"
    MINECRAFT_CHAT_URL: str = "https://t.me/aitu_minecraft_chat"
    MC_SERVER_PUBLIC_IP: str = "mc.y-not-devs.com"
    MC_SERVER_GAME_HOST: str = ""
    MC_SERVER_GAME_PORT: int = 32849
    MC_SERVER_API_URL: str = ""
    MC_SERVER_API_SECRET: str = ""
    MINECRAFT_MOD_API_URL: str = ""
    MINECRAFT_MOD_API_SECRET: str = ""
    MC_INTERNAL_TOKEN: str = "CHANGE_ME_INTERNAL_SECRET"
    ADMIN_CHAT_ID: int | None = None
    NORTHGRID_SERVERS: dict[str, dict[str, str]] = Field(
        default_factory=lambda: {
            "northgrid-vanilla": {
                "name": "NorthGrid Vanilla+",
                "address": "vanilla.y-not-devs.com",
                "java_port": "25565",
                "bedrock_port": "19132",
            },
            "northgrid-modded": {
                "name": "NorthGrid Modded (AoA)",
                "address": "mod.mc.y-not-devs.com",
                "java_port": "32849",
                "bedrock_port": "-",
            },
        }
    )

    # Helpdesk & Tournament Settings
    HELPDESK_ADMIN_CHAT_ID: int | None = None
    TOURNAMENT_ADMIN_CHAT_ID: int | None = None

    # Official Club System Chats
    SMM_CHAT_ID: int | None = None
    MANAGERS_CHAT_ID: int | None = None
    STAFF_MAIN_CHAT_ID: int | None = None
    ADMINISTRATION_CHAT_ID: int | None = None

    # Web Admin Auth & Internal Service Auth
    JWT_SECRET: str = Field(default="dev_secret_key_change_in_production")
    JWT_SECRET_KEY: str | None = None
    JWT_EXPIRE_HOURS: int = 12
    INTERNAL_API_KEY: str = Field(default="")

    # Email & Resend SDK
    RESEND_API_KEY: str = Field(default="")
    SENDER_EMAIL: str = Field(default="AITU Gaming Hub <aitu-gaming@y-not-devs.com>")
    RESEND_FROM_EMAIL: str | None = None

    @model_validator(mode="after")
    def _sync_settings(self) -> "Settings":
        if self.JWT_SECRET_KEY and self.JWT_SECRET_KEY.strip():
            self.JWT_SECRET = self.JWT_SECRET_KEY.strip()
        if self.RESEND_FROM_EMAIL and self.RESEND_FROM_EMAIL.strip():
            self.SENDER_EMAIL = self.RESEND_FROM_EMAIL.strip()
        elif self.SENDER_EMAIL and not self.RESEND_FROM_EMAIL:
            self.RESEND_FROM_EMAIL = self.SENDER_EMAIL.strip()
        if self.MINECRAFT_MOD_API_URL and not self.MC_SERVER_API_URL:
            self.MC_SERVER_API_URL = self.MINECRAFT_MOD_API_URL.strip()
        elif self.MC_SERVER_API_URL and not self.MINECRAFT_MOD_API_URL:
            self.MINECRAFT_MOD_API_URL = self.MC_SERVER_API_URL.strip()
        if self.MINECRAFT_MOD_API_SECRET and not self.MC_SERVER_API_SECRET:
            self.MC_SERVER_API_SECRET = self.MINECRAFT_MOD_API_SECRET.strip()
        elif self.MC_SERVER_API_SECRET and not self.MINECRAFT_MOD_API_SECRET:
            self.MINECRAFT_MOD_API_SECRET = self.MC_SERVER_API_SECRET.strip()
        return self

    # Steam API
    STEAM_API_KEY: str = Field(default="")

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_webhook_enabled(self) -> bool:
        return bool(self.WEBHOOK_URL)

    @property
    def USE_WEBHOOK(self) -> bool:
        return self.is_webhook_enabled

    def validate_production_security(self) -> None:
        """Fail fast in production if critical security settings use insecure defaults."""
        if not self.is_production:
            return
        if not self.JWT_SECRET or self.JWT_SECRET == "dev_secret_key_change_in_production":
            raise ValueError("JWT_SECRET must be set to a secure non-default value when ENVIRONMENT=production")
        if self.WEBHOOK_URL and not self.WEBHOOK_SECRET:
            raise ValueError("WEBHOOK_SECRET must be set when WEBHOOK_URL is configured in production")


settings = Settings()
