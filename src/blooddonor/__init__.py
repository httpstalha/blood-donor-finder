"""Blood Donor Finder — match patients with eligible, compatible donors fast."""
from .compatibility import can_donate_to, compatible_donor_groups
from .eligibility import check_eligibility
from .matching import allocate, rank_donors
from .models import BloodGroup, BloodRequest, Donor
from .service import DonorRegistry

__version__ = "0.1.0"
__all__ = [
    "BloodGroup",
    "BloodRequest",
    "Donor",
    "DonorRegistry",
    "allocate",
    "can_donate_to",
    "check_eligibility",
    "compatible_donor_groups",
    "rank_donors",
]
