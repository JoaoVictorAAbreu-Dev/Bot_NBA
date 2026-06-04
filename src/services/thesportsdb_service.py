from __future__ import annotations

from datetime import date
from typing import Any

import aiohttp

from src.utils.errors import APIUnavailableError, NotFoundError


BASE_URL = "https://www.thesportsdb.com/api/v1/json"


def _clean(value: str) -> str:
    return " ".join(value.strip().lower().split())


class TheSportsDBService:
    def __init__(self, api_key: str, league_id: int = 4387) -> None:
        self._api_key = api_key or "123"
        self._league_id = league_id
        self._session: aiohttp.ClientSession | None = None

    async def _get_json(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20))

        try:
            async with self._session.get(f"{BASE_URL}/{self._api_key}/{path}", params=params) as response:
                payload = await response.json(content_type=None)

                if response.status == 429:
                    raise APIUnavailableError("TheSportsDB limitou as requisições temporariamente")
                if response.status >= 500:
                    raise APIUnavailableError("TheSportsDB fora do ar")
                if response.status >= 400:
                    message = payload.get("error") or payload.get("message") or "Falha ao consultar TheSportsDB"
                    raise APIUnavailableError(message)

                return payload
        except aiohttp.ClientError as exc:
            raise APIUnavailableError("TheSportsDB fora do ar") from exc

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    async def lookup_event(self, event_id: int) -> dict[str, Any] | None:
        payload = await self._get_json("lookup/event.php", params={"id": event_id})
        events = payload.get("events") or []
        return events[0] if events else None

    async def lookup_events(self, event_ids: list[int]) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for event_id in event_ids:
            event = await self.lookup_event(event_id)
            if event:
                results.append(event)
        return results

    async def get_games_by_date(self, target_date: date) -> list[dict[str, Any]]:
        payload = await self._get_json(
            "eventsday.php",
            params={
                "d": target_date.isoformat(),
                "l": self._league_id,
            },
        )
        return list(payload.get("events") or [])

    async def search_team(self, query: str) -> dict[str, Any] | None:
        payload = await self._get_json("searchteams.php", params={"t": query})
        teams = payload.get("teams") or []
        normalized_query = _clean(query)
        exact = [team for team in teams if normalized_query in {_clean(team.get("strTeam", "")), _clean(team.get("strCity", ""))}]
        if exact:
            return exact[0]
        return teams[0] if teams else None

    async def search_player(self, query: str) -> dict[str, Any] | None:
        payload = await self._get_json("searchplayers.php", params={"p": query})
        players = payload.get("player") or []
        normalized_query = _clean(query)
        exact = [player for player in players if normalized_query in {_clean(player.get("strPlayer", ""))}]
        if exact:
            return exact[0]
        return players[0] if players else None

    @staticmethod
    def to_team_profile(team: dict[str, Any]) -> dict[str, Any]:
        return {
            "full_name": team.get("strTeam") or "N/A",
            "city": team.get("strStadiumLocation") or team.get("strLocation") or "N/A",
            "conference": team.get("strLeague") or "N/A",
            "division": team.get("strDivision") or "N/A",
            "abbreviation": team.get("strTeamShort") or team.get("strTeam") or "N/A",
        }

    @staticmethod
    def to_player_profile(player: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": player.get("idPlayer"),
            "first_name": (player.get("strPlayer") or "").split(" ", 1)[0],
            "last_name": (player.get("strPlayer") or "").split(" ", 1)[1] if len((player.get("strPlayer") or "").split(" ", 1)) > 1 else "",
            "position": player.get("strPosition") or "N/A",
            "height": player.get("strHeight") or "N/A",
            "weight": player.get("strWeight") or "N/A",
            "college": player.get("strCollege") or "N/A",
            "country": player.get("strNationality") or "N/A",
            "draft_year": player.get("dateBorn", "")[:4] or None,
            "draft_round": None,
            "draft_number": None,
            "team_id": None,
        }
