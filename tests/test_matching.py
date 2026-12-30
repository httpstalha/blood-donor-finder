from datetime import timedelta

from blooddonor.geo import coords_for_city
from blooddonor.matching import allocate, rank_donors
from blooddonor.models import BloodGroup
from tests.conftest import TODAY, make_donor, make_request


def test_only_compatible_donors_ranked():
    donors = [
        make_donor(donor_id="A", blood_group=BloodGroup.A_POS),
        make_donor(donor_id="B", blood_group=BloodGroup.O_NEG),
    ]
    matches = rank_donors(donors, make_request(), TODAY)  # O- patient
    assert [m.donor.donor_id for m in matches] == ["B"]


def test_ineligible_and_unavailable_excluded():
    donors = [
        make_donor(donor_id="A", last_donation_date=TODAY - timedelta(days=10)),
        make_donor(donor_id="B", available=False),
        make_donor(donor_id="C"),
    ]
    matches = rank_donors(donors, make_request(), TODAY)
    assert [m.donor.donor_id for m in matches] == ["C"]


def test_exact_match_outranks_compatible():
    request = make_request(patient_blood_group=BloodGroup.A_POS)
    donors = [
        make_donor(donor_id="COMPAT", blood_group=BloodGroup.O_POS),
        make_donor(donor_id="EXACT", blood_group=BloodGroup.A_POS),
    ]
    matches = rank_donors(donors, request, TODAY)
    assert matches[0].donor.donor_id == "EXACT"
    assert matches[0].exact_match


def test_nearer_donor_outranks_farther():
    lat, lon = coords_for_city("Karachi")
    donors = [
        make_donor(donor_id="FAR", city="Karachi", latitude=lat, longitude=lon),
        make_donor(donor_id="NEAR"),
    ]
    matches = rank_donors(donors, make_request(), TODAY)
    assert matches[0].donor.donor_id == "NEAR"
    assert matches[0].distance_km < matches[1].distance_km


def test_o_neg_conserved_for_non_o_neg_patient():
    request = make_request(patient_blood_group=BloodGroup.A_POS, urgency="normal")
    donors = [
        make_donor(donor_id="ONEG", blood_group=BloodGroup.O_NEG),
        make_donor(donor_id="OPOS", blood_group=BloodGroup.O_POS),
    ]
    matches = rank_donors(donors, request, TODAY)
    assert matches[0].donor.donor_id == "OPOS"


def test_o_neg_not_conserved_when_critical():
    request = make_request(patient_blood_group=BloodGroup.A_POS, urgency="critical")
    donors = [make_donor(donor_id="ONEG", blood_group=BloodGroup.O_NEG)]
    match = rank_donors(donors, request, TODAY)[0]
    assert not any("conserved" in r for r in match.reasons)


def test_max_distance_filter():
    lat, lon = coords_for_city("Karachi")
    donors = [make_donor(donor_id="FAR", city="Karachi", latitude=lat, longitude=lon)]
    assert rank_donors(donors, make_request(), TODAY, max_distance_km=50) == []
    assert len(rank_donors(donors, make_request(), TODAY, max_distance_km=2000)) == 1


def test_limit_applies():
    donors = [make_donor(donor_id=f"D{i}") for i in range(5)]
    assert len(rank_donors(donors, make_request(), TODAY, limit=2)) == 2


def test_allocate_fulfilled_and_shortfall():
    donors = [make_donor(donor_id=f"D{i}") for i in range(3)]
    ok = allocate(donors, make_request(units_needed=2), TODAY)
    assert ok.fulfilled and len(ok.matches) == 2 and ok.shortfall == 0
    short = allocate(donors, make_request(units_needed=5), TODAY)
    assert not short.fulfilled and short.shortfall == 2


def test_reliable_donor_scores_higher():
    donors = [
        make_donor(donor_id="LOW", requests_received=10, responses=1),
        make_donor(donor_id="HIGH", requests_received=10, responses=10),
    ]
    matches = rank_donors(donors, make_request(), TODAY)
    assert matches[0].donor.donor_id == "HIGH"
