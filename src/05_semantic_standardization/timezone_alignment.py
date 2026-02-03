import pandas as pd


def align_timezone(df: pd.DataFrame, tz: str = "UTC") -> pd.DataFrame:
    if df["timestamp"].dt.tz is None:
        df["timestamp"] = df["timestamp"].dt.tz_localize(tz)
    else:
        df["timestamp"] = df["timestamp"].dt.tz_convert(tz)

    return df
