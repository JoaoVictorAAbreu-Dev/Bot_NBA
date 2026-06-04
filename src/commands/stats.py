from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from src.services.balldontlie_service import BallDontLieService
from src.utils.errors import APIUnavailableError, NotFoundError
from src.utils.formatters import chunk_lines, create_embed


class StatsCommand(commands.Cog):
    def __init__(self, bot: commands.Bot, service: BallDontLieService) -> None:
        self.bot = bot
        self.service = service

    @app_commands.command(name="estatisticas", description="Mostra estatísticas médias ou últimos jogos de um jogador.")
    @app_commands.describe(jogador="Nome do jogador", temporada="Temporada de início, ex: 2024")
    async def estatisticas(self, interaction: discord.Interaction, jogador: str, temporada: int) -> None:
        await interaction.response.defer(thinking=True)
        try:
            player = await self.service.find_player(jogador)
            result = await self.service.get_player_stats(int(player["id"]), temporada)
            team = await self.service.get_player_team(player)
        except NotFoundError as exc:
            await interaction.followup.send(embed=create_embed("Estatísticas", str(exc), 0xC0392B))
            return
        except APIUnavailableError as exc:
            await interaction.followup.send(embed=create_embed("API indisponível", str(exc), 0xC0392B))
            return

        full_name = f'{player.get("first_name", "")} {player.get("last_name", "")}'.strip()
        embed = create_embed(full_name, f"Fonte: {self.service.format_stats_source(result.source)}")
        if team:
            embed.add_field(name="Time", value=team.get("full_name", "N/A"), inline=True)
        embed.add_field(name="Temporada", value=str(temporada), inline=True)

        if result.source == "season_averages":
            stats = result.entries[0].get("stats", {})
            embed.add_field(name="PTS", value=str(stats.get("pts", "N/A")), inline=True)
            embed.add_field(name="REB", value=str(stats.get("reb", "N/A")), inline=True)
            embed.add_field(name="AST", value=str(stats.get("ast", "N/A")), inline=True)
            embed.add_field(name="FG%", value=str(stats.get("fg_pct", "N/A")), inline=True)
            embed.add_field(name="3P%", value=str(stats.get("fg3_pct", "N/A")), inline=True)
            embed.add_field(name="FT%", value=str(stats.get("ft_pct", "N/A")), inline=True)
        else:
            lines: list[str] = []
            for entry in result.entries[:5]:
                game = entry.get("game", {})
                lines.append(
                    f'{game.get("date", "N/A")} | PTS {entry.get("pts", 0)} | REB {entry.get("reb", 0)} | AST {entry.get("ast", 0)} | MIN {entry.get("min", "N/A")}'
                )
            for index, chunk in enumerate(chunk_lines(lines)):
                embed.add_field(
                    name="Últimos jogos" if index == 0 else f"Últimos jogos {index + 1}",
                    value=chunk,
                    inline=False,
                )

        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    service = bot.nba_service
    await bot.add_cog(StatsCommand(bot, service))
