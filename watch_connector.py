import asyncio
import pandas as pd


async def _scan_ble_devices(timeout: float = 4.0) -> list[str]:
    try:
        from bleak import BleakScanner
    except ImportError:
        return []

    devices = await BleakScanner.discover(timeout=timeout)
    return [f"{d.name or 'Unknown'} ({d.address})" for d in devices]


def scan_smartwatches() -> list[str]:
    try:
        return asyncio.run(_scan_ble_devices())
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(_scan_ble_devices())
        finally:
            loop.close()


def normalize_watch_csv(df_up: pd.DataFrame, default_device: str = "Generic Watch") -> pd.DataFrame:
    """تطبيع ملفات CSV القادمة من أي ساعة مع دعم اسم المريض."""
    rename_map = {
        "hr": "heart_rate",
        "bpm": "heart_rate",
        "heart rate": "heart_rate",
        "pulse": "heart_rate",
        "oxygen": "spo2",
        "spo2_%": "spo2",
        "respiratory_rate": "resp_rate",
        "rr": "resp_rate",
        "breathing_rate": "resp_rate",
        "name": "patient_name",
        "patient": "patient_name",
        "patient_id": "patient_name",
    }
    df = df_up.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.rename(columns=rename_map)

    if "patient_name" not in df.columns:
        df["patient_name"] = [f"مريض {i + 1}" for i in range(len(df))]

    for col in ["heart_rate", "spo2", "resp_rate"]:
        if col not in df.columns:
            df[col] = None

    if "device_model" not in df.columns:
        df["device_model"] = default_device

    df["source"] = "Smartwatch"
    return df[["patient_name", "heart_rate", "spo2", "resp_rate", "device_model", "source"]].head(5)