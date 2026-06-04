from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from src.services.balldontlie_service import BallDontLieService
from src.utils.errors import APIUnavailableError, NotFoundError
from src.utils.formatters import create_embed


class PlayerCommand(commands.Cog):
    def __init__(self, bot: commands.Bot, service: BallDontLieService) -> None:
        self.bot = bot
        self.service = service

    @app_commands.command(name="jogador", description="Busca um jogador da NBA por nome.")
    @app_commands.describe(nome="Nome do jogador")
    async def jogador(self, interaction: discord.Interaction, nome: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            player = await self.service.find_player(nome)
            team = await self.service.get_player_team(player)
        except NotFoundError as exc:
            try:
                fallback = await self.bot.sportsdb_service.search_player(nome)
            except APIUnavailableError as sportsdb_exc:
                await interaction.followup.send(embed=create_embed("Jogador não encontrado", f"{exc}\n{sportsdb_exc}", 0xC0392B))
                return
            if fallback is None:
                await interaction.followup.send(embed=create_embed("Jogador não encontrado", str(exc), 0xC0392B))
                return
            player = self.bot.sportsdb_service.to_player_profile(fallback)
            team = None
        except APIUnavailableError as exc:
            try:
                fallback = await self.bot.sportsdb_service.search_player(nome)
            except APIUnavailableError as sportsdb_exc:
                await interaction.followup.send(embed=create_embed("API indisponível", f"{exc}\n{sportsdb_exc}", 0xC0392B))
                return
            if fallback is None:
                await interaction.followup.send(embed=create_embed("API indisponível", str(exc), 0xC0392B))
                return
            player = self.bot.sportsdb_service.to_player_profile(fallback)
            team = None

        full_name = f'{player.get("first_name", "")} {player.get("last_name", "")}'.strip()
        embed = create_embed(full_name)
        embed.add_field(name="Posição", value=player.get("position") or "N/A", inline=True)
        embed.add_field(name="Altura", value=player.get("height") or "N/A", inline=True)
        embed.add_field(name="Peso", value=f'{player.get("weight") or "N/A"} lbs' if player.get("weight") else "N/A", inline=True)
        embed.add_field(name="Time atual", value=team.get("full_name") if team else "N/A", inline=True)
        embed.add_field(name="Abreviação do time", value=team.get("abbreviation") if team else "N/A", inline=True)
        embed.add_field(name="Universidade", value=player.get("college") or "N/A", inline=True)
        embed.add_field(name="País", value=player.get("country") or "N/A", inline=True)
        embed.add_field(name="Draft", value=self._format_draft(player), inline=True)
        await interaction.followup.send(embed=embed)

    def _format_draft(self, player: dict[str, object]) -> str:
        year = player.get("draft_year")
        round_ = player.get("draft_round")
        number = player.get("draft_number")
        if year is None:
            return "N/A"
        return f"{year} | R{round_ or '-'} | #{number or '-'}"


async def setup(bot: commands.Bot) -> None:
    service = bot.nba_service
    await bot.add_cog(PlayerCommand(bot, service))
