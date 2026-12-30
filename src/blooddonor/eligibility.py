"""Donor eligibility screening.

Rules follow commonly used blood-bank criteria (age, weight, haemoglobin and
the minimum interval between whole-blood donations). They are editable
defaults for screening support, not a substitute for a blood bank's own
medical assessment.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .models import Donor


@dataclass(frozen=True)
class EligibilityRules:
    min_age: int = 18
    max_age: int = 65
    min_weight_kg: float = 50.0
    min_hemoglobin_g_dl: float = 12.5
    interval_days_male: int = 90
    interval_days_female: int = 120

    def interval_days(self, sex: str) -> int:
        return self.interval_days_female if sex == "female" else self.interval_days_male


DEFAULT_RULES = EligibilityRules()


@dataclass
class EligibilityResult:
    eligible: bool
    reasons: list[str]
    next_eligible_date: date | None = None

    def summary(self) -> str:
        if self.eligible:
            return "Eligible to donate."
        text = "Not eligible: " + "; ".join(self.reasons) + "."
        if self.next_eligible_date:
            text += f" Earliest next date: {self.next_eligible_date.isoformat()}."
        return text


def check_eligibility(
    donor: Donor, on_date: date, rules: EligibilityRules = DEFAULT_RULES
) -> EligibilityResult:
    reasons: list[str] = []
    next_dates: list[date] = []

    if donor.age < rules.min_age:
        reasons.append(f"under minimum age {rules.min_age}")
    if donor.age > rules.max_age:
        reasons.append(f"over maximum age {rules.max_age}")
    if donor.weight_kg < rules.min_weight_kg:
        reasons.append(f"weight below {rules.min_weight_kg:g} kg")
    if (
        donor.hemoglobin_g_dl is not None
        and donor.hemoglobin_g_dl < rules.min_hemoglobin_g_dl
    ):
        reasons.append(
            f"haemoglobin below {rules.min_hemoglobin_g_dl:g} g/dL"
        )
    if donor.deferred_until is not None and on_date < donor.deferred_until:
        reasons.append("temporarily deferred")
        next_dates.append(donor.deferred_until)
    if donor.last_donation_date is not None:
        interval = rules.interval_days(donor.sex)
        ready = donor.last_donation_date + timedelta(days=interval)
        if on_date < ready:
            reasons.append(f"minimum {interval}-day interval not completed")
            next_dates.append(ready)

    return EligibilityResult(
        eligible=not reasons,
        reasons=reasons,
        next_eligible_date=max(next_dates) if next_dates and reasons else None,
    )


def days_until_eligible(
    donor: Donor, on_date: date, rules: EligibilityRules = DEFAULT_RULES
) -> int | None:
    """0 if eligible now, days to wait if date-bound, None if not date-bound."""
    result = check_eligibility(donor, on_date, rules)
    if result.eligible:
        return 0
    if result.next_eligible_date is None:
        return None
    return (result.next_eligible_date - on_date).days
