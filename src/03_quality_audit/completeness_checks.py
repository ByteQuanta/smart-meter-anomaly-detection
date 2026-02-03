def run_completeness_checks(df, rules):
    results = {}

    completeness_cfg = rules["completeness"]
    max_missing_ratio = completeness_cfg.get("max_missing_ratio", 0.0)

    missing_ratio = df.isna().mean().max()

    results["missing_values"] = (
        "PASS" if missing_ratio <= max_missing_ratio else "FAIL"
    )

    return results
