from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.app.store import SQLiteCampaignStore


def create_payload(campaign_id: str = "campaign-1") -> dict[str, object]:
    return {
        "campaign_id": campaign_id,
        "sponsor": "GSPONSOR",
        "token": "XLM",
        "budget": 100,
        "policy": {
            "max_per_user": 50,
            "daily_limit": 80,
            "allowed_contracts": ["CCONTRACT"],
            "allowed_operations": ["hello"],
        },
    }


def make_client(tmp_path) -> tuple[TestClient, SQLiteCampaignStore]:
    app = create_app(str(tmp_path / "test.sqlite3"))
    return TestClient(app), app.state.store


def test_campaign_create_quote_pause_and_usage(tmp_path) -> None:
    client, store = make_client(tmp_path)

    created = client.post("/campaigns", json=create_payload())
    assert created.status_code == 201
    assert created.json()["remaining"] == 100
    assert client.get("/campaigns").json()[0]["campaign_id"] == "campaign-1"
    assert client.get("/campaigns/campaign-1").status_code == 200

    quote = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "campaign-1",
            "user": "GUSER",
            "contract": "CCONTRACT",
            "operation": "hello",
            "fee": 20,
        },
    )
    assert quote.status_code == 200
    assert quote.json()["approved"] is True
    assert quote.json()["reason"] == "eligible"

    store.record_usage("campaign-1", "GUSER", 40)
    over_user_cap = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "campaign-1",
            "user": "GUSER",
            "contract": "CCONTRACT",
            "operation": "hello",
            "fee": 11,
        },
    )
    assert over_user_cap.json()["reason"] == "per_user_limit_exceeded"

    paused = client.post(
        "/campaigns/campaign-1/pause", json={"paused": True}
    )
    assert paused.status_code == 200
    assert paused.json()["paused"] is True

    usage = client.get("/campaigns/campaign-1/usage")
    assert usage.json()["spent"] == 40
    assert usage.json()["remaining"] == 60
    assert usage.json()["per_user"] == [{"user": "GUSER", "spent": 40}]
    assert usage.json()["failure_reasons"] == [
        {"reason": "per_user_limit_exceeded", "count": 1}
    ]


def test_quote_enforces_allowlists_schedule_and_daily_limit(tmp_path) -> None:
    client, store = make_client(tmp_path)
    payload = create_payload("restricted")
    payload["policy"] = {
        **payload["policy"],
        "max_per_user": 100,
        "daily_limit": 70,
        "allowed_users": ["GALLOW"],
        "starts_at": (datetime.now(UTC) - timedelta(minutes=1)).isoformat(),
    }
    assert client.post("/campaigns", json=payload).status_code == 201

    denied_user = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "restricted",
            "user": "GBLOCKED",
            "contract": "CCONTRACT",
            "operation": "hello",
            "fee": 1,
        },
    )
    assert denied_user.json()["reason"] == "user_not_allowed"

    store.record_usage("restricted", "GALLOW", 75)
    over_daily_limit = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "restricted",
            "user": "GALLOW",
            "contract": "CCONTRACT",
            "operation": "hello",
            "fee": 6,
        },
    )
    assert over_daily_limit.json()["reason"] == "daily_limit_exceeded"

    denied_operation = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "restricted",
            "user": "GALLOW",
            "contract": "CCONTRACT",
            "operation": "transfer",
            "fee": 1,
        },
    )
    assert denied_operation.json()["reason"] == "operation_not_allowed"


def test_first_transaction_policy_rejects_repeated_users(tmp_path) -> None:
    client, store = make_client(tmp_path)
    payload = create_payload("first-only")
    payload["policy"] = {
        **payload["policy"],
        "first_transaction_only": True,
    }
    assert client.post("/campaigns", json=payload).status_code == 201
    quote_request = {
        "campaign_id": "first-only",
        "user": "GUSER",
        "contract": "CCONTRACT",
        "operation": "hello",
        "fee": 1,
    }

    assert client.post("/sponsor/quote", json=quote_request).json()["approved"]
    store.record_usage("first-only", "GUSER", 1)
    repeated = client.post("/sponsor/quote", json=quote_request)
    assert repeated.json()["reason"] == "first_transaction_only"


def test_missing_campaign_and_invalid_policy_are_rejected(tmp_path) -> None:
    client, _ = make_client(tmp_path)

    assert client.get("/campaigns/missing").status_code == 404
    missing_quote = client.post(
        "/sponsor/quote",
        json={
            "campaign_id": "missing",
            "user": "GUSER",
            "contract": "CCONTRACT",
            "operation": "hello",
            "fee": 1,
        },
    )
    assert missing_quote.status_code == 404
    assert client.post("/campaigns", json=create_payload()).status_code == 201
    assert client.post("/campaigns", json=create_payload()).status_code == 409

    invalid = create_payload("invalid")
    invalid["policy"] = {
        **invalid["policy"],
        "starts_at": "2026-01-01T00:00:00",
    }
    assert client.post("/campaigns", json=invalid).status_code == 422
