"""Ready-to-send donor alert messages in Roman Urdu and English."""
from __future__ import annotations

from datetime import date

from .eligibility import check_eligibility
from .models import BloodRequest, Donor

LANGUAGES = ("roman_urdu", "english")


def _check_lang(lang: str) -> str:
    lang = lang.strip().lower()
    if lang not in LANGUAGES:
        raise ValueError(f"lang must be one of {LANGUAGES}")
    return lang


def donor_alert_message(donor: Donor, request: BloodRequest, lang: str = "roman_urdu") -> str:
    lang = _check_lang(lang)
    group = request.patient_blood_group.value
    hospital = request.hospital or request.city
    if lang == "english":
        urgency = "URGENT: " if request.is_urgent else ""
        return (
            f"{urgency}Assalam o Alaikum {donor.name}, a patient at {hospital} "
            f"({request.city}) needs {request.units_needed} unit(s) of {group} blood. "
            f"Your group {donor.blood_group.value} is compatible. "
            "Please reply YES if you can donate today."
        )
    urgency = "URGENT: " if request.is_urgent else ""
    return (
        f"{urgency}Assalam o Alaikum {donor.name}, {hospital} ({request.city}) mein "
        f"ek mareez ko {group} blood ke {request.units_needed} unit chahiye. "
        f"Aap ka group {donor.blood_group.value} match karta hai. "
        "Agar aap aaj donate kar sakte hain to YES reply karein."
    )


def thank_you_message(donor: Donor, lang: str = "roman_urdu") -> str:
    lang = _check_lang(lang)
    if lang == "english":
        return (
            f"Thank you {donor.name}! Your {donor.blood_group.value} donation can "
            "save a life. We will remind you when you are eligible again."
        )
    return (
        f"Shukriya {donor.name}! Aap ka {donor.blood_group.value} blood kisi ki "
        "zindagi bacha sakta hai. Dobara eligible hone par hum yaad dila dein ge."
    )


def eligibility_reminder(donor: Donor, on_date: date, lang: str = "roman_urdu") -> str | None:
    """Reminder text once a donor is eligible again, else None."""
    lang = _check_lang(lang)
    if not check_eligibility(donor, on_date).eligible:
        return None
    if lang == "english":
        return (
            f"Assalam o Alaikum {donor.name}, you are eligible to donate "
            f"{donor.blood_group.value} blood again. Reply YES to stay on the alert list."
        )
    return (
        f"Assalam o Alaikum {donor.name}, aap dobara {donor.blood_group.value} "
        "blood donate karne ke liye eligible hain. Alert list mein rehne ke liye YES reply karein."
    )
