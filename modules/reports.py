"""CSV exports for the current simulated and locally stored demonstration data."""

import pandas as pd
import streamlit as st

from modules.data_generator import event_report_frame
from modules.database import list_incidents


def render() -> None:
    st.markdown('<div class="eyebrow">Export center · CSV downloads</div>', unsafe_allow_html=True)
    st.title("Reports")
    st.caption("Event exports are simulated; incident exports contain records stored in the local SQLite database.")
    events = event_report_frame().drop(columns=["simulated"])
    incidents = list_incidents()
    if incidents.empty:
        incidents = pd.DataFrame(
            columns=["id", "title", "description", "priority", "status", "created_at", "updated_at"]
        )
    left, right = st.columns(2)
    with left:
        st.subheader("Security events")
        st.write("{:,} deterministic simulated records".format(len(events)))
        st.download_button(
            "Download events CSV",
            events.to_csv(index=False).encode("utf-8"),
            file_name="cipher_simulated_events.csv",
            mime="text/csv",
        )
    with right:
        st.subheader("Incidents")
        st.write("{} locally stored records".format(len(incidents)))
        st.download_button(
            "Download incidents CSV",
            incidents.to_csv(index=False).encode("utf-8"),
            file_name="cipher_incidents.csv",
            mime="text/csv",
        )
    st.subheader("Detection results")
    detections = st.session_state.get("detection_results")
    if detections is None:
        st.info("Analyze a CSV in Log Analyzer to create detection results for export.")
    else:
        st.write("{:,} analyzed uploaded rows".format(len(detections)))
        st.download_button(
            "Download detection results CSV",
            detections.to_csv(index=False).encode("utf-8"),
            file_name="cipher_detection_results.csv",
            mime="text/csv",
        )
