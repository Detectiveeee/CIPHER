"""CSV upload workflow for local, explainable log triage."""

import pandas as pd
import streamlit as st

from modules.log_analyzer import analyze_logs


def render() -> None:
    st.markdown('<div class="eyebrow">Local file review · no file execution</div>', unsafe_allow_html=True)
    st.title("Log Analyzer")
    st.caption("Upload a CSV with timestamp, source_ip, event_type, username, and status columns.")
    uploaded = st.file_uploader("Choose a CSV log export", type=["csv"], help="Maximum accepted file size: 5 MB.")
    use_model = st.checkbox("Include optional local IsolationForest analysis", value=True)
    if uploaded is not None:
        if uploaded.size > 5 * 1024 * 1024:
            st.error("File exceeds the 5 MB upload limit.")
            return
        st.caption("Selected file: {} · {:,} bytes".format(uploaded.name, uploaded.size))
        if st.button("Analyze uploaded CSV"):
            try:
                source = pd.read_csv(uploaded, nrows=100001)
                analyzed, summary = analyze_logs(source, use_isolation_forest=use_model)
            except (ValueError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
                st.error("Could not analyze this CSV: {}".format(error))
            else:
                st.session_state["log_analysis"] = analyzed
                st.session_state["log_analysis_summary"] = summary
    analyzed = st.session_state.get("log_analysis")
    if analyzed is None:
        st.info("Try the included data/example_logs.csv file. Uploaded files are processed in memory and never executed.")
        return
    summary = st.session_state["log_analysis_summary"]
    columns = st.columns(3)
    columns[0].metric("Rows analyzed", "{:,}".format(summary["rows_analyzed"]))
    columns[1].metric("Flagged rows", "{:,}".format(summary["flagged_rows"]))
    columns[2].metric("IsolationForest", "Used" if summary["isolation_forest_used"] else "Skipped")
    st.caption(summary["model_note"])
    flagged = analyzed.loc[analyzed["flagged"]].copy()
    st.subheader("Flagged events")
    if flagged.empty:
        st.success("No events crossed the configured review heuristics.")
    else:
        flagged["timestamp"] = flagged["timestamp"].astype(str)
        st.dataframe(
            flagged[
                [
                    "timestamp", "source_ip", "event_type", "username", "status",
                    "explanations", "anomaly_score",
                ]
            ],
            width="stretch",
            hide_index=True,
        )
    with st.expander("All analyzed events"):
        st.dataframe(analyzed, width="stretch", hide_index=True)
    st.session_state["detection_results"] = analyzed
