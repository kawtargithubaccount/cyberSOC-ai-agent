
import sqlite3
import uuid
import json

from datetime import datetime, timezone
from pathlib import Path


class AlertManager:

    def __init__(self, db_path="../Data/cybersoc_alerts.db"):

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._create_table()

    def _create_table(self):

        with sqlite3.connect(self.db_path) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    attack_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    confidence REAL,
                    recommendation TEXT,
                    status TEXT NOT NULL,
                    details TEXT
                )
            """)

    def create_alert(self, agent_result):

        detection = agent_result["detection"]
        analysis = agent_result["security_analysis"]

        alert_id = str(uuid.uuid4())

        timestamp = datetime.now(timezone.utc).isoformat()

        alert = {
            "alert_id": alert_id,
            "timestamp": timestamp,
            "attack_type": analysis["attack_type"],
            "severity": analysis["severity"],
            "confidence": analysis["confidence"],
            "recommendation": analysis["recommendation"],
            "status": "NEW",
            "details": json.dumps(detection)
        }

        with sqlite3.connect(self.db_path) as conn:

            conn.execute("""
                INSERT INTO alerts VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                alert["alert_id"],
                alert["timestamp"],
                alert["attack_type"],
                alert["severity"],
                alert["confidence"],
                alert["recommendation"],
                alert["status"],
                alert["details"]
            ))

        return alert

    def get_all_alerts(self):

        with sqlite3.connect(self.db_path) as conn:

            conn.row_factory = sqlite3.Row

            rows = conn.execute("""
                SELECT * FROM alerts
                ORDER BY timestamp DESC
            """).fetchall()

            return [dict(row) for row in rows]

    def update_status(self, alert_id, new_status):

        allowed_statuses = [
            "NEW",
            "INVESTIGATING",
            "RESOLVED"
        ]

        if new_status not in allowed_statuses:
            raise ValueError("Invalid alert status")

        with sqlite3.connect(self.db_path) as conn:

            cursor = conn.execute("""
                UPDATE alerts
                SET status = ?
                WHERE alert_id = ?
            """, (new_status, alert_id))

            return cursor.rowcount > 0
