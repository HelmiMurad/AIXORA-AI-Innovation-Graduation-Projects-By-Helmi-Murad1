def evaluate_patient_rules(row: dict, pred: dict) -> dict:
    """محرك قواعد معرفية قابلة للتفسير يفصل تنبيه القاعدة عن توقع النموذج."""
    hr = float(row["heart_rate"])
    spo2 = float(row["spo2"])
    resp = float(row["resp_rate"])
    anomaly = bool(pred["anomaly"])
    model_risk = int(pred["risk_level"])

    triggered_rules = []
    rule_risk = 0

    if spo2 < 90:
        triggered_rules.append(f"R1: هبوط أكسجين حاد (SpO2 = {spo2}% < 90%)")
        rule_risk = max(rule_risk, 2)
    elif spo2 < 94:
        triggered_rules.append(f"R2: انخفاض أكسجين متوسط (SpO2 = {spo2}% < 94%)")
        rule_risk = max(rule_risk, 1)

    if hr > 125 or hr < 48:
        triggered_rules.append(f"R3: اضطراب نبض حرج (HR = {hr} bpm)")
        rule_risk = max(rule_risk, 2)
    elif hr > 100 or hr < 58:
        triggered_rules.append(f"R4: نبض خارج النطاق المعتاد (HR = {hr} bpm)")
        rule_risk = max(rule_risk, 1)

    if resp > 28 or resp < 9:
        triggered_rules.append(f"R5: معدل تنفس حرج ({resp} / دقيقة)")
        rule_risk = max(rule_risk, 2)
    elif resp > 21:
        triggered_rules.append(f"R6: تسارع تنفس ({resp} / دقيقة)")
        rule_risk = max(rule_risk, 1)

    if anomaly:
        triggered_rules.append("R7: نمط شاذ رصده IsolationForest مقارنة بالتوزيع العام")

    if not triggered_rules:
        triggered_rules.append("R0: جميع المؤشرات الثلاثة ضمن الحدود الطبيعية")

    if rule_risk == model_risk:
        alignment = "تطابق كامل بين القاعدة الطبية ونموذج الذكاء الاصطناعي"
    elif rule_risk > model_risk:
        alignment = "تنبيه: القاعدة الطبية أعلى خطورة من النموذج — يُقدّم الفحص السريري"
    else:
        alignment = "ملاحظة: النموذج يشير لخطورة أعلى من القاعدة المباشرة — يُنصح بالمراجعة"

    return {
        "rule_risk": rule_risk,
        "triggered_rules": triggered_rules,
        "alignment": alignment,
    }