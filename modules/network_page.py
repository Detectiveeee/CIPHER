"""Display-only synthetic network activity page."""

import plotly.express as px
import streamlit as st

from modules.network import get_connection_data
from modules.styles import configure_plotly, style_severity_column


_COLORS = {"low": "#42c5ae", "medium": "#e6c45b", "high": "#f39a55", "critical": "#f15b68"}


def render() -> None:
    st.markdown('<div class="eyebrow">Synthetic telemetry · no scanning or connections</div>', unsafe_allow_html=True)
    st.title("Network Monitor")
    st.caption("Every record below is generated locally using private example addresses. No network activity is performed.")
    records = get_connection_data()
    left, right = st.columns(2)
    protocol_data = records.groupby("protocol", as_index=False)["event_count"].sum()
    protocol_figure = px.bar(
        protocol_data,
        x="protocol",
        y="event_count",
        color="protocol",
        color_discrete_sequence=["#30bec5", "#50c7a6", "#6397d9", "#a58bd8"],
    )
    severity_data = records.groupby("severity", as_index=False)["event_count"].sum()
    severity_figure = px.bar(
        severity_data,
        x="severity",
        y="event_count",
        color="severity",
        category_orders={"severity": ["low", "medium", "high", "critical"]},
        color_discrete_map=_COLORS,
    )
    with left:
        st.subheader("Events by protocol")
        st.plotly_chart(configure_plotly(protocol_figure), width="stretch")
    with right:
        st.subheader("Events by severity")
        st.plotly_chart(configure_plotly(severity_figure), width="stretch")
    st.subheader("Synthetic connection summaries")
    st.dataframe(
        style_severity_column(records[["source", "destination", "protocol", "event_count", "severity"]]),
        width="stretch",
        hide_index=True,
    )
