"""Command Center summary and simulated activity visualizations."""

import pandas as pd
import plotly.express as px
import streamlit as st

from modules.data_generator import generate_events
from modules.database import list_incidents
from modules.styles import configure_plotly, style_severity_column


_SEVERITY_COLORS = {
    "critical": "#f15b68",
    "high": "#f39a55",
    "medium": "#e6c45b",
    "low": "#42c5ae",
}


def render() -> None:
    events = generate_events()
    incidents = list_incidents()
    st.markdown('<div class="eyebrow">Operations overview · simulated dataset</div>', unsafe_allow_html=True)
    st.title("Command Center")
    st.caption("Local demonstration data only. This dashboard does not monitor live systems.")

    severity_counts = events["severity"].value_counts()
    incident_open = int((incidents["status"] != "Resolved").sum()) if not incidents.empty else 0
    columns = st.columns(8)
    columns[0].metric("Security status", "MONITOR")
    columns[1].metric("Events", "{:,}".format(len(events)))
    columns[2].metric("Critical alerts", int(severity_counts.get("critical", 0)))
    columns[3].metric("High alerts", int(severity_counts.get("high", 0)))
    columns[4].metric("Medium alerts", int(severity_counts.get("medium", 0)))
    columns[5].metric("Low alerts", int(severity_counts.get("low", 0)))
    columns[6].metric("Incidents", len(incidents))
    columns[7].metric("Open incidents", incident_open)
    st.markdown("")

    left, right = st.columns([1, 1.65], gap="large")
    with left:
        st.subheader("Severity distribution")
        distribution = (
            events["severity"].value_counts().rename_axis("severity").reset_index(name="events")
        )
        figure = px.pie(
            distribution,
            names="severity",
            values="events",
            hole=0.68,
            color="severity",
            color_discrete_map=_SEVERITY_COLORS,
        )
        figure.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(configure_plotly(figure), width="stretch")
        st.caption("Alert levels are labels assigned to generated demonstration records.")
    with right:
        st.subheader("Activity timeline")
        events["day"] = pd.to_datetime(events["timestamp"], utc=True).dt.floor("D")
        timeline = events.groupby(["day", "severity"]).size().reset_index(name="events")
        figure = px.area(
            timeline,
            x="day",
            y="events",
            color="severity",
            category_orders={"severity": ["low", "medium", "high", "critical"]},
            color_discrete_map=_SEVERITY_COLORS,
        )
        figure.update_xaxes(tickformat="%b %d")
        st.plotly_chart(configure_plotly(figure), width="stretch")

    st.subheader("Recent events")
    recent = events.head(12).copy()
    recent["timestamp"] = pd.to_datetime(recent["timestamp"], utc=True).dt.strftime("%Y-%m-%d %H:%M UTC")
    recent_view = recent[["timestamp", "event_type", "source_ip", "username", "status", "severity", "details"]]
    st.dataframe(
        style_severity_column(recent_view),
        width="stretch",
        hide_index=True,
    )
    st.caption("Event records are generated from a fixed seed and are reproducible between sessions.")
