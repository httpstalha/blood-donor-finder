"""Validate data/donors.csv loads cleanly and print a short summary."""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from blooddonor.dataio import donors_from_csv  # noqa: E402

if __name__ == "__main__":
    source = Path(__file__).resolve().parents[1] / "data" / "donors.csv"
    donors = donors_from_csv(source.read_text(encoding="utf-8"))
    print(f"{len(donors)} donors")
    print("By group:", dict(Counter(d.blood_group.value for d in donors)))
    print("By city:", dict(Counter(d.city for d in donors)))
