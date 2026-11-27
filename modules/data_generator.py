"""Deterministic, local-only sample data for CIPHER demonstrations."""

from datetime import datetime, timedelta, timezone
import random

import pandas as pd


_EVENT_TYPES = (
    ("login_success", "success", "low"),
    ("login_failed", "failed", "medium"),
    ("firewall_block", "blocked", "medium"),
    ("dns_query", "success", "low"),
    ("policy_change", "success", "high"),
    ("malware_quarantined", "quarantined", "critical"),
)
_USERS = ("alex.morgan", "sam.lee", "jordan.patel", "taylor.chen", "svc-backup")
_ADDRESSES = tuple("10.20.{}.{}".format(1 + i // 250, 10 + i % 240) for i in range(24))


def generate_events(seed: int = 2025, count: int = 160) -> pd.DataFrame:
    """Return a reproducible set of simulated security events."""
    rng = random.Random(seed)
    anchor = datetime(2025, 1, 15, 12, 0, tzinfo=timezone.utc)
    rows = []
    for index in range(count):
        # A small deterministic cluster makes repeated-failure detections visible.
        if 8 <= index < 17:
            event_type, status, severity = ("login_failed", "failed", "high")
            source_ip, username = ("10.20.4.77", "alex.morgan")
        else:
            event_type, status, severity = rng.choice(_EVENT_TYPES)
            source_ip = rng.choice(_ADDRESSES)
            username = rng.choice(_USERS)
        occurred = anchor - timedelta(
            days=rng.randrange(14),
            minutes=rng.randrange(24 * 60),
        )
        rows.append(
            {
                "event_id": "EVT-{:04d}".format(index + 1),
                "timestamp": occurred.isoformat(),
                "source_ip": source_ip,
                "event_type": event_type,
                "username": username,
                "status": status,
                "severity": severity,
                "details": _event_description(event_type, username, source_ip),
                "simulated": True,
            }
        )
    return pd.DataFrame(rows).sort_values("timestamp", ascending=False).reset_index(drop=True)


def _event_description(event_type: str, username: str, source_ip: str) -> str:
    descriptions = {
        "login_success": "Successful sign-in recorded for {}.".format(username),
        "login_failed": "Authentication attempt was rejected for {}.".format(username),
        "firewall_block": "A simulated firewall rule blocked traffic from {}.".format(source_ip),
        "dns_query": "A simulated DNS query was recorded from {}.".format(source_ip),
        "policy_change": "A simulated access policy was modified by {}.".format(username),
        "malware_quarantined": "A simulated test alert was marked as quarantined.",
    }
    return descriptions[event_type]


def generate_connections(seed: int = 2025, count: int = 48) -> pd.DataFrame:
    """Return synthetic private-address connection summaries; no sockets are used."""
    rng = random.Random(seed + 11)
    protocols = ("HTTPS", "DNS", "SSH", "HTTP")
    rows = []
    for index in range(count):
        severity = rng.choices(
            ("low", "medium", "high", "critical"),
            weights=(55, 27, 14, 4),
            k=1,
        )[0]
        rows.append(
            {
                "connection_id": "CONN-{:03d}".format(index + 1),
                "source": rng.choice(_ADDRESSES),
                "destination": rng.choice(("10.20.1.15", "10.20.2.21", "10.20.3.8", "10.20.5.44")),
                "protocol": rng.choice(protocols),
                "event_count": rng.randint(1, 18),
                "severity": severity,
            }
        )
    return pd.DataFrame(rows)


def event_report_frame() -> pd.DataFrame:
    """Provide report-ready simulated events."""
    return generate_events()
