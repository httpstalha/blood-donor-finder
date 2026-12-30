"""Deterministic sample registry so the demo, API and eval run offline."""
from __future__ import annotations

from datetime import date, timedelta

from .geo import coords_for_city
from .models import BloodGroup, BloodRequest, Donor

# name, group, city, age, weight, sex, days since last donation (None = never)
_ROWS = [
    ("Ali Raza", "O-", "Bahawalpur", 28, 72, "male", 200),
    ("Fatima Noor", "A+", "Bahawalpur", 24, 58, "female", 160),
    ("Usman Tariq", "B+", "Bahawalpur", 31, 80, "male", 40),
    ("Ayesha Khan", "O+", "Bahawalpur", 26, 60, "female", None),
    ("Bilal Ahmed", "AB+", "Bahawalpur", 35, 85, "male", 300),
    ("Hira Shahid", "B-", "Bahawalpur", 29, 62, "female", 400),
    ("Hamza Iqbal", "A-", "Multan", 27, 70, "male", 150),
    ("Zainab Ali", "O+", "Multan", 23, 55, "female", 200),
    ("Omar Farooq", "B+", "Multan", 40, 88, "male", 20),
    ("Mahnoor Aslam", "AB-", "Multan", 30, 64, "female", None),
    ("Shahid Mehmood", "O-", "Lahore", 33, 76, "male", 500),
    ("Iqra Batool", "A+", "Lahore", 25, 57, "female", 90),
    ("Danish Rauf", "B+", "Lahore", 29, 74, "male", 180),
    ("Sana Tariq", "O+", "Lahore", 32, 66, "female", 130),
    ("Kamran Aziz", "A+", "Karachi", 38, 82, "male", 260),
    ("Nadia Hussain", "B+", "Karachi", 27, 59, "female", None),
    ("Fahad Sheikh", "O+", "Karachi", 30, 78, "male", 110),
    ("Rabia Anwar", "AB+", "Karachi", 34, 68, "female", 220),
    ("Adnan Malik", "B-", "Islamabad", 36, 84, "male", 190),
    ("Maryam Yousuf", "O-", "Islamabad", 26, 61, "female", 170),
    ("Talha Javed", "A+", "Faisalabad", 24, 69, "male", 95),
    ("Komal Riaz", "O+", "Faisalabad", 28, 63, "female", 60),
    ("Waqas Ahmad", "B+", "Peshawar", 31, 79, "male", 240),
    ("Anum Saleem", "A-", "Peshawar", 25, 56, "female", 310),
]


def sample_donors(today: date | None = None) -> list[Donor]:
    today = today or date.today()
    donors = []
    for i, (name, group, city, age, weight, sex, days_ago) in enumerate(_ROWS, 1):
        lat, lon = coords_for_city(city)
        donors.append(
            Donor(
                donor_id=f"D{i:03d}",
                name=name,
                blood_group=BloodGroup.parse(group),
                city=city,
                latitude=lat,
                longitude=lon,
                age=age,
                weight_kg=float(weight),
                sex=sex,
                phone=f"0300-0000{i:03d}",
                last_donation_date=today - timedelta(days=days_ago)
                if days_ago is not None
                else None,
                hemoglobin_g_dl=13.5,
                donations_count=max(0, 6 - (i % 5)),
                requests_received=4,
                responses=4 - (i % 3),
            )
        )
    return donors


def sample_request(today: date | None = None) -> BloodRequest:
    today = today or date.today()
    lat, lon = coords_for_city("Bahawalpur")
    return BloodRequest(
        request_id="R001",
        patient_blood_group=BloodGroup.O_NEG,
        city="Bahawalpur",
        latitude=lat,
        longitude=lon,
        units_needed=2,
        urgency="critical",
        hospital="Bahawal Victoria Hospital",
        needed_by=today,
    )
