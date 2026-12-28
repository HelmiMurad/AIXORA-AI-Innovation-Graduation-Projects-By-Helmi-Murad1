import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parent / "triage_history.db"


def get_patient_trend(
    patient_name: str,
    current_hr: float,
    current_spo2: float,
    current_resp: float,
    db_path: Path = DB_PATH,
) -> dict:
    """مقارنة القراءة الحالية بآخر قراءة محفوظة لنفس المريض في SQLite."""
    if not db_path.exists():
        return {"trend_label": "أول قراءة", "delta_text": "لا يوجد سجل سابق"}

    try:
        with sqlite3.connect(db_path) as conn:
            df = pd.read_sql_query(
                """
                SELECT heart_rate, spo2, resp_rate, created_at
                FROM triage_sessions
                WHERE patient_name = ?
                ORDER BY id DESC
                LIMIT 1
                """,
                conn,
                params=(str(patient_name),),
            )
    except sqlite3.Error:
        return {"trend_label": "أول قراءة", "delta_text": "لا يوجد سجل سابق"}

    if df.empty:
        return {"trend_label": "أول قراءة", "delta_text": "لا يوجد سجل سابق"}

    prev = df.iloc[0]
    d_hr = round(float(current_hr) - float(prev["heart_rate"]), 1)
    d_spo2 = round(float(current_spo2) - float(prev["spo2"]), 1)
    d_resp = round(float(current_resp) - float(prev["resp_rate"]), 1)

    # تقييم التغير السريري: هبوط SpO2 أو قفزة كبيرة في HR/Resp تعني تدهوراً
    worsening_score = 0
    if d_spo2 <= -3.0:
        worsening_score += 2
    elif d_spo2 <= -1.5:
        worsening_score += 1

    if abs(d_hr) >= 18.0:
        worsening_score += 1
    if d_resp >= 5.0:
        worsening_score += 1

    improving_score = 0
    if d_spo2 >= 2.0 and current_spo2 >= prev["spo2"]:
        improving_score += 1
    if abs(float(current_hr) - 75.0) + 3.0 < abs(float(prev["heart_rate"]) - 75.0):
        improving_score += 1

    if worsening_score >= 2:
        label = "تدهور سريع ↓"
    elif worsening_score == 1:
        label = "تدهور طفيف ↓"
    elif improving_score >= 1:
        label = "تحسن ↑"
    else:
        label = "ثابت —"

    delta_text = f"ΔHR: {d_hr:+.1f} | ΔSpO2: {d_spo2:+.1f} | Δتنفس: {d_resp:+.1f}"
    return {"trend_label": label, "delta_text": delta_text}