from __future__ import annotations

import asyncio
import logging

import discord
from discord.ext import commands

from src.config import ConfigError, get_settings
from src.runtime import AppRuntime, create_runtime


EXTENSIONS = (
    "src.commands.team",
    "src.commands.player",
    "src.commands.games",
    "src.commands.stats",
    "src.commands.standings",
    "src.commands.quiz",
)


class NBABot(commands.Bot):
    def __init__(self, runtime: AppRuntime, guild_id: int | None = None) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.runtime = runtime
        self.nba_service = runtime.nba_service
        self.sportsdb_service = runtime.sportsdb_service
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
        await self.runtime.close()
        await super().close()


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    try:
        settings = get_settings()
    except ConfigError as exc:
        raise SystemExit(str(exc)) from exc

    runtime = create_runtime(settings)
    bot = NBABot(runtime=runtime, guild_id=settings.guild_id)

    @bot.event
    async def on_ready() -> None:
        logging.info("Bot conectado como %s", bot.user)

    await bot.start(settings.discord_token)


if __name__ == "__main__":
    asyncio.run(main())
