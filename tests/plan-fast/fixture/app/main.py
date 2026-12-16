from flask import Flask

from app import settings
from app.auth import current_principal
from app.errors import api_error
from app.export import build_csv

app = Flask(__name__)
app.secret_key = settings.SECRET_KEY


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/export")
def export():
    principal = current_principal()
    if principal is None:
        return api_error(401, "unauthenticated", "Log in or send an API key.")
    return build_csv(principal.org_id), 200, {"Content-Type": "text/csv"}
