"""In-memory donor registry service tying the pieces together."""
from __future__ import annotations

from datetime import date

from .analytics import city_distribution, coverage_score, group_distribution
from .eligibility import check_eligibility
from .matching import Allocation, MatchResult, allocate, rank_donors
from .messages import donor_alert_message
from .models import BloodGroup, BloodRequest, Donor


class DonorRegistry:
    def __init__(self, donors: list[Donor] | None = None) -> None:
        self._donors: dict[str, Donor] = {}
        self._requests: dict[str, BloodRequest] = {}
        for donor in donors or []:
            self.add_donor(donor)

    # --- donors ---------------------------------------------------------
    def add_donor(self, donor: Donor) -> Donor:
        if donor.donor_id in self._donors:
            raise ValueError(f"Donor {donor.donor_id} already exists")
        self._donors[donor.donor_id] = donor
        return donor

    def get_donor(self, donor_id: str) -> Donor:
        if donor_id not in self._donors:
            raise KeyError(f"Unknown donor {donor_id}")
        return self._donors[donor_id]

    def remove_donor(self, donor_id: str) -> None:
        self.get_donor(donor_id)
        del self._donors[donor_id]

    def list_donors(
        self, city: str | None = None, blood_group: str | None = None
    ) -> list[Donor]:
        donors = list(self._donors.values())
        if city:
            donors = [d for d in donors if d.city.lower() == city.lower()]
        if blood_group:
            group = BloodGroup.parse(blood_group)
            donors = [d for d in donors if d.blood_group is group]
        return sorted(donors, key=lambda d: d.donor_id)

    def set_availability(self, donor_id: str, available: bool) -> Donor:
        donor = self.get_donor(donor_id)
        donor.available = available
        return donor

    # --- requests & matching -------------------------------------------
    def create_request(self, request: BloodRequest) -> BloodRequest:
        if request.request_id in self._requests:
            raise ValueError(f"Request {request.request_id} already exists")
        self._requests[request.request_id] = request
        return request

    def find_matches(
        self,
        request: BloodRequest,
        on_date: date,
        limit: int = 10,
        max_distance_km: float | None = None,
    ) -> list[MatchResult]:
        return rank_donors(
            self.list_donors(), request, on_date,
            limit=limit, max_distance_km=max_distance_km,
        )

    def allocate_for_request(
        self, request: BloodRequest, on_date: date,
        max_distance_km: float | None = None,
    ) -> Allocation:
        allocation = allocate(
            self.list_donors(), request, on_date,
            max_distance_km=max_distance_km,
        )
        request.matched_donor_ids = [m.donor.donor_id for m in allocation.matches]
        request.status = "matched" if allocation.fulfilled else "partially_matched"
        return allocation

    def alert_messages(
        self, request: BloodRequest, on_date: date, lang: str = "roman_urdu",
        limit: int = 10,
    ) -> list[dict]:
        messages = []
        for match in self.find_matches(request, on_date, limit=limit):
            match.donor.requests_received += 1
            messages.append(
                {
                    "donor_id": match.donor.donor_id,
                    "phone": match.donor.phone,
                    "score": match.score,
                    "message": donor_alert_message(match.donor, request, lang),
                }
            )
        return messages

    def confirm_donation(self, donor_id: str, on_date: date) -> Donor:
        donor = self.get_donor(donor_id)
        result = check_eligibility(donor, on_date)
        if not result.eligible:
            raise ValueError(f"Donor not eligible: {result.summary()}")
        donor.last_donation_date = on_date
        donor.donations_count += 1
        donor.responses += 1
        if donor.requests_received < donor.responses:
            donor.requests_received = donor.responses
        return donor

    # --- reporting ------------------------------------------------------
    def stats(self, on_date: date) -> dict:
        donors = self.list_donors()
        eligible = [
            d for d in donors
            if d.available and check_eligibility(d, on_date).eligible
        ]
        return {
            "total_donors": len(donors),
            "eligible_now": len(eligible),
            "by_group": group_distribution(donors),
            "by_city": city_distribution(donors),
            "coverage_score": coverage_score(donors, on_date),
            "open_requests": sum(
                1 for r in self._requests.values() if r.status == "open"
            ),
        }
