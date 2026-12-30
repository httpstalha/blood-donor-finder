"""Runtime settings from environment variables (all optional)."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    project_name: str = "Blood Donor Finder"
    default_city: str = "Bahawalpur"
    default_max_distance_km: float = 50.0
    alert_limit: int = 10

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            project_name=os.getenv("BLOODDONOR_PROJECT_NAME", cls.project_name),
            default_city=os.getenv("BLOODDONOR_DEFAULT_CITY", cls.default_city),
            default_max_distance_km=float(
                os.getenv(
                    "BLOODDONOR_MAX_DISTANCE_KM", str(cls.default_max_distance_km)
                )
            ),
            alert_limit=int(os.getenv("BLOODDONOR_ALERT_LIMIT", str(cls.alert_limit))),
        )
