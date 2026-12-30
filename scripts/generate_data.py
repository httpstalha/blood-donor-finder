"""Regenerate data/donors.csv from the deterministic sample registry."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from blooddonor.dataio import donors_to_csv  # noqa: E402
from blooddonor.sample import sample_donors  # noqa: E402

if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "data" / "donors.csv"
    target.write_text(donors_to_csv(sample_donors()), encoding="utf-8")
    print(f"Wrote {target}")
