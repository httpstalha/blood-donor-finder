"""Offline evaluation: simulate requests for every group in every sample city
and measure how often the registry can allocate the needed units."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from blooddonor.geo import CITY_COORDS, coords_for_city  # noqa: E402
from blooddonor.models import BloodGroup, BloodRequest  # noqa: E402
from blooddonor.sample import sample_donors  # noqa: E402
from blooddonor.service import DonorRegistry  # noqa: E402


def main() -> int:
    today = date.today()
    registry = DonorRegistry(sample_donors(today))
    cities = ["Bahawalpur", "Multan", "Lahore", "Karachi", "Islamabad"]
    total = fulfilled = 0
    exact_first = 0
    for city in cities:
        lat, lon = coords_for_city(city)
        for group in BloodGroup:
            request = BloodRequest(
                request_id=f"EVAL-{city}-{group.value}",
                patient_blood_group=group,
                city=city,
                latitude=lat,
                longitude=lon,
                units_needed=1,
                urgency="high",
            )
            allocation = registry.allocate_for_request(request, today)
            total += 1
            fulfilled += int(allocation.fulfilled)
            if allocation.matches and allocation.matches[0].exact_match:
                exact_first += 1
    results = {
        "simulated_requests": total,
        "fulfilled": fulfilled,
        "fulfilment_rate_pct": round(fulfilled / total * 100, 2),
        "exact_match_ranked_first": exact_first,
        "registry": registry.stats(today),
        "note": "Sample registry simulation only; not a real-world coverage claim.",
    }
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0 if fulfilled == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
