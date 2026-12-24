---
name: asaytech-real-estate-shortlist
description: Offline evidence-based matching of user-authorized real estate observations with explicit physical, geographic and budget criteria; output factual Turkish or English shortlist.
---

# Real estate shortlist

1. Clarify rent/purchase, area, maximum TRY asking price (or monthly rent plus maintenance), consistent rooms/area definition, needed physical features and freshness window. No protected characteristic or proxy ranking.
2. Use only user-authorized supplied facts with a source/date per field. Never invent listing, price, features, title, defects, safety, availability or return. If unknown, omit field or set value/source/observed_on to null; false is not null. Do not collect contact details/PII. Never present synthetic examples as real.
3. From this repo root create a private JSON using the README contract and run `python -X utf8 estate.py private/input.json --lang tr --out private/output-unique`. Use today except when reproducing a demo. Use a new output path.
4. Read shortlist.json/shortlist.md. Separate eligible, verify and rejected, preserving citations and dates. Explain unknown/stale requirements. Only eligible rows are ranked. Offline engine does not fetch sources; independently confirm fresh data with authorized tools if requested.
5. Explain budget coverage and missing costs; refer valuation, structural and legal questions to professionals. No broker contact, application, sharing private data, viewing, payment or purchase without explicit approval.
