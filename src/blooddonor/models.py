"""Core domain models: blood groups, donors and blood requests."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class BloodGroup(str, Enum):
    A_POS = "A+"
    A_NEG = "A-"
    B_POS = "B+"
    B_NEG = "B-"
    AB_POS = "AB+"
    AB_NEG = "AB-"
    O_POS = "O+"
    O_NEG = "O-"

    @classmethod
    def parse(cls, value: str) -> "BloodGroup":
        cleaned = value.strip().upper().replace(" ", "")
        for member in cls:
            if member.value == cleaned:
                return member
        raise ValueError(f"Unknown blood group: {value!r}")

    @property
    def is_rh_positive(self) -> bool:
        return self.value.endswith("+")

    @property
    def abo(self) -> str:
        return self.value.rstrip("+-")


URGENCY_LEVELS = ("low", "normal", "high", "critical")


@dataclass
class Donor:
    donor_id: str
    name: str
    blood_group: BloodGroup
    city: str
    latitude: float
    longitude: float
    age: int
    weight_kg: float
    sex: str = "male"
    phone: str = ""
    last_donation_date: date | None = None
    hemoglobin_g_dl: float | None = None
    available: bool = True
    donations_count: int = 0
    requests_received: int = 0
    responses: int = 0
    deferred_until: date | None = None

    def __post_init__(self) -> None:
        if not self.donor_id.strip():
            raise ValueError("donor_id must not be empty")
        if not self.name.strip():
            raise ValueError("name must not be empty")
        if isinstance(self.blood_group, str):
            self.blood_group = BloodGroup.parse(self.blood_group)
        if not 0 < self.age <= 120:
            raise ValueError("age must be between 1 and 120")
        if self.weight_kg <= 0:
            raise ValueError("weight_kg must be positive")
        if not -90 <= self.latitude <= 90:
            raise ValueError("latitude out of range")
        if not -180 <= self.longitude <= 180:
            raise ValueError("longitude out of range")
        self.sex = self.sex.strip().lower()
        if self.sex not in ("male", "female"):
            raise ValueError("sex must be 'male' or 'female'")
        if self.responses > self.requests_received:
            raise ValueError("responses cannot exceed requests_received")

    @property
    def response_rate(self) -> float:
        """Share of past alerts the donor responded to (0.5 prior if no history)."""
        if self.requests_received == 0:
            return 0.5
        return self.responses / self.requests_received


@dataclass
class BloodRequest:
    request_id: str
    patient_blood_group: BloodGroup
    city: str
    latitude: float
    longitude: float
    units_needed: int = 1
    urgency: str = "normal"
    hospital: str = ""
    needed_by: date | None = None
    status: str = "open"
    matched_donor_ids: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.request_id.strip():
            raise ValueError("request_id must not be empty")
        if isinstance(self.patient_blood_group, str):
            self.patient_blood_group = BloodGroup.parse(self.patient_blood_group)
        if self.units_needed < 1:
            raise ValueError("units_needed must be at least 1")
        self.urgency = self.urgency.strip().lower()
        if self.urgency not in URGENCY_LEVELS:
            raise ValueError(f"urgency must be one of {URGENCY_LEVELS}")
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("coordinates out of range")

    @property
    def is_urgent(self) -> bool:
        return self.urgency in ("high", "critical")
