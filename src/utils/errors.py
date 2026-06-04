from __future__ import annotations


class NBABotError(Exception):
    pass


class ValidationError(NBABotError):
    pass


class NotFoundError(NBABotError):
    pass


class APIUnavailableError(NBABotError):
    pass
