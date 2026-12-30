"""CSV import/export for the donor registry."""
from __future__ import annotations

import csv
import io
from datetime import date

from .models import BloodGroup, Donor

FIELDS = [
    "donor_id", "name", "blood_group", "city", "latitude", "longitude",
    "age", "weight_kg", "sex", "phone", "last_donation_date",
    "hemoglobin_g_dl", "available", "donations_count",
    "requests_received", "responses",
]


def donors_to_csv(donors: list[Donor]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS)
    writer.writeheader()
    for d in donors:
        writer.writerow(
            {
                "donor_id": d.donor_id,
                "name": d.name,
                "blood_group": d.blood_group.value,
                "city": d.city,
                "latitude": d.latitude,
                "longitude": d.longitude,
                "age": d.age,
                "weight_kg": d.weight_kg,
                "sex": d.sex,
                "phone": d.phone,
                "last_donation_date": d.last_donation_date.isoformat()
                if d.last_donation_date
                else "",
                "hemoglobin_g_dl": d.hemoglobin_g_dl
                if d.hemoglobin_g_dl is not None
                else "",
                "available": str(d.available).lower(),
                "donations_count": d.donations_count,
                "requests_received": d.requests_received,
                "responses": d.responses,
            }
        )
    return buffer.getvalue()


def donors_from_csv(text: str) -> list[Donor]:
    reader = csv.DictReader(io.StringIO(text))
    donors = []
    for row in reader:
        donors.append(
            Donor(
                donor_id=row["donor_id"].strip(),
                name=row["name"].strip(),
                blood_group=BloodGroup.parse(row["blood_group"]),
                city=row["city"].strip(),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                age=int(row["age"]),
                weight_kg=float(row["weight_kg"]),
                sex=(row.get("sex") or "male").strip(),
                phone=(row.get("phone") or "").strip(),
                last_donation_date=date.fromisoformat(row["last_donation_date"])
                if row.get("last_donation_date")
                else None,
                hemoglobin_g_dl=float(row["hemoglobin_g_dl"])
                if row.get("hemoglobin_g_dl")
                else None,
                available=(row.get("available") or "true").strip().lower()
                in ("true", "1", "yes"),
                donations_count=int(row.get("donations_count") or 0),
                requests_received=int(row.get("requests_received") or 0),
                responses=int(row.get("responses") or 0),
            )
        )
    return donors
