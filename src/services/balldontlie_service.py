from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

from src.services.http_client import HttpClient
from src.utils.errors import APIUnavailableError, NotFoundError


BASE_URL = "https://api.balldontlie.io/v1"


def _clean(value: str) -> str:
    return " ".join(value.strip().lower().split())


def _join_name(first_name: str, last_name: str) -> str:
    return f"{first_name} {last_name}".strip()


@dataclass(frozen=True)
class StatsRequestResult:
    player: dict[str, Any]
    entries: list[dict[str, Any]]
    source: str


class BallDontLieService:
    def __init__(self, client: HttpClient) -> None:
        self._client = client
        self._teams_cache: list[dict[str, Any]] | None = None

    async def close(self) -> None:
        await self._client.close()

    async def get_teams(self) -> list[dict[str, Any]]:
        if self._teams_cache is None:
            payload = await self._client.get_json(f"{BASE_URL}/teams")
            self._teams_cache = list(payload.get("data", []))
        return self._teams_cache

    async def find_team(self, query: str) -> dict[str, Any]:
        teams = await self.get_teams()
        normalized_query = _clean(query)

        exact_matches = [
            team
            for team in teams
            if normalized_query
            in {
                _clean(team.get("full_name", "")),
                _clean(team.get("name", "")),
                _clean(team.get("city", "")),
                _clean(team.get("abbreviation", "")),
            }
        ]
        if exact_matches:
            return exact_matches[0]

        partial_matches = [
            team
            for team in teams
            if normalized_query in _clean(team.get("full_name", ""))
            or normalized_query in _clean(team.get("city", ""))
            or normalized_query in _clean(team.get("name", ""))
        ]
        if partial_matches:
            return partial_matches[0]

        raise NotFoundError("Time não encontrado")

    async def find_player(self, query: str) -> dict[str, Any]:
        normalized_query = _clean(query)
        payload = await self._client.get_json(f"{BASE_URL}/players", params={"search": query, "per_page": 100})
        players = list(payload.get("data", []))

        if not players:
            raise NotFoundError("Jogador não encontrado")

        exact = [
            player
            for player in players
            if normalized_query
            in {
                _clean(_join_name(player.get("first_name", ""), player.get("last_name", ""))),
                _clean(player.get("first_name", "")),
                _clean(player.get("last_name", "")),
            }
        ]
        if exact:
            return exact[0]

        return players[0]

    async def get_games_by_date(self, target_date: date) -> list[dict[str, Any]]:
        payload = await self._client.get_json(f"{BASE_URL}/games", params={"dates[]": target_date.isoformat()})
        return list(payload.get("data", []))

    async def get_player_stats(self, player_id: int, season: int | None = None) -> StatsRequestResult:
        if season is not None:
            try:
                payload = await self._client.get_json(
                    f"{BASE_URL}/season_averages/general",
                    params={
                        "season": season,
                        "season_type": "regular",
                        "type": "base",
                        "player_ids[]": player_id,
                    },
                )
                data = list(payload.get("data", []))
                if data:
                    return StatsRequestResult(player=data[0].get("player", {}), entries=data, source="season_averages")
            except APIUnavailableError:
                pass

        end_date = date.today()
        start_date = date(end_date.year - 1, 10, 1)
        payload = await self._client.get_json(
            f"{BASE_URL}/stats",
            params={
                "player_ids[]": player_id,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "postseason": False,
                "per_page": 100,
            },
        )
        entries = list(payload.get("data", []))
        entries.sort(key=lambda item: item.get("game", {}).get("date", ""), reverse=True)
        if not entries:
            raise NotFoundError("Estatísticas não encontradas para o jogador")
        return StatsRequestResult(player=entries[0].get("player", {}), entries=entries[:5], source="last_games")

    async def get_standings(self, season: int) -> list[dict[str, Any]]:
        payload = await self._client.get_json(f"{BASE_URL}/standings", params={"season": season})
        return list(payload.get("data", []))

    async def get_player_team(self, player: dict[str, Any]) -> dict[str, Any] | None:
        team_id = player.get("team_id")
        if not team_id:
            return None
        teams = await self.get_teams()
        for team in teams:
            if team.get("id") == team_id:
                return team
        return None

    def format_stats_source(self, source: str) -> str:
        return {
            "season_averages": "Médias da temporada",
            "last_games": "Últimos jogos",
        }.get(source, "Dados")
