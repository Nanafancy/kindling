import json
import os
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from .schemas import CampaignCreate, CampaignPolicy, CampaignSummary


class CampaignStore(Protocol):
    def create_campaign(self, campaign: CampaignCreate) -> CampaignSummary: ...

    def list_campaigns(self) -> list[CampaignSummary]: ...

    def get_campaign(self, campaign_id: str) -> CampaignSummary | None: ...

    def set_paused(self, campaign_id: str, paused: bool) -> CampaignSummary | None: ...

    def quote(
        self, campaign_id: str, user: str, contract: str, operation: str, fee: int
    ) -> str: ...

    def get_usage(self, campaign_id: str) -> dict[str, object] | None: ...


class SQLiteCampaignStore:
    def __init__(self, database_path: str | Path | None = None) -> None:
        configured_path = database_path or os.getenv("KINDLING_DATABASE_PATH")
        self.database_path = (
            Path(configured_path)
            if configured_path
            else Path(__file__).resolve().parents[1] / "kindling.sqlite3"
        )
        if str(self.database_path) != ":memory:":
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.database_path), timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS campaigns (
                    campaign_id TEXT PRIMARY KEY,
                    sponsor TEXT NOT NULL,
                    token TEXT NOT NULL,
                    budget INTEGER NOT NULL CHECK (budget > 0),
                    paused INTEGER NOT NULL DEFAULT 0,
                    policy_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                    user TEXT NOT NULL,
                    amount INTEGER NOT NULL CHECK (amount > 0),
                    occurred_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS usage_campaign_time
                    ON usage(campaign_id, occurred_at);
                CREATE INDEX IF NOT EXISTS usage_campaign_user
                    ON usage(campaign_id, user);
                CREATE TABLE IF NOT EXISTS quote_failures (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    @staticmethod
    def _serialize_policy(policy: CampaignPolicy) -> str:
        return json.dumps(policy.model_dump(mode="json"))

    @staticmethod
    def _campaign_from_row(row: sqlite3.Row, spent: int = 0) -> CampaignSummary:
        budget = int(row["budget"])
        return CampaignSummary(
            campaign_id=row["campaign_id"],
            sponsor=row["sponsor"],
            token=row["token"],
            budget=budget,
            spent=spent,
            remaining=budget - spent,
            paused=bool(row["paused"]),
            policy=CampaignPolicy.model_validate_json(row["policy_json"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    @staticmethod
    def _spent(connection: sqlite3.Connection, campaign_id: str) -> int:
        row = connection.execute(
            "SELECT COALESCE(SUM(amount), 0) AS spent FROM usage WHERE campaign_id = ?",
            (campaign_id,),
        ).fetchone()
        return int(row["spent"])

    def create_campaign(self, campaign: CampaignCreate) -> CampaignSummary:
        created_at = datetime.now(UTC).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO campaigns
                    (campaign_id, sponsor, token, budget, policy_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    campaign.campaign_id,
                    campaign.sponsor,
                    campaign.token,
                    campaign.budget,
                    self._serialize_policy(campaign.policy),
                    created_at,
                ),
            )
            row = connection.execute(
                "SELECT * FROM campaigns WHERE campaign_id = ?",
                (campaign.campaign_id,),
            ).fetchone()
            return self._campaign_from_row(row)

    def list_campaigns(self) -> list[CampaignSummary]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM campaigns ORDER BY created_at DESC, campaign_id"
            ).fetchall()
            return [
                self._campaign_from_row(
                    row, self._spent(connection, row["campaign_id"])
                )
                for row in rows
            ]

    def get_campaign(self, campaign_id: str) -> CampaignSummary | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM campaigns WHERE campaign_id = ?", (campaign_id,)
            ).fetchone()
            if row is None:
                return None
            return self._campaign_from_row(row, self._spent(connection, campaign_id))

    def set_paused(self, campaign_id: str, paused: bool) -> CampaignSummary | None:
        with self._connect() as connection:
            connection.execute(
                "UPDATE campaigns SET paused = ? WHERE campaign_id = ?",
                (int(paused), campaign_id),
            )
            row = connection.execute(
                "SELECT * FROM campaigns WHERE campaign_id = ?", (campaign_id,)
            ).fetchone()
            if row is None:
                return None
            return self._campaign_from_row(row, self._spent(connection, campaign_id))

    def quote(
        self, campaign_id: str, user: str, contract: str, operation: str, fee: int
    ) -> str:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM campaigns WHERE campaign_id = ?", (campaign_id,)
            ).fetchone()
            if row is None:
                return "campaign_not_found"

            campaign = self._campaign_from_row(
                row, self._spent(connection, campaign_id)
            )
            policy = campaign.policy
            now = datetime.now(UTC)
            reason = "eligible"

            if campaign.paused:
                reason = "campaign_paused"
            elif policy.starts_at and now < policy.starts_at:
                reason = "campaign_not_started"
            elif policy.expires_at and now >= policy.expires_at:
                reason = "campaign_expired"
            elif policy.allowed_users and user not in policy.allowed_users:
                reason = "user_not_allowed"
            elif contract not in policy.allowed_contracts:
                reason = "contract_not_allowed"
            elif operation not in policy.allowed_operations:
                reason = "operation_not_allowed"
            else:
                user_row = connection.execute(
                    """
                    SELECT COALESCE(SUM(amount), 0) AS spent, COUNT(*) AS transactions
                    FROM usage WHERE campaign_id = ? AND user = ?
                    """,
                    (campaign_id, user),
                ).fetchone()
                if policy.first_transaction_only and user_row["transactions"] > 0:
                    reason = "first_transaction_only"
                elif int(user_row["spent"]) + fee > policy.max_per_user:
                    reason = "per_user_limit_exceeded"
                else:
                    start_of_day = now.replace(
                        hour=0, minute=0, second=0, microsecond=0
                    ).isoformat()
                    daily_row = connection.execute(
                        """
                        SELECT COALESCE(SUM(amount), 0) AS spent
                        FROM usage WHERE campaign_id = ? AND occurred_at >= ?
                        """,
                        (campaign_id, start_of_day),
                    ).fetchone()
                    if int(daily_row["spent"]) + fee > policy.daily_limit:
                        reason = "daily_limit_exceeded"
                    elif campaign.remaining < fee:
                        reason = "budget_exceeded"

            if reason != "eligible":
                connection.execute(
                    """
                    INSERT INTO quote_failures (campaign_id, reason, created_at)
                    VALUES (?, ?, ?)
                    """,
                    (campaign_id, reason, now.isoformat()),
                )
            return reason

    def get_usage(self, campaign_id: str) -> dict[str, object] | None:
        with self._connect() as connection:
            campaign = connection.execute(
                "SELECT * FROM campaigns WHERE campaign_id = ?", (campaign_id,)
            ).fetchone()
            if campaign is None:
                return None
            rows = connection.execute(
                """
                SELECT user, SUM(amount) AS spent
                FROM usage WHERE campaign_id = ?
                GROUP BY user ORDER BY spent DESC, user
                """,
                (campaign_id,),
            ).fetchall()
            failures = connection.execute(
                """
                SELECT reason, COUNT(*) AS count
                FROM quote_failures WHERE campaign_id = ?
                GROUP BY reason ORDER BY count DESC, reason
                """,
                (campaign_id,),
            ).fetchall()
            spent = self._spent(connection, campaign_id)
            return {
                "campaign_id": campaign_id,
                "token": campaign["token"],
                "spent": spent,
                "remaining": int(campaign["budget"]) - spent,
                "per_user": [{"user": row["user"], "spent": row["spent"]} for row in rows],
                "failure_reasons": [
                    {"reason": row["reason"], "count": row["count"]}
                    for row in failures
                ],
            }

    def record_usage(
        self,
        campaign_id: str,
        user: str,
        amount: int,
        occurred_at: datetime | None = None,
    ) -> None:
        """Internal hook for a future verified on-chain usage indexer."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO usage (campaign_id, user, amount, occurred_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    campaign_id,
                    user,
                    amount,
                    (occurred_at or datetime.now(UTC)).astimezone(UTC).isoformat(),
                ),
            )
