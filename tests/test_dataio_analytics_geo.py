from datetime import timedelta

import pytest

from blooddonor.analytics import (
    city_distribution,
    coverage_score,
    group_distribution,
    shortage_report,
    upcoming_eligible,
)
from blooddonor.dataio import donors_from_csv, donors_to_csv
from blooddonor.geo import coords_for_city, haversine_km, nearest_city
from blooddonor.sample import sample_donors
from tests.conftest import TODAY, make_donor


def test_csv_round_trip():
    donors = sample_donors(TODAY)
    restored = donors_from_csv(donors_to_csv(donors))
    assert len(restored) == len(donors)
    assert restored[0].donor_id == donors[0].donor_id
    assert restored[0].blood_group is donors[0].blood_group
    assert restored[0].last_donation_date == donors[0].last_donation_date


def test_group_and_city_distribution():
    donors = sample_donors(TODAY)
    assert sum(group_distribution(donors).values()) == 24
    assert city_distribution(donors)["Bahawalpur"] == 6


def test_shortage_report():
    donors = sample_donors(TODAY)
    rows = shortage_report(donors, {"O-": 1, "AB+": 50}, TODAY)
    by_group = {r["patient_group"]: r for r in rows}
    assert by_group["O-"]["covered"]
    assert not by_group["AB+"]["covered"]
    assert by_group["AB+"]["shortfall"] > 0


def test_upcoming_eligible():
    donor = make_donor(last_donation_date=TODAY - timedelta(days=80))
    rows = upcoming_eligible([donor, make_donor(donor_id="X")], TODAY, horizon_days=30)
    assert len(rows) == 1 and rows[0]["days_to_wait"] == 10


def test_coverage_score():
    assert coverage_score(sample_donors(TODAY), TODAY) == 100.0
    assert coverage_score([], TODAY) == 0.0


def test_haversine_known_distance():
    lat1, lon1 = coords_for_city("Bahawalpur")
    lat2, lon2 = coords_for_city("Multan")
    assert 80 < haversine_km(lat1, lon1, lat2, lon2) < 110
    assert haversine_km(lat1, lon1, lat1, lon1) == 0.0


def test_coords_and_nearest_city():
    assert coords_for_city("lahore") == coords_for_city("Lahore")
    with pytest.raises(ValueError):
        coords_for_city("Atlantis")
    name, km = nearest_city(*coords_for_city("Karachi"))
    assert name == "Karachi" and km == 0.0
