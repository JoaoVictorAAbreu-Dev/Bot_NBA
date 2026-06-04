from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from src.services.balldontlie_service import BallDontLieService
from src.utils.errors import APIUnavailableError
from src.utils.formatters import create_embed, format_date_iso, parse_iso_date


class GamesCommand(commands.Cog):
    def __init__(self, bot: commands.Bot, service: BallDontLieService) -> None:
        self.bot = bot
        self.service = service

    @app_commands.command(name="jogos", description="Mostra jogos da NBA em uma data específica.")
    @app_commands.describe(data="Data no formato YYYY-MM-DD")
    async def jogos(self, interaction: discord.Interaction, data: str) -> None:
        await interaction.response.defer(thinking=True)
        try:
            target_date = parse_iso_date(data)
        except ValueError:
            await interaction.followup.send(embed=create_embed("Data inválida", "Use o formato YYYY-MM-DD.", 0xC0392B))
            return

        try:
            games = await self.service.get_games_by_date(target_date)
        except APIUnavailableError as exc:
            try:
                games = await self.bot.sportsdb_service.get_games_by_date(target_date)
            except APIUnavailableError as sportsdb_exc:
                await interaction.followup.send(embed=create_embed("API indisponível", f"{exc}\n{sportsdb_exc}", 0xC0392B))
                return

        if not games:
            await interaction.followup.send(embed=create_embed("Jogos", f"Nenhum jogo encontrado em {format_date_iso(data)}."))
            return

        embed = create_embed("Jogos da NBA", format_date_iso(data))
        for game in games[:10]:
            if "home_team" in game:
                home = game.get("home_team", {})
                visitor = game.get("visitor_team", {})
                status = game.get("status", "N/A")
                score = f'{visitor.get("abbreviation", "VIS")} {game.get("visitor_team_score", 0)} x {game.get("home_team_score", 0)} {home.get("abbreviation", "HOME")}'
                title = f'{visitor.get("full_name", "Visitante")} vs {home.get("full_name", "Mandante")}'
            else:
                home = {"abbreviation": game.get("strHomeTeamShort") or game.get("strHomeTeam", "HOME"), "full_name": game.get("strHomeTeam", "Mandante")}
                visitor = {"abbreviation": game.get("strAwayTeamShort") or game.get("strAwayTeam", "VIS"), "full_name": game.get("strAwayTeam", "Visitante")}
                status = game.get("strStatus") or game.get("strProgress") or "N/A"
                score = f'{visitor.get("abbreviation", "VIS")} {game.get("intAwayScore", "0")} x {game.get("intHomeScore", "0")} {home.get("abbreviation", "HOME")}'
                title = f'{visitor.get("full_name", "Visitante")} vs {home.get("full_name", "Mandante")}'
            embed.add_field(
                name=title,
                value=f"{score}\nStatus: {status}",
                inline=False,
            )
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    service = bot.nba_service
    await bot.add_cog(GamesCommand(bot, service))
