from __future__ import annotations

import asyncio
import logging

import discord
from discord.ext import commands

from src.config import ConfigError, get_settings
from src.services.balldontlie_service import BallDontLieService
from src.services.http_client import HttpClient
from src.services.thesportsdb_service import TheSportsDBService


EXTENSIONS = (
    "src.commands.team",
    "src.commands.player",
    "src.commands.games",
    "src.commands.stats",
    "src.commands.standings",
    "src.commands.quiz",
)


class NBABot(commands.Bot):
    def __init__(
        self,
        service: BallDontLieService,
        sportsdb_service: TheSportsDBService,
        guild_id: int | None = None,
    ) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.nba_service = service
        self.sportsdb_service = sportsdb_service
        self.guild_id = guild_id

    async def setup_hook(self) -> None:
        for extension in EXTENSIONS:
            await self.load_extension(extension)

        if self.guild_id:
            guild = discord.Object(id=self.guild_id)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def close(self) -> None:
        await self.nba_service.close()
        await self.sportsdb_service.close()
        await super().close()


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    try:
        settings = get_settings()
    except ConfigError as exc:
        raise SystemExit(str(exc)) from exc

    client = HttpClient(settings.balldontlie_api_key)
    service = BallDontLieService(client)
    sportsdb_service = TheSportsDBService(settings.thesportsdb_api_key, settings.thesportsdb_league_id)
    bot = NBABot(service=service, sportsdb_service=sportsdb_service, guild_id=settings.guild_id)

    @bot.event
    async def on_ready() -> None:
        logging.info("Bot conectado como %s", bot.user)

    await bot.start(settings.discord_token)


if __name__ == "__main__":
    asyncio.run(main())
