"""SQLite-backed trip plan persistence."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ..models.schemas import TripPlan, TripPlanSummary


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class TripPlanStore:
    """Persist trip plans in a local SQLite database."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        default_path = Path(__file__).resolve().parents[2] / "data" / "trip_plans.db"
        self.db_path = Path(db_path or os.getenv("TRIP_PLAN_DB_PATH", default_path))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS trip_plans (
                    id TEXT PRIMARY KEY,
                    device_id TEXT NOT NULL,
                    city TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    travel_days INTEGER NOT NULL,
                    overall_suggestions TEXT NOT NULL,
                    plan_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_trip_plans_device_updated
                ON trip_plans (device_id, updated_at DESC)
                """
            )
            connection.commit()

    def create_plan(self, device_id: str, plan: TripPlan) -> dict:
        plan_id = str(uuid.uuid4())
        timestamp = _utc_now_iso()
        payload = self._serialize_plan(plan)

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO trip_plans (
                    id, device_id, city, start_date, end_date, travel_days,
                    overall_suggestions, plan_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plan_id,
                    device_id,
                    plan.city,
                    plan.start_date,
                    plan.end_date,
                    len(plan.days),
                    plan.overall_suggestions,
                    payload,
                    timestamp,
                    timestamp,
                ),
            )
            connection.commit()

        return self.get_plan(device_id, plan_id)

    def list_plans(self, device_id: str) -> list[TripPlanSummary]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, city, start_date, end_date, travel_days,
                       overall_suggestions, created_at, updated_at
                FROM trip_plans
                WHERE device_id = ?
                ORDER BY updated_at DESC
                """,
                (device_id,),
            ).fetchall()

        return [
            TripPlanSummary(
                plan_id=row["id"],
                city=row["city"],
                start_date=row["start_date"],
                end_date=row["end_date"],
                travel_days=row["travel_days"],
                overall_suggestions=row["overall_suggestions"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
            for row in rows
        ]

    def get_plan(self, device_id: str, plan_id: str) -> Optional[dict]:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, city, start_date, end_date, travel_days,
                       overall_suggestions, plan_json, created_at, updated_at
                FROM trip_plans
                WHERE id = ? AND device_id = ?
                """,
                (plan_id, device_id),
            ).fetchone()

        if row is None:
            return None

        return {
            "plan_id": row["id"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "data": TripPlan(**json.loads(row["plan_json"])),
        }

    def update_plan(self, device_id: str, plan_id: str, plan: TripPlan) -> Optional[dict]:
        existing = self.get_plan(device_id, plan_id)
        if existing is None:
            return None

        timestamp = _utc_now_iso()
        payload = self._serialize_plan(plan)

        with self._connect() as connection:
            connection.execute(
                """
                UPDATE trip_plans
                SET city = ?,
                    start_date = ?,
                    end_date = ?,
                    travel_days = ?,
                    overall_suggestions = ?,
                    plan_json = ?,
                    updated_at = ?
                WHERE id = ? AND device_id = ?
                """,
                (
                    plan.city,
                    plan.start_date,
                    plan.end_date,
                    len(plan.days),
                    plan.overall_suggestions,
                    payload,
                    timestamp,
                    plan_id,
                    device_id,
                ),
            )
            connection.commit()

        updated = self.get_plan(device_id, plan_id)
        if updated is None:
            return None
        updated["created_at"] = existing["created_at"]
        return updated

    def delete_plan(self, device_id: str, plan_id: str) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM trip_plans WHERE id = ? AND device_id = ?",
                (plan_id, device_id),
            )
            connection.commit()

        return cursor.rowcount > 0

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _serialize_plan(plan: TripPlan) -> str:
        return json.dumps(plan.model_dump(), ensure_ascii=False)


_trip_plan_store: Optional[TripPlanStore] = None


def get_trip_plan_store() -> TripPlanStore:
    global _trip_plan_store
    if _trip_plan_store is None:
        _trip_plan_store = TripPlanStore()
    return _trip_plan_store
