# ASAYTECH Real Estate Shortlist

Evidence-first property matching for Turkish rental and purchase searches. The **v0.2 local decision-support workflow** runs deterministically and offline with the Python standard library. The companion agent skill allows an authorized Hermes/Codex assistant to guide collection and explain results.

[🇹🇷 Türkçe](README.tr.md) | [Synthetic example report](examples/sample-report.md)

## Quick start

Python 3.11+ (standard library only). From the repository:
```bash
python -X utf8 estate.py --demo --lang tr --out demo-tr
python -X utf8 estate.py --demo --lang en --out demo-en
python -X utf8 -m unittest discover -s tests -v
```

Each demo uses the bundled `SYN-*` records and the fixed date `2026-12-24`. The dates, prices and availability are fictional. Expect two records in each status and two verification tasks. `SYN-04` has stale availability and `SYN-05` is missing elevator evidence. Use a new output directory each run. The command refuses an existing path.

## CSV exports

The demo writes `shortlist.json`, `shortlist.md`, `shortlist.csv` and `verification-queue.csv`. When supplying a JSON file, pass `--csv` to add both exports. The regular command defaults to JSON and Markdown. The JSON report keeps its existing schema and `version` value. An input-file run uses the local date unless you supply `--as-of`.

- `shortlist.csv` lists all property IDs in report order with `eligible`, `verify` or `rejected` status, localized check summaries and next steps for `verify` records. Optional preference results are marked. A `verify` record has unresolved required evidence. Any fresh required failure makes the record `rejected`.
- `verification-queue.csv` has one row per missing or stale required field on a `verify` record. For rent plus maintenance, it names the unresolved component directly. It includes the recorded source, observation date and age when supplied, plus a field-specific next step. Optional preferences stay out of the queue.
- Price and rental maintenance have separate freshness columns. Amounts appear only for fresh observations, including a recorded zero maintenance fee. Comparable TRY cost requires a fresh, matching transaction. It uses asking price or fresh rent plus fresh maintenance, according to `budget_mode`. A blank amount means no fresh applicable figure is shown.
- The CSVs omit location values and raw source strings. Source aliases such as `synthetic-4` are shared across the two CSVs in a run. For the original citation, find the listing ID and evidence field in `shortlist.json`. Synthetic rows carry a visible label in either language.
- Both files use comma-separated UTF-8 with a BOM. Import listing IDs as text to retain leading zeros and other number-like IDs. An apostrophe prefixes formula-like text in the CSV, including IDs that start with a hyphen. Text controls are replaced with spaces.

## Workflow

1. Capture user-approved facts, never infer missing prices or availability.
2. Validate criteria and up to 1,000 records; normalize Turkish case for geography and reject unsupported fields.
3. Each required check is pass, fail, unknown (missing/null), or stale (older than max_age_days). Explicit false is known, not unknown.
4. Separate eligible (all required pass), verify (no known failure but unknown/stale), rejected (any fresh required failure).
5. Rank eligible by proven preferred feature count descending, comparable lower price, then ID; noneligible sort by ID only. Every check includes source and date.

## Input contract

JSON contains exactly criteria and listings. Criteria:
- Required: city, transaction rent/sale, positive integer max_price_try, integer max_age_days 0–365. Currency is TRY only.
- Optional districts (list of names), kinds (apartment/house/studio), min_rooms, min_area_m2 (positive integers), required_features, preferred_features.
- Features: elevator, balcony, parking, step_free_access, storage. Use only physical needs explicitly stated by the user.
- budget_mode: asking_price (default; monthly rent for rent, purchase asking price for sale) or rent_plus_maintenance (rent only; checks price + monthly maintenance). Neither includes all possible expenses; deposit, commission, utilities, taxes and legal costs must be confirmed separately. No cross-currency conversion.

Each listing is opaque ASCII id (letters, digits, hyphen, underscore) plus fields object. Allowed fields: city, district, transaction, kind, price_try, maintenance_try, rooms, area_m2, available and the five features. Compare rooms and area only under a consistent definition (e.g. net m²; no automatic conversion of 2+1 or gross area). Units are integer TRY, rooms and integer square metres.

Each field contains { "value": 20000, "source": "provided:record-A", "observed_on": "2026-12-22" } or is omitted. Explicit missing observation: { "value": null, "source": null, "observed_on": null }. Source can be an authorized HTTPS reference (never fetched), provided: label or synthetic: label. Dates YYYY-MM-DD and not in the future relative to as-of. Source/date required for known values; these are user assertions, not independent verification. Boolean features and availability accept true/false/null. Age equal to max_age_days is fresh.

## Privacy, fairness and evidence

Authorized records only; store private input outside the repo or in ignored private/. Do not include names, addresses, contact details, household identity or protected characteristics. Do not filter people by race, religion, nationality, gender, age, disability or proxies; model only physical property needs, explicit geography, cost, dimensions and availability. No arbitrary descriptions or tenant/owner profiles. The engine cannot validate source truthfulness, title, seismic compliance, defects, neighborhood safety, market value or future returns. No booking, application, offer, payment, outreach or contract. Consult appropriate professionals before a transaction.

## Provenance

Inspired by the public [AI Real Estate Agent Team](https://github.com/Shubhamsaboo/awesome-llm-apps/tree/4e7cb56c5d241f000c744a4cbb7246666c8b5f09/advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team) (Apache-2.0, Shubham Saboo and contributors). Upstream cloud/local examples coordinate search, market analysis and valuation using Agno, Firecrawl, Gemini or Ollama and Streamlit. ASAYTECH independently implemented an offline constraint/evidence engine for Turkish records, not upstream scraping or valuation. See NOTICE and LICENSE. No affiliation implied.
