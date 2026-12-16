from app.main import app


def test_export_requires_auth():
    client = app.test_client()
    assert client.get("/export").status_code == 401


def test_export_with_api_key():
    client = app.test_client()
    resp = client.get("/export", headers={"X-Api-Key": "k-abc"})
    assert resp.status_code == 200
    assert resp.data.startswith(b"org_id,n")
