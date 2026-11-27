"""Validated local CSV analysis using transparent rules and optional ML."""

import pandas as pd


REQUIRED_COLUMNS = ("timestamp", "source_ip", "event_type", "username", "status")
MAX_ROWS = 100000


def validate_log_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate required fields and normalize a copy of user-provided tabular data."""
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError("The uploaded CSV has no data rows.")
    if len(frame) > MAX_ROWS:
        raise ValueError("The CSV is too large; maximum supported size is {:,} rows.".format(MAX_ROWS))
    result = frame.copy()
    result.columns = [str(column).strip().lower() for column in result.columns]
    missing = [column for column in REQUIRED_COLUMNS if column not in result.columns]
    if missing:
        raise ValueError("Missing required column(s): {}.".format(", ".join(missing)))
    result = result.loc[:, list(REQUIRED_COLUMNS)].copy()
    for column in ("source_ip", "event_type", "username", "status"):
        result[column] = result[column].fillna("").astype(str).str.strip()
        if (result[column] == "").any():
            raise ValueError("Column '{}' contains blank values.".format(column))
    parsed = pd.to_datetime(result["timestamp"], errors="coerce", utc=True)
    if parsed.isna().any():
        raise ValueError("Column 'timestamp' contains a value that could not be parsed.")
    result["timestamp"] = parsed
    result["event_type"] = result["event_type"].str.lower()
    result["status"] = result["status"].str.lower()
    result = result.reset_index(drop=True)
    return result


def analyze_logs(frame: pd.DataFrame, use_isolation_forest: bool = True) -> tuple[pd.DataFrame, dict]:
    """Flag suspicious rows and explain each deterministic rule result."""
    result = validate_log_frame(frame)
    result["flagged"] = False
    result["explanations"] = ""
    result["anomaly_score"] = 0.0

    login_mask = result["event_type"].str.contains(r"login|auth", regex=True)
    login_counts = result.loc[login_mask].groupby("source_ip")["event_type"].transform("size")
    frequent_ips = login_counts[login_counts >= 8].index
    result.loc[frequent_ips, "explanations"] = result.loc[frequent_ips, "explanations"].apply(
        _append_reason, args=("Unusually frequent login activity from this source IP.",)
    )

    failed_mask = result["status"].str.contains(r"fail|denied|blocked", regex=True)
    failed_counts = result.loc[failed_mask].groupby(["source_ip", "username"])["status"].transform("size")
    repeated_failures = failed_counts[failed_counts >= 3].index
    result.loc[repeated_failures, "explanations"] = result.loc[repeated_failures, "explanations"].apply(
        _append_reason, args=("Repeated failed or denied events for this IP and user.",)
    )

    per_ip_counts = result.groupby("source_ip")["event_type"].transform("size")
    volume_threshold = max(12, int(result.groupby("source_ip").size().quantile(0.95)))
    high_volume = per_ip_counts >= volume_threshold
    result.loc[high_volume, "explanations"] = result.loc[high_volume, "explanations"].apply(
        _append_reason, args=("Unusually high event volume for this source IP.",)
    )

    common_types = set(result["event_type"].value_counts().head(5).index)
    rare_types = ~result["event_type"].isin(common_types)
    if result["event_type"].nunique() > 5:
        result.loc[rare_types, "explanations"] = result.loc[rare_types, "explanations"].apply(
            _append_reason, args=("Event type is uncommon in this uploaded file.",)
        )

    model_used = False
    model_note = (
        "IsolationForest disabled by the analyst."
        if not use_isolation_forest
        else "IsolationForest skipped: at least 20 valid rows are required."
    )
    if use_isolation_forest and len(result) >= 20:
        try:
            from sklearn.ensemble import IsolationForest
        except ImportError:
            model_note = "Scikit-learn is unavailable; rule-based checks were used."
        else:
            features = _build_features(result)
            model = IsolationForest(
                n_estimators=100,
                contamination=0.08,
                random_state=42,
            )
            predictions = model.fit_predict(features)
            scores = -model.score_samples(features)
            result["anomaly_score"] = scores.round(4)
            model_rows = predictions == -1
            result.loc[model_rows, "explanations"] = result.loc[model_rows, "explanations"].apply(
                _append_reason, args=("IsolationForest identified an unusual combination of fields.",)
            )
            model_used = True
            model_note = "IsolationForest ran locally on derived event features."

    result["flagged"] = result["explanations"] != ""
    summary = {
        "rows_analyzed": len(result),
        "flagged_rows": int(result["flagged"].sum()),
        "isolation_forest_used": model_used,
        "model_note": model_note,
        "simulated": False,
    }
    return result, summary


def _append_reason(existing: str, reason: str) -> str:
    return (existing + " " + reason).strip()


def _build_features(frame: pd.DataFrame) -> pd.DataFrame:
    counts_by_ip = frame.groupby("source_ip")["event_type"].transform("size")
    counts_by_user = frame.groupby("username")["event_type"].transform("size")
    counts_by_type = frame.groupby("event_type")["event_type"].transform("size")
    failed = frame["status"].str.contains(r"fail|denied|blocked", regex=True).astype(int)
    return pd.DataFrame(
        {
            "hour": frame["timestamp"].dt.hour.astype(float),
            "ip_event_count": counts_by_ip.astype(float),
            "user_event_count": counts_by_user.astype(float),
            "event_type_count": counts_by_type.astype(float),
            "failed_status": failed.astype(float),
        }
    )
