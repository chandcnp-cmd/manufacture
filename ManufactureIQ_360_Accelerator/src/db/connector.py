import pandas as pd
import os
import logging

logger = logging.getLogger("manufactureiq360")

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "demo")


def _read(filename: str) -> pd.DataFrame:
    path = os.path.join(DATA_DIR, filename)
    try:
        df = pd.read_csv(path)
        return df
    except Exception as e:
        logger.error(f"Could not load {filename}: {e}")
        return pd.DataFrame()


def validate_connection() -> bool:
    try:
        # In trial mode we validate via demo data presence
        test = _read("production_data.csv")
        return not test.empty
    except Exception as e:
        logger.error(f"Connection validation failed: {e}")
        return False


def load_demo_data() -> pd.DataFrame:
    return _read("production_data.csv")


def load_sensor_data() -> pd.DataFrame:
    return _read("sensor_data.csv")


def load_maintenance_logs() -> pd.DataFrame:
    return _read("maintenance_logs.csv")


def load_quality_data() -> pd.DataFrame:
    return _read("quality_data.csv")
