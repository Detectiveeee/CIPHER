"""Streamlit workflow for recording and tracking defensive incidents."""

import streamlit as st

from modules import database


def render() -> None:
    st.markdown('<div class="eyebrow">Case management · locally stored in SQLite</div>', unsafe_allow_html=True)
    st.title("Incident Center")
    st.caption("Changes persist locally in data/cipher.db. No incident data leaves this application.")

    with st.expander("Create an incident", expanded=False):
        with st.form("create_incident_form", clear_on_submit=True):
            title = st.text_input("Title", max_chars=160)
            description = st.text_area("Description", max_chars=4000)
            priority = st.selectbox("Priority", database.PRIORITIES, index=1)
            submitted = st.form_submit_button("Create incident")
        if submitted:
            try:
                incident_id = database.create_incident(title, description, priority)
            except ValueError as error:
                st.error(str(error))
            else:
                st.success("Incident #{} created.".format(incident_id))
                st.rerun()

    incidents = database.list_incidents()
    if incidents.empty:
        st.info("No incidents have been recorded yet. Create one above to begin a local case history.")
        return

    st.subheader("Incident register")
    st.dataframe(incidents, width="stretch", hide_index=True)
    incident_ids = incidents["id"].astype(int).tolist()
    selected_id = st.selectbox(
        "Select incident",
        incident_ids,
        format_func=lambda value: "#{} · {}".format(
            value, incidents.loc[incidents["id"] == value, "title"].iloc[0]
        ),
    )
    selected = incidents.loc[incidents["id"] == selected_id].iloc[0]
    st.markdown(
        '<div class="cipher-card"><div class="eyebrow">Incident #{}</div>'
        '<strong>{}</strong><p>{}</p><span class="muted">{} priority · {} · Updated {}</span></div>'.format(
            int(selected["id"]),
            _escape(selected["title"]),
            _escape(selected["description"]),
            _escape(selected["priority"]),
            _escape(selected["status"]),
            _escape(selected["updated_at"]),
        ),
        unsafe_allow_html=True,
    )

    with st.form("update_incident_form"):
        update_columns = st.columns(2)
        with update_columns[0]:
            next_status = st.selectbox(
                "Status", database.STATUSES, index=database.STATUSES.index(selected["status"])
            )
        with update_columns[1]:
            next_priority = st.selectbox(
                "Priority", database.PRIORITIES, index=database.PRIORITIES.index(selected["priority"])
            )
        update_submitted = st.form_submit_button("Save status and priority")
    if update_submitted:
        try:
            database.update_incident(int(selected_id), next_status, next_priority)
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Incident updated.")
            st.rerun()

    with st.form("incident_note_form", clear_on_submit=True):
        note = st.text_area("Add an analyst note", max_chars=2000)
        note_submitted = st.form_submit_button("Add note")
    if note_submitted:
        try:
            database.add_incident_note(int(selected_id), note)
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Note added to the incident history.")
            st.rerun()

    st.subheader("Incident history")
    history = database.incident_history(int(selected_id))
    if history.empty:
        st.caption("No history is available.")
    else:
        st.dataframe(history, width="stretch", hide_index=True)


def _escape(value: object) -> str:
    """Escape user-entered values before rendering a small HTML detail card."""
    import html

    return html.escape(str(value))
