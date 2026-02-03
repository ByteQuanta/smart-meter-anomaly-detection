def run_schema_checks(df, rules):
    results = {}

    required_cols = rules["schema"]["required_columns"]

    results["required_columns"] = (
        "PASS" if all(col in df.columns for col in required_cols) else "FAIL"
    )

    results["timestamp_type"] = (
        "PASS"
        if "datetime" in str(df["timestamp"].dtype)
        else "FAIL"
    )

    results["value_type"] = (
        "PASS"
        if df["value"].dtype.kind in {"i", "f"}
        else "FAIL"
    )

    return results




