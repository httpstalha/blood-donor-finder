"""Registry analytics: distribution, shortage gaps and upcoming eligibility."""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta

from .compatibility import compatible_donor_groups
from .eligibility import check_eligibility, days_until_eligible
from .models import BloodGroup, Donor


def group_distribution(donors: list[Donor]) -> dict[str, int]:
    counts = Counter(d.blood_group.value for d in donors)
    return {g.value: counts.get(g.value, 0) for g in BloodGroup}


def city_distribution(donors: list[Donor]) -> dict[str, int]:
    return dict(Counter(d.city for d in donors).most_common())


def eligible_donors(donors: list[Donor], on_date: date) -> list[Donor]:
    return [
        d
        for d in donors
        if d.available and check_eligibility(d, on_date).eligible
    ]


def shortage_report(
    donors: list[Donor], demand_units: dict[str, int], on_date: date
) -> list[dict]:
    """Per patient group: compatible eligible donors vs demanded units."""
    pool = eligible_donors(donors, on_date)
    rows = []
    for group_value, units in sorted(demand_units.items()):
        patient = BloodGroup.parse(group_value)
        compatible = set(compatible_donor_groups(patient))
        supply = sum(1 for d in pool if d.blood_group in compatible)
        rows.append(
            {
                "patient_group": patient.value,
                "demand_units": units,
                "compatible_eligible_donors": supply,
                "shortfall": max(0, units - supply),
                "covered": supply >= units,
            }
        )
    return rows


def upcoming_eligible(
    donors: list[Donor], on_date: date, horizon_days: int = 30
) -> list[dict]:
    """Donors who become eligible within the horizon (for reminder planning)."""
    rows = []
    for donor in donors:
        wait = days_until_eligible(donor, on_date)
        if wait is not None and 0 < wait <= horizon_days:
            rows.append(
                {
                    "donor_id": donor.donor_id,
                    "name": donor.name,
                    "blood_group": donor.blood_group.value,
                    "eligible_on": (on_date + timedelta(days=wait)).isoformat(),
                    "days_to_wait": wait,
                }
            )
    return sorted(rows, key=lambda r: (r["days_to_wait"], r["donor_id"]))


def coverage_score(donors: list[Donor], on_date: date) -> float:
    """0-100: share of the 8 patient groups with at least one eligible donor."""
    pool = eligible_donors(donors, on_date)
    covered = 0
    for patient in BloodGroup:
        compatible = set(compatible_donor_groups(patient))
        if any(d.blood_group in compatible for d in pool):
            covered += 1
    return round(covered / len(BloodGroup) * 100, 2)
