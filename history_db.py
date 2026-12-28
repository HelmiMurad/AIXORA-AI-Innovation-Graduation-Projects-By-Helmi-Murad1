import sqlite3
from datetime import datetime
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parent / "triage_history.db"


def init_db(db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS triage_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                rank_order INTEGER NOT NULL,
                status TEXT NOT NULL,
                priority_score REAL,
                confidence_pct REAL,
                anomaly TEXT,
                heart_rate REAL NOT NULL,
                spo2 REAL NOT NULL,
                resp_rate REAL NOT NULL,
                device_model TEXT,
                source TEXT,
                reason TEXT,
                train_acc_capped REAL
            )
            """
        )
        conn.commit()


def save_session_results(ranked_df: pd.DataFrame, train_acc_capped: float, db_path: Path = DB_PATH) -> int:
    init_db(db_path)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for _, row in ranked_df.iterrows():
        rows.append(
            (
                ts,
                str(row.get("patient_name", "مريض غير مسمى")),
                int(row.get("الترتيب", 0)),
                str(row.get("status", "")),
                float(row.get("priority_score", 0.0)),
                float(row.get("confidence_%", 0.0)),
                str(row.get("anomaly", "")),
                float(row.get("heart_rate", 0.0)),
                float(row.get("spo2", 0.0)),
                float(row.get("resp_rate", 0.0)),
                str(row.get("device_model", "Generic Watch")),
                str(row.get("source", "Manual")),
                str(row.get("reason", "")),
                float(train_acc_capped),
            )
        )

    with sqlite3.connect(db_path) as conn:
        conn.executemany(
            """
            INSERT INTO triage_sessions (
                created_at, patient_name, rank_order, status, priority_score,
                confidence_pct, anomaly, heart_rate, spo2, resp_rate,
                device_model, source, reason, train_acc_capped
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
    return len(rows)


def load_recent_sessions(limit: int = 50, db_path: Path = DB_PATH) -> pd.DataFrame:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(
            """
            SELECT id, created_at, patient_name, rank_order, status,
                   heart_rate, spo2, resp_rate, device_model, source, train_acc_capped
            FROM triage_sessions
            ORDER BY id DESC
            LIMIT ?
            """,
            conn,
            params=(int(limit),),
        )


def clear_history(db_path: Path = DB_PATH) -> None:
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM triage_sessions")
        conn.commit()