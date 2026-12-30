"""Distance helpers and reference coordinates for major Pakistani cities."""
from __future__ import annotations

import math

CITY_COORDS: dict[str, tuple[float, float]] = {
    "Karachi": (24.8608, 67.0011),
    "Lahore": (31.5497, 74.3436),
    "Islamabad": (33.7294, 73.0931),
    "Rawalpindi": (33.5651, 73.0169),
    "Faisalabad": (31.4504, 73.1350),
    "Multan": (30.1575, 71.5249),
    "Bahawalpur": (29.3956, 71.6836),
    "Peshawar": (34.0151, 71.5249),
    "Quetta": (30.1798, 66.9750),
    "Hyderabad": (25.3960, 68.3578),
    "Gujranwala": (32.1877, 74.1945),
    "Sialkot": (32.4945, 74.5229),
    "Sargodha": (32.0740, 72.6861),
    "Sukkur": (27.7052, 68.8574),
    "Abbottabad": (34.1463, 73.2117),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius_km * math.asin(math.sqrt(a))


def coords_for_city(city: str) -> tuple[float, float]:
    for name, coords in CITY_COORDS.items():
        if name.lower() == city.strip().lower():
            return coords
    raise ValueError(f"Unknown city: {city!r}. Known: {sorted(CITY_COORDS)}")


def nearest_city(latitude: float, longitude: float) -> tuple[str, float]:
    best_name, best_km = "", float("inf")
    for name, (lat, lon) in CITY_COORDS.items():
        km = haversine_km(latitude, longitude, lat, lon)
        if km < best_km:
            best_name, best_km = name, km
    return best_name, round(best_km, 2)
