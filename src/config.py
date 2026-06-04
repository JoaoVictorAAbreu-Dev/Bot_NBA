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
    thesportsdb_api_key: str
    thesportsdb_league_id: int
    guild_id: int | None = None


@lru_cache(maxsize=1)
def get_settings(require_discord_token: bool = True, require_api_key: bool = True) -> Settings:
    discord_token = os.getenv("DISCORD_TOKEN", "").strip()
    api_key = os.getenv("BALLDONTLIE_API_KEY", "").strip()
    thesportsdb_api_key = os.getenv("THESPORTSDB_API_KEY", "123").strip() or "123"
    thesportsdb_league_id_raw = os.getenv("THESPORTSDB_LEAGUE_ID", "4387").strip() or "4387"
    guild_id_raw = os.getenv("DISCORD_GUILD_ID", "").strip()

    if require_discord_token and not discord_token:
        raise ConfigError("DISCORD_TOKEN ausente no .env")

    if require_api_key and not api_key:
        raise ConfigError("BALLDONTLIE_API_KEY ausente no .env")

    guild_id = int(guild_id_raw) if guild_id_raw else None
    return Settings(
        discord_token=discord_token,
        balldontlie_api_key=api_key,
        thesportsdb_api_key=thesportsdb_api_key,
        thesportsdb_league_id=int(thesportsdb_league_id_raw),
        guild_id=guild_id,
    )
