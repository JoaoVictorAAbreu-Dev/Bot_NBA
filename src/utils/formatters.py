from __future__ import annotations

from datetime import date, datetime

import discord


def format_date_iso(value: str) -> str:
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")


def parse_iso_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def format_percentage(value: float | int | None) -> str:
    if value is None:
        return "N/A"
    return f"{float(value) * 100:.1f}%"


def format_minutes(value: str | int | float | None) -> str:
    if value is None:
        return "N/A"
    return str(value)


def create_embed(title: str, description: str | None = None, color: int = 0x1D428A) -> discord.Embed:
    return discord.Embed(title=title, description=description, color=color)


def chunk_lines(lines: list[str], limit: int = 1024) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in lines:
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            if current:
                chunks.append(current)
            current = line
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks
