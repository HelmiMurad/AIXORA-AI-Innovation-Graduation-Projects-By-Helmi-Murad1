import numpy as np
import pandas as pd

PATIENT_IDS = ["P1", "P2", "P3", "P4", "P5"]
SOURCES = ["Smartwatch", "Manual"]


def generate_training_data(n_samples: int = 1800, seed: int = 42) -> pd.DataFrame:
    """توليد بيانات طبية من 3 مؤشرات متوفرة في معظم الساعات الذكية مع تداخل واقعي."""
    rng = np.random.default_rng(seed)
    labels = rng.choice([0, 1, 2], size=n_samples, p=[0.55, 0.28, 0.17])
    rows = []

    for label in labels:
        noisy_flip = rng.random() < 0.12
        effective_label = (label + 1) % 3 if noisy_flip else label

        if effective_label == 0:  # مستقر
            hr = rng.normal(76, 13)
            spo2 = rng.normal(96.8, 2.0)
            resp = rng.normal(15.5, 2.6)
        elif effective_label == 1:  # عاجل
            hr = rng.choice([rng.normal(104, 14), rng.normal(56, 9)])
            spo2 = rng.normal(92.5, 2.6)
            resp = rng.normal(22.0, 3.4)
        else:  # حرج
            hr = rng.choice([rng.normal(134, 17), rng.normal(44, 10)])
            spo2 = rng.normal(85.5, 4.8)
            resp = rng.normal(29.5, 4.5)

        rows.append({
            "heart_rate": round(float(np.clip(hr, 32, 200)), 1),
            "spo2": round(float(np.clip(spo2, 65, 100)), 1),
            "resp_rate": round(float(np.clip(resp, 7, 44)), 1),
            "risk_level": int(label),
        })

    return pd.DataFrame(rows)