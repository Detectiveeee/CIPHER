"""Local rule-based explanations; suitable as a future AI adapter boundary."""

import os


def analyze_alert(alert: dict) -> dict:
    """Explain an alert locally without sending information to an external service."""
    text = " ".join(
        str(alert.get(key, "")) for key in ("event_type", "status", "severity", "details", "explanations")
    ).lower()
    if "login" in text or "auth" in text or "failed" in text:
        explanation = "This alert concerns authentication activity. Repeated attempts can indicate a user error or an attempt to guess an account password."
        actions = [
            "Verify the activity with the account owner using an approved contact method.",
            "Review sign-in history and apply your organization’s account-protection process if needed.",
            "Avoid locking accounts or changing access without confirming the event context.",
        ]
    elif "malware" in text or "quarantin" in text:
        explanation = "A simulated endpoint alert indicates that a test item was marked as quarantined. This sample does not confirm a real infection."
        actions = [
            "Confirm endpoint protection status in the organization’s approved console.",
            "Preserve relevant event details and follow the local incident-response procedure.",
        ]
    elif "firewall" in text or "blocked" in text or "network" in text:
        explanation = "A network control recorded or blocked activity. This may be expected policy enforcement; context is needed before escalation."
        actions = [
            "Compare the event with the documented network policy and expected application behavior.",
            "Review related events in the same time window; do not probe the destination.",
        ]
    elif "policy" in text or "permission" in text:
        explanation = "An access or policy change was recorded. Confirm it matches an approved administrative change."
        actions = [
            "Check the change request and the authorized administrator.",
            "If unexpected, preserve the audit trail and follow the access-review process.",
        ]
    else:
        explanation = "This event is a signal for review, not proof of compromise. Assess its severity and compare it with normal activity."
        actions = [
            "Check the timestamp, source, and surrounding events for context.",
            "Record the review outcome and escalate through your established response process if warranted.",
        ]
    return {
        "summary": explanation,
        "likely_implication": "A rule-based interpretation of the supplied event; verify with trusted internal records.",
        "recommended_actions": actions,
        "mode": "Local rule-based analysis",
    }


def configured_ai_provider() -> str:
    """Expose whether a future provider is configured, without reading or displaying its key."""
    return "configured" if os.environ.get("CIPHER_AI_API_KEY") else "not configured"
