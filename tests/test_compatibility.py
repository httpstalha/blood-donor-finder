import pytest

from blooddonor.compatibility import (
    can_donate_to,
    compatible_donor_groups,
    is_scarce,
    is_universal_donor,
    is_universal_recipient,
    recipient_groups,
)
from blooddonor.models import BloodGroup

ALL = list(BloodGroup)


def test_o_neg_donates_to_everyone():
    assert all(can_donate_to(BloodGroup.O_NEG, g) for g in ALL)


def test_ab_pos_receives_from_everyone():
    assert all(can_donate_to(g, BloodGroup.AB_POS) for g in ALL)


def test_o_neg_patient_only_receives_o_neg():
    assert compatible_donor_groups(BloodGroup.O_NEG) == [BloodGroup.O_NEG]


def test_rh_positive_cannot_give_to_rh_negative():
    for donor in ALL:
        if donor.is_rh_positive:
            for patient in ALL:
                if not patient.is_rh_positive:
                    assert not can_donate_to(donor, patient)


@pytest.mark.parametrize(
    "donor,patient,expected",
    [
        ("A+", "A+", True), ("A+", "AB+", True), ("A+", "B+", False),
        ("A-", "A+", True), ("A-", "AB-", True), ("B-", "AB+", True),
        ("B+", "AB-", False), ("O+", "AB+", True), ("O+", "O-", False),
        ("AB+", "AB+", True), ("AB+", "A+", False), ("AB-", "AB+", True),
    ],
)
def test_compatibility_matrix(donor, patient, expected):
    assert can_donate_to(BloodGroup.parse(donor), BloodGroup.parse(patient)) is expected


def test_exact_match_listed_first():
    for patient in ALL:
        assert compatible_donor_groups(patient)[0] is patient


def test_recipient_groups_counts():
    assert len(recipient_groups(BloodGroup.O_NEG)) == 8
    assert recipient_groups(BloodGroup.AB_POS) == [BloodGroup.AB_POS]


def test_universal_flags():
    assert is_universal_donor(BloodGroup.O_NEG)
    assert not is_universal_donor(BloodGroup.O_POS)
    assert is_universal_recipient(BloodGroup.AB_POS)


def test_scarce_groups():
    assert is_scarce(BloodGroup.AB_NEG)
    assert is_scarce(BloodGroup.O_NEG)
    assert not is_scarce(BloodGroup.B_POS)


def test_parse_group():
    assert BloodGroup.parse(" o- ") is BloodGroup.O_NEG
    assert BloodGroup.parse("ab+") is BloodGroup.AB_POS
    with pytest.raises(ValueError):
        BloodGroup.parse("X+")
