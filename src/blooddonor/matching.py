"""Rank compatible, eligible donors for a blood request.

Scoring favours an exact group match, short travel distance and a proven
response history. Scarce universal (O-) donors are conserved: they are
deprioritised for patients who can receive other groups, unless the request
is critical, so O- stays available for patients who have no alternative.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .compatibility import can_donate_to, is_scarce, is_universal_donor
from .eligibility import DEFAULT_RULES, EligibilityRules, check_eligibility
from .geo import haversine_km
from .models import BloodRequest, Donor


@dataclass
class MatchResult:
    donor: Donor
    score: float
    distance_km: float
    exact_match: bool
    reasons: list[str] = field(default_factory=list)


@dataclass
class Allocation:
    request: BloodRequest
    matches: list[MatchResult]
    shortfall: int

    @property
    def fulfilled(self) -> bool:
        return self.shortfall == 0


def score_donor(donor: Donor, request: BloodRequest, distance_km: float) -> MatchResult:
    exact = donor.blood_group is request.patient_blood_group
    reasons: list[str] = []
    score = 50.0

    if exact:
        score += 30.0
        reasons.append("exact blood group match")
    else:
        score += 10.0
        reasons.append(f"compatible group {donor.blood_group.value}")

    distance_penalty = min(30.0, distance_km * 0.3)
    score -= distance_penalty
    reasons.append(f"{distance_km:.1f} km away")

    score += donor.response_rate * 15.0
    if donor.requests_received:
        reasons.append(f"responded to {donor.responses}/{donor.requests_received} past alerts")

    score += min(5.0, donor.donations_count * 0.5)
    if donor.donations_count:
        reasons.append(f"{donor.donations_count} previous donations")

    if (
        is_universal_donor(donor.blood_group)
        and not exact
        and request.urgency != "critical"
    ):
        score -= 20.0
        reasons.append("O- conserved for patients with no alternative")
    elif is_scarce(donor.blood_group) and not exact and not request.is_urgent:
        score -= 8.0
        reasons.append("scarce group conserved where possible")

    if donor.city.strip().lower() == request.city.strip().lower():
        score += 5.0
        reasons.append("same city")

    return MatchResult(
        donor=donor,
        score=round(score, 2),
        distance_km=round(distance_km, 2),
        exact_match=exact,
        reasons=reasons,
    )


def rank_donors(
    donors: list[Donor],
    request: BloodRequest,
    on_date: date,
    limit: int | None = None,
    max_distance_km: float | None = None,
    rules: EligibilityRules = DEFAULT_RULES,
) -> list[MatchResult]:
    results: list[MatchResult] = []
    for donor in donors:
        if not donor.available:
            continue
        if not can_donate_to(donor.blood_group, request.patient_blood_group):
            continue
        if not check_eligibility(donor, on_date, rules).eligible:
            continue
        distance = haversine_km(
            donor.latitude, donor.longitude, request.latitude, request.longitude
        )
        if max_distance_km is not None and distance > max_distance_km:
            continue
        results.append(score_donor(donor, request, distance))
    results.sort(key=lambda m: (-m.score, m.distance_km, m.donor.donor_id))
    return results[:limit] if limit is not None else results


def allocate(
    donors: list[Donor],
    request: BloodRequest,
    on_date: date,
    max_distance_km: float | None = None,
    rules: EligibilityRules = DEFAULT_RULES,
) -> Allocation:
    ranked = rank_donors(
        donors, request, on_date, max_distance_km=max_distance_km, rules=rules
    )
    chosen = ranked[: request.units_needed]
    return Allocation(
        request=request,
        matches=chosen,
        shortfall=max(0, request.units_needed - len(chosen)),
    )
