from datetime import timedelta

import pytest

from blooddonor.messages import (
    donor_alert_message,
    eligibility_reminder,
    thank_you_message,
)
from blooddonor.models import BloodGroup
from blooddonor.sample import sample_donors, sample_request
from blooddonor.service import DonorRegistry
from tests.conftest import TODAY, make_donor, make_request


def test_registry_add_get_remove():
    registry = DonorRegistry()
    registry.add_donor(make_donor())
    assert registry.get_donor("T001").name == "Test Donor"
    with pytest.raises(ValueError):
        registry.add_donor(make_donor())
    registry.remove_donor("T001")
    with pytest.raises(KeyError):
        registry.get_donor("T001")


def test_registry_filters():
    registry = DonorRegistry(sample_donors(TODAY))
    assert registry.list_donors(city="bahawalpur")
    assert all(
        d.blood_group is BloodGroup.O_NEG
        for d in registry.list_donors(blood_group="O-")
    )


def test_allocate_updates_request_status():
    registry = DonorRegistry(sample_donors(TODAY))
    request = sample_request(TODAY)
    allocation = registry.allocate_for_request(request, TODAY)
    assert request.matched_donor_ids
    assert request.status in ("matched", "partially_matched")
    assert allocation.matches[0].donor.blood_group is BloodGroup.O_NEG


def test_alert_messages_count_requests():
    registry = DonorRegistry([make_donor()])
    messages = registry.alert_messages(make_request(), TODAY)
    assert len(messages) == 1
    assert "O-" in messages[0]["message"]
    assert registry.get_donor("T001").requests_received == 5


def test_confirm_donation_updates_donor():
    registry = DonorRegistry([make_donor()])
    donor = registry.confirm_donation("T001", TODAY)
    assert donor.last_donation_date == TODAY
    assert donor.donations_count == 4
    with pytest.raises(ValueError):
        registry.confirm_donation("T001", TODAY + timedelta(days=1))


def test_stats_shape():
    stats = DonorRegistry(sample_donors(TODAY)).stats(TODAY)
    assert stats["total_donors"] == 24
    assert 0 < stats["eligible_now"] <= 24
    assert set(stats["by_group"]) == {g.value for g in BloodGroup}
    assert stats["coverage_score"] == 100.0


def test_alert_message_languages():
    donor, request = make_donor(), make_request(urgency="critical")
    roman = donor_alert_message(donor, request, "roman_urdu")
    english = donor_alert_message(donor, request, "english")
    assert roman.startswith("URGENT") and "mareez" in roman
    assert "patient" in english
    with pytest.raises(ValueError):
        donor_alert_message(donor, request, "urdu_script")


def test_thank_you_and_reminder():
    donor = make_donor()
    assert "Shukriya" in thank_you_message(donor)
    assert "Thank you" in thank_you_message(donor, "english")
    assert eligibility_reminder(donor, TODAY) is not None
    recent = make_donor(last_donation_date=TODAY - timedelta(days=5))
    assert eligibility_reminder(recent, TODAY) is None
