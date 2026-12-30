"""Pydantic schemas for the HTTP API."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

from .geo import coords_for_city
from .models import BloodGroup, BloodRequest, Donor


class DonorIn(BaseModel):
    donor_id: str
    name: str
    blood_group: str
    city: str
    latitude: float | None = None
    longitude: float | None = None
    age: int = Field(ge=1, le=120)
    weight_kg: float = Field(gt=0)
    sex: str = "male"
    phone: str = ""
    last_donation_date: date | None = None
    hemoglobin_g_dl: float | None = None

    def to_donor(self) -> Donor:
        lat, lon = self.latitude, self.longitude
        if lat is None or lon is None:
            lat, lon = coords_for_city(self.city)
        return Donor(
            donor_id=self.donor_id,
            name=self.name,
            blood_group=BloodGroup.parse(self.blood_group),
            city=self.city,
            latitude=lat,
            longitude=lon,
            age=self.age,
            weight_kg=self.weight_kg,
            sex=self.sex,
            phone=self.phone,
            last_donation_date=self.last_donation_date,
            hemoglobin_g_dl=self.hemoglobin_g_dl,
        )


class RequestIn(BaseModel):
    request_id: str
    patient_blood_group: str
    city: str
    latitude: float | None = None
    longitude: float | None = None
    units_needed: int = Field(default=1, ge=1)
    urgency: str = "normal"
    hospital: str = ""

    def to_request(self) -> BloodRequest:
        lat, lon = self.latitude, self.longitude
        if lat is None or lon is None:
            lat, lon = coords_for_city(self.city)
        return BloodRequest(
            request_id=self.request_id,
            patient_blood_group=BloodGroup.parse(self.patient_blood_group),
            city=self.city,
            latitude=lat,
            longitude=lon,
            units_needed=self.units_needed,
            urgency=self.urgency,
            hospital=self.hospital,
        )


def donor_out(donor: Donor) -> dict:
    return {
        "donor_id": donor.donor_id,
        "name": donor.name,
        "blood_group": donor.blood_group.value,
        "city": donor.city,
        "age": donor.age,
        "available": donor.available,
        "donations_count": donor.donations_count,
    }
