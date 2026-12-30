"""Command-line interface: demo, match and stats over the sample registry."""
from __future__ import annotations

import argparse
import json
from datetime import date

from .geo import coords_for_city
from .messages import donor_alert_message
from .models import BloodGroup, BloodRequest
from .sample import sample_donors, sample_request
from .service import DonorRegistry


def _registry() -> DonorRegistry:
    return DonorRegistry(sample_donors())


def cmd_demo(_args: argparse.Namespace) -> int:
    registry = _registry()
    request = sample_request()
    allocation = registry.allocate_for_request(request, date.today())
    print(
        f"Critical {request.patient_blood_group.value} request at "
        f"{request.hospital}, {request.city} — {request.units_needed} unit(s)"
    )
    for match in allocation.matches:
        print(
            f"  {match.donor.name} ({match.donor.blood_group.value}, "
            f"{match.donor.city}) score {match.score}, {match.distance_km} km"
        )
        print("   ", donor_alert_message(match.donor, request))
    print(f"Shortfall: {allocation.shortfall}")
    return 0


def cmd_match(args: argparse.Namespace) -> int:
    registry = _registry()
    lat, lon = coords_for_city(args.city)
    request = BloodRequest(
        request_id="CLI-1",
        patient_blood_group=BloodGroup.parse(args.group),
        city=args.city,
        latitude=lat,
        longitude=lon,
        units_needed=args.units,
        urgency=args.urgency,
        hospital=args.hospital,
    )
    matches = registry.find_matches(
        request, date.today(), limit=args.limit,
        max_distance_km=args.max_distance_km,
    )
    if not matches:
        print("No eligible compatible donors found.")
        return 1
    for match in matches:
        print(
            f"{match.donor.donor_id} {match.donor.name} "
            f"{match.donor.blood_group.value} {match.donor.city} "
            f"score={match.score} distance={match.distance_km}km "
            f"({'; '.join(match.reasons)})"
        )
    return 0


def cmd_stats(_args: argparse.Namespace) -> int:
    print(json.dumps(_registry().stats(date.today()), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blood-donor-finder")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("demo", help="Run the critical O- demo request")
    sub.add_parser("stats", help="Print registry statistics as JSON")

    match = sub.add_parser("match", help="Find donors for a blood group and city")
    match.add_argument("--group", required=True, help="Patient blood group, e.g. O-")
    match.add_argument("--city", required=True)
    match.add_argument("--units", type=int, default=1)
    match.add_argument("--urgency", default="normal")
    match.add_argument("--hospital", default="")
    match.add_argument("--limit", type=int, default=10)
    match.add_argument("--max-distance-km", type=float, default=None)

    args = parser.parse_args(argv)
    handlers = {"demo": cmd_demo, "match": cmd_match, "stats": cmd_stats}
    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
