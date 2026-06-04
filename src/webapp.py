from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.config import get_settings
from src.runtime import AppRuntime, create_runtime
from src.utils.errors import APIUnavailableError, NotFoundError
from src.utils.formatters import parse_iso_date
from src.services.quiz_service import pick_quiz_question


ROOT_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = ROOT_DIR / "frontend"


def _current_season() -> int:
    today = date.today()
    return today.year if today.month >= 10 else today.year - 1


def _runtime(request: Request) -> AppRuntime:
    return request.app.state.runtime


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings(require_discord_token=False, require_api_key=False)
    runtime = create_runtime(settings)
    app.state.runtime = runtime
    try:
        yield
    finally:
        await runtime.close()


app = FastAPI(title="Bot NBA Dashboard", lifespan=lifespan)
app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
async def health(request: Request) -> dict[str, Any]:
    settings = _runtime(request).settings
    return {
        "ok": True,
        "discord_configured": bool(settings.discord_token),
        "balldontlie_configured": bool(settings.balldontlie_api_key),
        "thesportsdb_configured": bool(settings.thesportsdb_api_key),
    }


@app.get("/api/time")
async def api_time(request: Request, nome: str) -> dict[str, Any]:
    runtime = _runtime(request)
    try:
        team = await runtime.nba_service.find_team(nome)
        source = "balldontlie"
    except (NotFoundError, APIUnavailableError):
        try:
            fallback = await runtime.sportsdb_service.search_team(nome)
        except APIUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        if fallback is None:
            raise HTTPException(status_code=404, detail="Time não encontrado")
        team = runtime.sportsdb_service.to_team_profile(fallback)
        source = "thesportsdb"
    return {"source": source, "team": team}


@app.get("/api/player")
async def api_player(request: Request, nome: str) -> dict[str, Any]:
    runtime = _runtime(request)
    try:
        player = await runtime.nba_service.find_player(nome)
        team = await runtime.nba_service.get_player_team(player)
        source = "balldontlie"
    except (NotFoundError, APIUnavailableError):
        try:
            fallback = await runtime.sportsdb_service.search_player(nome)
        except APIUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        if fallback is None:
            raise HTTPException(status_code=404, detail="Jogador não encontrado")
        player = runtime.sportsdb_service.to_player_profile(fallback)
        team = None
        source = "thesportsdb"

    return {
        "source": source,
        "player": player,
        "team": team,
    }


@app.get("/api/games")
async def api_games(request: Request, data: str) -> dict[str, Any]:
    runtime = _runtime(request)
    try:
        target_date = parse_iso_date(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Data inválida. Use YYYY-MM-DD.") from exc

    try:
        games = await runtime.nba_service.get_games_by_date(target_date)
        source = "balldontlie"
    except APIUnavailableError:
        try:
            games = await runtime.sportsdb_service.get_games_by_date(target_date)
        except APIUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        source = "thesportsdb"

    return {"source": source, "games": games, "date": target_date.isoformat()}


@app.get("/api/standings")
async def api_standings(request: Request) -> dict[str, Any]:
    runtime = _runtime(request)
    season = _current_season()
    try:
        standings = await runtime.nba_service.get_standings(season)
    except APIUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"season": season, "standings": standings}


@app.get("/api/quiz")
async def api_quiz() -> dict[str, Any]:
    question = pick_quiz_question(42)
    return {
        "question": question.question,
        "options": question.options,
        "correct_index": question.correct_index,
        "explanation": question.explanation,
    }
