REPORT = {
    "title": "Bribe at the permit office",
    "description": "An official asked me for cash to process my permit.",
    "category": "CORRUPTION",
    "county": "Nairobi",
    "anonymous": True,
}


def submit(client, headers=None, **over):
    return client.post("/reports", json={**REPORT, **over}, headers=headers or {})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_anonymous_submit_and_track(client):
    res = submit(client)
    assert res.status_code == 201
    code = res.json()["tracking_code"]
    assert code.startswith("SU-")
    tracked = client.get(f"/reports/track/{code.lower()}")
    assert tracked.status_code == 200
    body = tracked.json()
    assert body["status"] == "SUBMITTED"
    assert "reporter_id" not in body and "description" not in body


def test_track_unknown_code(client):
    assert client.get("/reports/track/SU-NOPE0000").status_code == 404


def test_validation_rejects_short_title(client):
    assert submit(client, title="hi").status_code == 422


def test_register_and_login(client):
    res = client.post("/auth/register", json={"email": "a@example.com", "name": "A", "password": "longenough1"})
    assert res.status_code == 201
    assert res.json()["user"]["role"] == "citizen"
    dup = client.post("/auth/register", json={"email": "a@example.com", "name": "A", "password": "longenough1"})
    assert dup.status_code == 409
    bad = client.post("/auth/login", json={"email": "a@example.com", "password": "wrongpass"})
    assert bad.status_code == 401


def test_queue_requires_authentication(client):
    assert client.get("/reports").status_code == 401


def test_citizen_cannot_use_officer_queue(client, citizen_headers):
    assert client.get("/reports", headers=citizen_headers).status_code == 403


def test_citizen_cannot_change_status(client, citizen_headers):
    rid = client.post("/reports", json=REPORT).json()
    queue_id = 1
    res = client.patch(f"/reports/{queue_id}/status", json={"status": "UNDER_REVIEW"}, headers=citizen_headers)
    assert res.status_code == 403 and rid


def test_officer_lifecycle(client, officer_headers):
    submit(client)
    q = client.get("/reports", headers=officer_headers).json()
    rid = q[0]["id"]

    skip = client.patch(f"/reports/{rid}/status", json={"status": "RESOLVED"}, headers=officer_headers)
    assert skip.status_code == 409

    for step in ["UNDER_REVIEW", "INVESTIGATING", "RESOLVED"]:
        res = client.patch(
            f"/reports/{rid}/status", json={"status": step, "note": f"moved to {step}"}, headers=officer_headers
        )
        assert res.status_code == 200, res.text
    body = res.json()
    assert body["status"] == "RESOLVED" and body["resolved_at"] is not None
    assert [h["to_status"] for h in body["history"]] == ["SUBMITTED", "UNDER_REVIEW", "INVESTIGATING", "RESOLVED"]

    again = client.patch(f"/reports/{rid}/status", json={"status": "DISMISSED"}, headers=officer_headers)
    assert again.status_code == 409


def test_logged_in_non_anonymous_report_shows_in_mine(client, citizen_headers):
    submit(client, headers=citizen_headers, anonymous=False)
    submit(client, headers=citizen_headers, anonymous=True)
    mine = client.get("/reports/mine", headers=citizen_headers).json()
    assert len(mine) == 1


def test_stats(client):
    submit(client)
    stats = client.get("/stats").json()
    assert stats["total"] == 1
    assert stats["by_status"]["SUBMITTED"] == 1
    assert stats["average_days_to_resolve"] is None
