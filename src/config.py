from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    discord_token: str
    balldontlie_api_key: str
    guild_id: int | None = None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    discord_token = os.getenv("DISCORD_TOKEN", "").strip()
    api_key = os.getenv("BALLDONTLIE_API_KEY", "").strip()
    guild_id_raw = os.getenv("DISCORD_GUILD_ID", "").strip()

    if not discord_token:
        raise ConfigError("DISCORD_TOKEN ausente no .env")

    if not api_key:
        raise ConfigError("BALLDONTLIE_API_KEY ausente no .env")

    guild_id = int(guild_id_raw) if guild_id_raw else None
    return Settings(
        discord_token=discord_token,
        balldontlie_api_key=api_key,
        guild_id=guild_id,
    )
