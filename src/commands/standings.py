from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from src.services.balldontlie_service import BallDontLieService
from src.utils.errors import APIUnavailableError
from src.utils.formatters import create_embed


class StandingsCommand(commands.Cog):
    def __init__(self, bot: commands.Bot, service: BallDontLieService) -> None:
        self.bot = bot
        self.service = service

    @app_commands.command(name="ranking", description="Mostra a classificação da NBA por conferência.")
    async def ranking(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(thinking=True)
        season = self._current_season()
        try:
            standings = await self.service.get_standings(season)
        except APIUnavailableError as exc:
            await interaction.followup.send(embed=create_embed("Ranking indisponível", str(exc), 0xC0392B))
            return

        if not standings:
            await interaction.followup.send(embed=create_embed("Ranking", "A API não retornou classificação para esta temporada."))
            return

        embed = create_embed("Classificação NBA", f"Temporada {season}-{str(season + 1)[-2:]}")
        east = [team for team in standings if team.get("team", {}).get("conference") == "East"]
        west = [team for team in standings if team.get("team", {}).get("conference") == "West"]

        embed.add_field(name="Conferência Leste", value=self._format_conference(east), inline=False)
        embed.add_field(name="Conferência Oeste", value=self._format_conference(west), inline=False)
        await interaction.followup.send(embed=embed)

    def _current_season(self) -> int:
        from datetime import datetime

        now = datetime.now()
        return now.year if now.month >= 10 else now.year - 1

    def _format_conference(self, standings: list[dict[str, object]]) -> str:
        standings = sorted(standings, key=lambda item: item.get("conference_rank", 99))
        lines = []
        for item in standings[:8]:
            team = item.get("team", {})
            lines.append(
                f'#{item.get("conference_rank", "?")} {team.get("abbreviation", "N/A")} {item.get("wins", 0)}-{item.get("losses", 0)}'
            )
        return "\n".join(lines) if lines else "Sem dados"


async def setup(bot: commands.Bot) -> None:
    service = bot.nba_service
    await bot.add_cog(StandingsCommand(bot, service))
