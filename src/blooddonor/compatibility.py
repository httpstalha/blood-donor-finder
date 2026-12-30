"""Red-blood-cell compatibility between donor and patient blood groups."""
from __future__ import annotations

from .models import BloodGroup

# Standard RBC compatibility: donor group -> patient groups it can supply.
_RECIPIENTS: dict[BloodGroup, frozenset[BloodGroup]] = {
    BloodGroup.O_NEG: frozenset(BloodGroup),
    BloodGroup.O_POS: frozenset(
        {BloodGroup.O_POS, BloodGroup.A_POS, BloodGroup.B_POS, BloodGroup.AB_POS}
    ),
    BloodGroup.A_NEG: frozenset(
        {BloodGroup.A_NEG, BloodGroup.A_POS, BloodGroup.AB_NEG, BloodGroup.AB_POS}
    ),
    BloodGroup.A_POS: frozenset({BloodGroup.A_POS, BloodGroup.AB_POS}),
    BloodGroup.B_NEG: frozenset(
        {BloodGroup.B_NEG, BloodGroup.B_POS, BloodGroup.AB_NEG, BloodGroup.AB_POS}
    ),
    BloodGroup.B_POS: frozenset({BloodGroup.B_POS, BloodGroup.AB_POS}),
    BloodGroup.AB_NEG: frozenset({BloodGroup.AB_NEG, BloodGroup.AB_POS}),
    BloodGroup.AB_POS: frozenset({BloodGroup.AB_POS}),
}

# Approximate population share (%) in Pakistan, used only to flag scarce groups.
POPULATION_SHARE_PCT: dict[BloodGroup, float] = {
    BloodGroup.B_POS: 32.0,
    BloodGroup.O_POS: 30.0,
    BloodGroup.A_POS: 22.0,
    BloodGroup.AB_POS: 8.0,
    BloodGroup.B_NEG: 2.5,
    BloodGroup.O_NEG: 2.0,
    BloodGroup.A_NEG: 2.0,
    BloodGroup.AB_NEG: 1.5,
}


def can_donate_to(donor_group: BloodGroup, patient_group: BloodGroup) -> bool:
    return patient_group in _RECIPIENTS[donor_group]


def compatible_donor_groups(patient_group: BloodGroup) -> list[BloodGroup]:
    """Donor groups that can supply this patient, exact match first."""
    groups = [g for g in BloodGroup if can_donate_to(g, patient_group)]
    groups.sort(key=lambda g: (g is not patient_group, -POPULATION_SHARE_PCT[g]))
    return groups


def recipient_groups(donor_group: BloodGroup) -> list[BloodGroup]:
    return sorted(_RECIPIENTS[donor_group], key=lambda g: g.value)


def is_universal_donor(group: BloodGroup) -> bool:
    return group is BloodGroup.O_NEG


def is_universal_recipient(group: BloodGroup) -> bool:
    return group is BloodGroup.AB_POS


def is_scarce(group: BloodGroup, threshold_pct: float = 3.0) -> bool:
    return POPULATION_SHARE_PCT[group] <= threshold_pct
