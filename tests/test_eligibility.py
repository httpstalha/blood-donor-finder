from datetime import timedelta

from blooddonor.eligibility import check_eligibility, days_until_eligible
from tests.conftest import TODAY, make_donor


def test_healthy_donor_eligible():
    result = check_eligibility(make_donor(), TODAY)
    assert result.eligible and result.reasons == []


def test_never_donated_eligible():
    assert check_eligibility(make_donor(last_donation_date=None), TODAY).eligible


def test_underage_not_eligible():
    result = check_eligibility(make_donor(age=17), TODAY)
    assert not result.eligible and any("age" in r for r in result.reasons)


def test_overage_not_eligible():
    assert not check_eligibility(make_donor(age=66), TODAY).eligible


def test_boundary_ages_eligible():
    assert check_eligibility(make_donor(age=18), TODAY).eligible
    assert check_eligibility(make_donor(age=65), TODAY).eligible


def test_low_weight_not_eligible():
    assert not check_eligibility(make_donor(weight_kg=49.9), TODAY).eligible
    assert check_eligibility(make_donor(weight_kg=50.0), TODAY).eligible


def test_low_hemoglobin_not_eligible():
    assert not check_eligibility(make_donor(hemoglobin_g_dl=12.4), TODAY).eligible
    assert check_eligibility(make_donor(hemoglobin_g_dl=None), TODAY).eligible


def test_male_interval_90_days():
    donor = make_donor(last_donation_date=TODAY - timedelta(days=89))
    result = check_eligibility(donor, TODAY)
    assert not result.eligible
    assert result.next_eligible_date == TODAY + timedelta(days=1)
    donor_ok = make_donor(last_donation_date=TODAY - timedelta(days=90))
    assert check_eligibility(donor_ok, TODAY).eligible


def test_female_interval_120_days():
    donor = make_donor(sex="female", last_donation_date=TODAY - timedelta(days=100))
    result = check_eligibility(donor, TODAY)
    assert not result.eligible
    assert result.next_eligible_date == TODAY + timedelta(days=20)


def test_deferred_donor():
    donor = make_donor(deferred_until=TODAY + timedelta(days=30))
    result = check_eligibility(donor, TODAY)
    assert not result.eligible
    assert result.next_eligible_date == TODAY + timedelta(days=30)


def test_days_until_eligible():
    assert days_until_eligible(make_donor(), TODAY) == 0
    donor = make_donor(last_donation_date=TODAY - timedelta(days=80))
    assert days_until_eligible(donor, TODAY) == 10
    assert days_until_eligible(make_donor(age=16), TODAY) is None


def test_summary_text():
    assert "Eligible" in check_eligibility(make_donor(), TODAY).summary()
    summary = check_eligibility(make_donor(age=16), TODAY).summary()
    assert "Not eligible" in summary
