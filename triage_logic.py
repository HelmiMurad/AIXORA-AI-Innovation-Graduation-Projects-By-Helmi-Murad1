RISK_LABELS = {
    2: ("حرج / طوارئ", 300),
    1: ("عاجل / متابعة", 200),
    0: ("مستقر", 100),
}


def build_reason(row: dict, anomaly: bool) -> str:
    reasons = []
    if row["spo2"] < 90:
        reasons.append(f"هبوط أكسجين ({row['spo2']}%)")
    elif row["spo2"] < 94:
        reasons.append(f"أكسجين منخفض ({row['spo2']}%)")

    if row["heart_rate"] > 125 or row["heart_rate"] < 48:
        reasons.append(f"نبض حرج ({row['heart_rate']})")
    elif row["heart_rate"] > 100 or row["heart_rate"] < 58:
        reasons.append(f"نبض غير معتاد ({row['heart_rate']})")

    if row["resp_rate"] > 28 or row["resp_rate"] < 9:
        reasons.append(f"تنفس حرج ({row['resp_rate']})")
    elif row["resp_rate"] > 21:
        reasons.append(f"تسارع تنفس ({row['resp_rate']})")

    if anomaly:
        reasons.append("نمط شاذ IsolationForest")

    return "، ".join(reasons) if reasons else "المؤشرات ضمن النطاق الطبيعي"


def rank_patients(records: list[dict], engine) -> list[dict]:
    enriched = []
    for rec in records:
        pred = engine.predict_row(rec)
        label, base_score = RISK_LABELS[pred["risk_level"]]
        score = base_score + (35 if pred["anomaly"] else 0) + (rec["spo2"] < 90) * 20

        enriched.append({
            **rec,
            "risk_level": pred["risk_level"],
            "status": label,
            "confidence_%": pred["risk_confidence"],
            "anomaly": "نعم" if pred["anomaly"] else "لا",
            "priority_score": score,
            "reason": build_reason(rec, pred["anomaly"]),
        })

    return sorted(enriched, key=lambda x: x["priority_score"], reverse=True)