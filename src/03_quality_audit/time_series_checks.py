import pandas as pd


def run_time_series_checks(df, rules):
    results = {}

    ts_rules = rules["time_series"]
    checks_cfg = ts_rules.get("checks", {})

    df = df.sort_values("timestamp")

    # 1️⃣ Monotonic time
    if "non_monotonic_time" in checks_cfg:
        results["non_monotonic_time"] = (
            "PASS"
            if df["timestamp"].is_monotonic_increasing
            else "FAIL"
        )

    # 2️⃣ Duplicate timestamps
    if "duplicate_timestamps" in checks_cfg:
        results["duplicate_timestamps"] = (
            "PASS"
            if not df["timestamp"].duplicated().any()
            else "FAIL"
        )

    # 3️⃣ Missing timestamps
    if "missing_timestamps" in checks_cfg:
        expected_freq = pd.to_timedelta(ts_rules["expected_granularity"])
        deltas = df["timestamp"].diff().dropna()
        gap_ratio = (deltas > expected_freq).mean()

        max_gap_ratio = checks_cfg["missing_timestamps"]["max_gap_ratio"]

        results["missing_timestamps"] = (
            "PASS" if gap_ratio <= max_gap_ratio else "FAIL"
        )

    # 4️⃣ Constant series
    if "constant_series" in checks_cfg:
        constant_ratio = (df["value"].diff() == 0).mean()
        max_constant_ratio = checks_cfg["constant_series"]["max_constant_ratio"]

        results["constant_series"] = (
            "PASS"
            if constant_ratio <= max_constant_ratio
            else "FAIL"
        )

    return results


