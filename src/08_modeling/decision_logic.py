from pathlib import Path
import pandas as pd

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

IF_PATH = PROJECT_ROOT / "data" / "05_predictions" / "isolation_forest_predictions.parquet"
STL_PATH = PROJECT_ROOT / "data" / "05_predictions" / "stl_residual_predictions.parquet"
AE_PATH = PROJECT_ROOT / "data" / "05_predictions" / "autoencoder_predictions.parquet"

OUT_DIR = PROJECT_ROOT / "data" / "05_predictions"
OUT_PATH = OUT_DIR / "final_anomaly_decisions.parquet"


def apply_decision_logic(
    if_df: pd.DataFrame,
    stl_df: pd.DataFrame,
    ae_df: pd.DataFrame,
) -> pd.DataFrame:

    df = if_df.merge(
        stl_df[["timestamp", "anomaly_label"]],
        on="timestamp",
        suffixes=("_if", "_stl"),
    ).merge(
        ae_df[["timestamp", "anomaly_label"]],
        on="timestamp"
    )

    df.rename(columns={"anomaly_label": "anomaly_label_ae"}, inplace=True)

    df["votes"] = (
        df["anomaly_label_if"]
        + df["anomaly_label_stl"]
        + df["anomaly_label_ae"]
    )

    df["final_anomaly"] = (df["votes"] >= 2).astype(int)

    return df[[
        "timestamp",
        "anomaly_label_if",
        "anomaly_label_stl",
        "anomaly_label_ae",
        "votes",
        "final_anomaly",
    ]]


if __name__ == "__main__":
    if_df = pd.read_parquet(IF_PATH)
    stl_df = pd.read_parquet(STL_PATH)
    ae_df = pd.read_parquet(AE_PATH)

    final_df = apply_decision_logic(if_df, stl_df, ae_df)

    final_df.to_parquet(OUT_PATH, index=False)

    print("✅ Final anomaly decisions written to:", OUT_PATH)
    print("📊 Final anomaly ratio:", final_df["final_anomaly"].mean().round(4))
