def test_dossier_build_requires_plan(client):
    r = client.post("/dossier/build", json={"runId": "missing", "user_id": "demo"})
    assert r.status_code in (400, 500)
