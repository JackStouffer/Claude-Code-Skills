from dataclasses import dataclass

from flask import request, session

from app.db import get_api_key, get_user


@dataclass
class Principal:
    kind: str  # "user" (browser session) or "api_key" (integration)
    id: int
    org_id: int


def current_principal():
    """Browser users authenticate with a session cookie. Integrations send an
    org-scoped API key; one org can have many keys, and a key has no user."""
    token = request.headers.get("X-Api-Key")
    if token:
        key = get_api_key(token)
        if key is None:
            return None
        return Principal(kind="api_key", id=key["id"], org_id=key["org_id"])
    user_id = session.get("user_id")
    if user_id is None:
        return None
    user = get_user(user_id)
    return Principal(kind="user", id=user["id"], org_id=user["org_id"])
