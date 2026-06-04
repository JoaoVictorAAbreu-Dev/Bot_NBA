from __future__ import annotations

from dataclasses import dataclass

from src.config import Settings
from src.services.balldontlie_service import BallDontLieService
from src.services.http_client import HttpClient
from src.services.thesportsdb_service import TheSportsDBService


@dataclass
class AppRuntime:
    settings: Settings
    http_client: HttpClient
    nba_service: BallDontLieService
    sportsdb_service: TheSportsDBService

    async def close(self) -> None:
        await self.nba_service.close()
        await self.sportsdb_service.close()


def create_runtime(settings: Settings) -> AppRuntime:
    http_client = HttpClient(settings.balldontlie_api_key)
    nba_service = BallDontLieService(http_client)
    sportsdb_service = TheSportsDBService(settings.thesportsdb_api_key, settings.thesportsdb_league_id)
    return AppRuntime(
        settings=settings,
        http_client=http_client,
        nba_service=nba_service,
        sportsdb_service=sportsdb_service,
    )
