"""FastAPI application exposing the donor registry."""
from __future__ import annotations

from datetime import date

from fastapi import FastAPI, HTTPException

from .eligibility import check_eligibility
from .sample import sample_donors
from .schemas import DonorIn, RequestIn, donor_out
from .service import DonorRegistry

app = FastAPI(title="Blood Donor Finder", version="0.1.0")
registry = DonorRegistry(sample_donors())


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "donors": len(registry.list_donors())}


@app.get("/donors")
def list_donors(city: str | None = None, blood_group: str | None = None) -> list[dict]:
    try:
        donors = registry.list_donors(city=city, blood_group=blood_group)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return [donor_out(d) for d in donors]


@app.post("/donors", status_code=201)
def add_donor(payload: DonorIn) -> dict:
    try:
        donor = registry.add_donor(payload.to_donor())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return donor_out(donor)


@app.get("/donors/{donor_id}/eligibility")
def donor_eligibility(donor_id: str) -> dict:
    try:
        donor = registry.get_donor(donor_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    result = check_eligibility(donor, date.today())
    return {
        "donor_id": donor_id,
        "eligible": result.eligible,
        "reasons": result.reasons,
        "next_eligible_date": result.next_eligible_date.isoformat()
        if result.next_eligible_date
        else None,
    }


@app.post("/match")
def match(payload: RequestIn, limit: int = 10) -> dict:
    try:
        request = payload.to_request()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    matches = registry.find_matches(request, date.today(), limit=limit)
    return {
        "request_id": request.request_id,
        "patient_blood_group": request.patient_blood_group.value,
        "matches": [
            {
                **donor_out(m.donor),
                "score": m.score,
                "distance_km": m.distance_km,
                "exact_match": m.exact_match,
                "reasons": m.reasons,
            }
            for m in matches
        ],
    }


@app.get("/stats")
def stats() -> dict:
    return registry.stats(date.today())
