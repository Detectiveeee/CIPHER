"""Plain-English local alert explanations."""

import streamlit as st

from modules.analyst import analyze_alert, configured_ai_provider
from modules.data_generator import generate_events


def render() -> None:
    st.markdown('<div class="eyebrow">Triage assistant · local rules</div>', unsafe_allow_html=True)
    st.title("AI Security Analyst")
    st.caption("This demonstration uses transparent local rules, not an external AI service.")
    events = generate_events()
    event_ids = events["event_id"].tolist()
    selected_id = st.selectbox(
        "Choose a simulated alert",
        event_ids,
        format_func=lambda event_id: "{} · {}".format(
            event_id, events.loc[events["event_id"] == event_id, "event_type"].iloc[0]
        ),
    )
    event = events.loc[events["event_id"] == selected_id].iloc[0].to_dict()
    st.markdown(
        '<div class="cipher-card"><div class="eyebrow">{} · {}</div><strong>{}</strong>'
        '<p>{}</p><span class="muted">Source {} · user {}</span></div>'.format(
            event["severity"].upper(),
            event["event_type"],
            event["details"],
            event["status"],
            event["source_ip"],
            event["username"],
        ),
        unsafe_allow_html=True,
    )
    result = analyze_alert(event)
    st.subheader("What this may mean")
    st.write(result["summary"])
    st.caption(result["likely_implication"])
    st.subheader("Recommended defensive actions")
    for action in result["recommended_actions"]:
        st.markdown("- {}".format(action))
    st.caption(
        "Future provider configuration: {}. No key is read into the interface or sent anywhere.".format(
            configured_ai_provider()
        )
    )
