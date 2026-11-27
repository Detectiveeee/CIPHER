"""Display-only synthetic network activity; this module never opens sockets."""

import pandas as pd

from modules.data_generator import generate_connections


def get_connection_data() -> pd.DataFrame:
    """Return deterministic synthetic private-network activity."""
    return generate_connections()
