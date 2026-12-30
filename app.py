"""Streamlit dashboard for the Blood Donor Finder sample registry."""
from datetime import date

import streamlit as st

from blooddonor.eligibility import check_eligibility
from blooddonor.geo import CITY_COORDS, coords_for_city
from blooddonor.messages import donor_alert_message
from blooddonor.models import BloodGroup, BloodRequest
from blooddonor.sample import sample_donors
from blooddonor.service import DonorRegistry

st.set_page_config(page_title="Blood Donor Finder", page_icon="🩸")
st.title("🩸 Blood Donor Finder")
st.caption("Find eligible, compatible blood donors near a patient — fast.")

registry = DonorRegistry(sample_donors())
stats = registry.stats(date.today())
col1, col2, col3 = st.columns(3)
col1.metric("Registered donors", stats["total_donors"])
col2.metric("Eligible today", stats["eligible_now"])
col3.metric("Group coverage", f"{stats['coverage_score']:.0f}%")

st.subheader("Find donors")
group = st.selectbox("Patient blood group", [g.value for g in BloodGroup])
city = st.selectbox("City", sorted(CITY_COORDS))
units = st.number_input("Units needed", min_value=1, max_value=10, value=1)
urgency = st.selectbox("Urgency", ["low", "normal", "high", "critical"])

if st.button("Search donors"):
    lat, lon = coords_for_city(city)
    request = BloodRequest(
        request_id="UI-1",
        patient_blood_group=BloodGroup.parse(group),
        city=city,
        latitude=lat,
        longitude=lon,
        units_needed=int(units),
        urgency=urgency,
    )
    matches = registry.find_matches(request, date.today(), limit=10)
    if not matches:
        st.warning("No eligible compatible donors found in the sample registry.")
    for match in matches:
        st.write(
            f"**{match.donor.name}** · {match.donor.blood_group.value} · "
            f"{match.donor.city} · {match.distance_km} km · score {match.score}"
        )
        st.caption("; ".join(match.reasons))
        st.code(donor_alert_message(match.donor, request))

st.subheader("Donor registry")
for donor in registry.list_donors():
    eligible = check_eligibility(donor, date.today()).eligible
    st.write(
        f"{donor.donor_id} · {donor.name} · {donor.blood_group.value} · "
        f"{donor.city} · {'eligible' if eligible else 'not eligible yet'}"
    )
