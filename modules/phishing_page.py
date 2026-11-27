"""Interactive presentation layer for the offline phishing heuristics."""

import pandas as pd
import streamlit as st

from modules.phishing import analyze_text


def render() -> None:
    st.markdown('<div class="eyebrow">Message triage · offline heuristic review</div>', unsafe_allow_html=True)
    st.title("Phishing Detector")
    st.caption("Paste text or a URL to review common warning signs. CIPHER never opens or visits submitted links.")
    with st.form("phishing_form"):
        value = st.text_area(
            "Message or URL",
            height=180,
            max_chars=10000,
            placeholder="Paste a message or URL here. Avoid including real credentials or sensitive personal information.",
        )
        submitted = st.form_submit_button("Review indicators")
    if submitted:
        try:
            result = analyze_text(value)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state["phishing_result"] = result

    result = st.session_state.get("phishing_result")
    if not result:
        st.info("Analysis is local and heuristic-based; no result is definitive proof of phishing or safety.")
        return
    first, second = st.columns([1, 2])
    first.metric("Heuristic risk score", "{}/100".format(result["score"]))
    second.metric("Risk indicator", result["risk_level"])
    st.warning(result["notice"])
    st.subheader("Findings")
    if result["findings"]:
        findings = pd.DataFrame(result["findings"])
        st.dataframe(findings, width="stretch", hide_index=True)
    st.subheader("Recommended precautions")
    for recommendation in result["recommendations"]:
        st.markdown("- {}".format(recommendation))
    st.session_state["phishing_report"] = pd.DataFrame(
        [
            {
                "score": result["score"],
                "risk_level": result["risk_level"],
                "finding": item["finding"],
                "explanation": item["explanation"],
                "points": item["points"],
            }
            for item in result["findings"]
        ]
    )
