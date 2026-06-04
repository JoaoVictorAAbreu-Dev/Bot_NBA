from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from src.services.balldontlie_service import BallDontLieService
from src.utils.errors import APIUnavailableError, NotFoundError
from src.utils.formatters import create_embed


class TeamCommand(commands.Cog):
    def __init__(self, bot: commands.Bot, service: BallDontLieService) -> None:
        self.bot = bot
        self.service = service

    @app_commands.command(name="time", description="Mostra informações básicas de um time da NBA.")
    @app_commands.describe(nome="Nome, cidade ou sigla do time")
    async def time(self, interaction: discord.Interaction, nome: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            team = await self.service.find_team(nome)
        except NotFoundError as exc:
            try:
                fallback = await self.bot.sportsdb_service.search_team(nome)
            except APIUnavailableError as sportsdb_exc:
                await interaction.followup.send(embed=create_embed("Time não encontrado", f"{exc}\n{sportsdb_exc}", 0xC0392B))
                return
            if fallback is None:
                await interaction.followup.send(embed=create_embed("Time não encontrado", str(exc), 0xC0392B))
                return
            team = self.bot.sportsdb_service.to_team_profile(fallback)
        except APIUnavailableError as exc:
            try:
                fallback = await self.bot.sportsdb_service.search_team(nome)
            except APIUnavailableError as sportsdb_exc:
                await interaction.followup.send(embed=create_embed("API indisponível", f"{exc}\n{sportsdb_exc}", 0xC0392B))
                return
            if fallback is None:
                await interaction.followup.send(embed=create_embed("API indisponível", str(exc), 0xC0392B))
                return
            team = self.bot.sportsdb_service.to_team_profile(fallback)

        embed = create_embed(team["full_name"])
        embed.add_field(name="Cidade", value=team.get("city", "N/A"), inline=True)
        embed.add_field(name="Conferência", value=team.get("conference", "N/A"), inline=True)
        embed.add_field(name="Divisão", value=team.get("division", "N/A"), inline=True)
        embed.add_field(name="Abreviação", value=team.get("abbreviation", "N/A"), inline=True)
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    service = bot.nba_service
    await bot.add_cog(TeamCommand(bot, service))
