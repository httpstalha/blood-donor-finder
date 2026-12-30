# Blood Donor Finder

[![CI](https://github.com/httpstalha/blood-donor-finder/actions/workflows/ci.yml/badge.svg)](https://github.com/httpstalha/blood-donor-finder/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

When a patient needs blood urgently, families in Pakistan still end up posting
in WhatsApp groups and calling around hoping someone with the right group is
nearby, eligible and willing. **Blood Donor Finder** turns that scramble into a
ranked shortlist: it keeps a donor registry, screens every donor for
eligibility, applies red-blood-cell compatibility, and ranks matches by exact
group, distance and proven response history — while conserving scarce O-
donors for the patients who have no alternative.

## Features

- **Compatibility engine** — full RBC donor→patient matrix for all 8 groups,
  exact-match-first ordering, scarce-group flags based on population share.
- **Eligibility screening** — age 18–65, minimum weight and haemoglobin, and
  the 90-day (male) / 120-day (female) interval between whole-blood donations,
  with the earliest next eligible date for every deferred donor. Rules are
  editable defaults for screening support, not a substitute for a blood
  bank's own medical assessment.
- **Smart matching** — score combines exact match, haversine distance,
  response rate and donation history. O- donors are deprioritised for
  patients who can receive other groups (unless the request is critical), so
  universal blood stays available for O- patients.
- **Ready-to-send alerts** — donor alert, thank-you and eligibility-reminder
  messages in Roman Urdu and English, formatted for WhatsApp/SMS.
- **Analytics** — group/city distribution, per-group shortage report against
  demanded units, donors becoming eligible soon (for reminder planning) and a
  coverage score across all 8 patient groups.
- **Three interfaces** — FastAPI service, Streamlit dashboard and a CLI, plus
  CSV import/export for the registry and a deterministic sample dataset of 24
  donors across 7 Pakistani cities so everything runs offline.

## Quick start

```bash
pip install -r requirements.txt
pip install -e .

# CLI demo: critical O- request in Bahawalpur
blood-donor-finder demo

# Find donors for a patient
blood-donor-finder match --group B- --city Multan --units 2 --urgency high

# Registry statistics
blood-donor-finder stats
```

Example output:

```text
Critical O- request at Bahawal Victoria Hospital, Bahawalpur — 2 unit(s)
  Ali Raza (O-, Bahawalpur) score 98.75, 0.0 km
    URGENT: Assalam o Alaikum Ali Raza, Bahawal Victoria Hospital (Bahawalpur)
    mein ek mareez ko O- blood ke 2 unit chahiye. ...
Shortfall: 0
```

## API

```bash
uvicorn blooddonor.api:app --reload
```

| Endpoint | Description |
| --- | --- |
| `GET /health` | Service status and donor count |
| `GET /donors?city=&blood_group=` | List/filter registered donors |
| `POST /donors` | Register a donor (coordinates optional for known cities) |
| `GET /donors/{id}/eligibility` | Eligibility verdict with reasons |
| `POST /match` | Ranked compatible donors for a patient request |
| `GET /stats` | Registry totals, distribution and coverage score |

## Dashboard

```bash
streamlit run app.py
```

Pick the patient group, city, units and urgency to see ranked donors with
score reasons and a copy-ready Roman Urdu alert for each.

## Docker

```bash
docker compose up --build
# API on http://localhost:8000, dashboard on http://localhost:8501
```

## Project structure

```text
src/blooddonor/
  models.py         BloodGroup, Donor, BloodRequest
  compatibility.py  RBC compatibility matrix and scarce-group flags
  eligibility.py    Age/weight/haemoglobin/interval screening rules
  geo.py            Haversine distance and Pakistani city coordinates
  matching.py       Donor scoring, ranking and unit allocation
  messages.py       Roman Urdu / English donor alert templates
  analytics.py      Distribution, shortage report, coverage score
  dataio.py         CSV import/export
  service.py        DonorRegistry tying it together
  schemas.py        Pydantic API schemas
  api.py            FastAPI application
  cli.py            Command-line interface
  sample.py         Deterministic 24-donor sample registry
app.py              Streamlit dashboard
data/donors.csv     Sample registry export
eval/run_eval.py    Offline request-fulfilment simulation
tests/              Pytest suite
```

## Testing and evaluation

```bash
python -m pytest -q
python eval/run_eval.py
```

The evaluation simulates a 1-unit request for every blood group in five
cities against the sample registry and reports the fulfilment rate and how
often an exact group match ranks first. It is a sample-data simulation, not a
real-world coverage claim.

## Configuration

Copy `.env.example` to `.env` to override the project name, default city,
default search radius and alert limit.

## License

MIT — see [LICENSE](LICENSE).
