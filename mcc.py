from __future__ import annotations

import os

# MCC scope values are proprietary and environment-specific.
IN_SCOPE_MCCS = {
    value.strip()
    for value in os.getenv("PROTEGO_MCC_IN_SCOPE", "7995").split(",")
    if value.strip()
}
