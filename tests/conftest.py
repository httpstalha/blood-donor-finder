from datetime import date, timedelta

import pytest

from blooddonor.geo import coords_for_city
from blooddonor.models import BloodGroup, BloodRequest, Donor

TODAY = date(2026, 1, 15)


def make_donor(**overrides) -> Donor:
    lat, lon = coords_for_city("Bahawalpur")
    base = dict(
        donor_id="T001",
        name="Test Donor",
        blood_group=BloodGroup.O_NEG,
        city="Bahawalpur",
        latitude=lat,
        longitude=lon,
        age=30,
        weight_kg=70.0,
        sex="male",
        phone="0300-1234567",
        last_donation_date=TODAY - timedelta(days=200),
        hemoglobin_g_dl=14.0,
        donations_count=3,
        requests_received=4,
        responses=3,
    )
    base.update(overrides)
    return Donor(**base)


def make_request(**overrides) -> BloodRequest:
    lat, lon = coords_for_city("Bahawalpur")
    base = dict(
        request_id="RQ1",
        patient_blood_group=BloodGroup.O_NEG,
        city="Bahawalpur",
        latitude=lat,
        longitude=lon,
        units_needed=1,
        urgency="normal",
        hospital="Test Hospital",
    )
    base.update(overrides)
    return BloodRequest(**base)


@pytest.fixture
def today() -> date:
    return TODAY
