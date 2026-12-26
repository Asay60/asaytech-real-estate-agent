"""ASAYTECH Real Estate Shortlist: offline, evidence-aware rule engine."""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

VERSION = "0.1.0"
DEMO_INPUT = Path(__file__).resolve().parent / "examples" / "synthetic-listings.json"
DEMO_AS_OF = "2026-12-24"
FEATURES = frozenset({"elevator", "balcony", "parking", "step_free_access", "storage"})
TEXT = frozenset({"city", "district", "transaction", "kind"})
NUMERIC = frozenset({"price_try", "maintenance_try", "rooms", "area_m2"})
BOOLEAN = FEATURES | {"available"}
FIELDS = TEXT | NUMERIC | BOOLEAN
KINDS = frozenset({"apartment", "house", "studio"})
REQUIRED = {"city", "transaction", "max_price_try", "max_age_days"}
OPTIONAL = {"districts", "kinds", "min_rooms", "min_area_m2", "required_features",
            "preferred_features", "budget_mode"}
LABELS = {
    "tr": {"eligible": "Uygun", "verify": "Doğrulama gerekli", "rejected": "Uygun değil",
           "pass": "uygun", "fail": "uygun değil", "unknown": "bilinmiyor", "stale": "güncel değil",
           "city": "İl", "district": "İlçe", "transaction": "İşlem türü", "kind": "Konut türü",
           "price_try": "İlan bedeli (TL)", "maintenance_try": "Aidat (TL)", "total_try": "Kira + aidat (TL)",
           "rooms": "Oda sayısı", "area_m2": "Alan (m²)", "available": "Müsaitlik",
           "elevator": "Asansör", "balcony": "Balkon", "parking": "Otopark",
           "step_free_access": "Basamaksız erişim", "storage": "Depo"},
    "en": {"eligible": "Eligible", "verify": "Verification needed", "rejected": "Not eligible",
           "pass": "match", "fail": "mismatch", "unknown": "unknown", "stale": "stale",
           "city": "City", "district": "District", "transaction": "Transaction", "kind": "Property type",
           "price_try": "Advertised price (TRY)", "maintenance_try": "Maintenance (TRY)", "total_try": "Rent + maintenance (TRY)",
           "rooms": "Room count", "area_m2": "Area (m²)", "available": "Availability",
           "elevator": "Elevator", "balcony": "Balcony", "parking": "Parking",
           "step_free_access": "Step-free access", "storage": "Storage"}
}


def fail(message):
    raise ValueError(message)


def mapping(value, name):
    if not isinstance(value, dict):
        fail(f"{name} must be an object")
    return value


def clean_text(value, name, max_len=160):
    if not isinstance(value, str) or not value.strip() or len(value) > max_len:
        fail(f"Invalid {name}")
    if any(ord(c) < 32 for c in value):
        fail(f"Control characters in {name}")
    return value.strip()


def integer(value, name, minimum=0, maximum=10**12):
    if not isinstance(value, int) or isinstance(value, bool) or not minimum <= value <= maximum:
        fail(f"{name} must be an integer between {minimum} and {maximum}")
    return value


def normalized(value):
    return value.strip().translate(str.maketrans({"I": "ı", "İ": "i"})).casefold()


def text_list(value, name, allowed=None):
    if not isinstance(value, list) or len(value) > 50:
        fail(f"{name} must be a bounded list")
    cleaned = [clean_text(x, name) for x in value]
    if len({normalized(x) for x in cleaned}) != len(cleaned):
        fail(f"Duplicate {name}")
    if allowed is not None and not set(cleaned) <= allowed:
        fail(f"Unsupported {name}; allowed: {', '.join(sorted(allowed))}")
    return cleaned


def parse_date(value, name):
    if not isinstance(value, str):
        fail(f"{name} must be YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        fail(f"Invalid {name}")
    if parsed.isoformat() != value:
        fail(f"{name} must be YYYY-MM-DD")
    return parsed


def source_ref(value):
    value = clean_text(value, "source", 500)
    if value.startswith("provided:") or value.startswith("synthetic:"):
        if not value.split(":", 1)[1].strip():
            fail("Empty source reference")
        return value
    try:
        p = urlsplit(value)
        if p.scheme == "https" and p.hostname and not p.username and not p.password:
            return value
    except ValueError:
        pass
    fail("source must be an HTTPS reference or provided:/synthetic: label")


def validate_criteria(raw):
    c = mapping(raw, "criteria")
    if not REQUIRED <= c.keys() or set(c) - REQUIRED - OPTIONAL:
        fail("Missing or unsupported criteria fields; see README")
    result = dict(c)
    result["city"] = clean_text(c["city"], "city")
    if c["transaction"] not in ("rent", "sale"):
        fail("transaction must be rent or sale")
    result["max_price_try"] = integer(c["max_price_try"], "max_price_try", 1)
    result["max_age_days"] = integer(c["max_age_days"], "max_age_days", 0, 365)
    result["districts"] = text_list(c.get("districts", []), "districts")
    result["kinds"] = text_list(c.get("kinds", []), "kinds", KINDS)
    for key in ("min_rooms", "min_area_m2"):
        if key in c:
            result[key] = integer(c[key], key, 1)
    result["required_features"] = text_list(c.get("required_features", []), "required_features", FEATURES)
    result["preferred_features"] = text_list(c.get("preferred_features", []), "preferred_features", FEATURES)
    if set(result["required_features"]) & set(result["preferred_features"]):
        fail("A feature cannot be required and preferred")
    mode = c.get("budget_mode", "asking_price")
    if mode not in ("asking_price", "rent_plus_maintenance"):
        fail("Unsupported budget_mode")
    if mode == "rent_plus_maintenance" and c["transaction"] != "rent":
        fail("rent_plus_maintenance applies only to rent")
    result["budget_mode"] = mode
    return result


def evidence(record, key, as_of, max_age):
    if record is None:
        return {"field": key, "value": None, "source": None, "observed_on": None, "age_days": None, "quality": "unknown"}
    e = mapping(record, f"evidence.{key}")
    if set(e) != {"value", "source", "observed_on"}:
        fail(f"Evidence {key} must have value, source, observed_on")
    value, src, day = e["value"], e["source"], e["observed_on"]
    if value is not None:
        if key in TEXT:
            value = clean_text(value, key)
            if key == "transaction" and value not in ("rent", "sale"):
                fail("Invalid transaction")
            if key == "kind" and value not in KINDS:
                fail("Invalid kind")
        elif key in NUMERIC:
            integer(value,key,0 if key == "maintenance_try" else 1)
        elif key in BOOLEAN and type(value) is not bool:
            fail(f"{key} must be boolean or null")
        if src is None or day is None:
            fail(f"Observed value needs source/date: {key}")
    if (src is None) != (day is None):
        fail(f"Incomplete source/date pair: {key}")
    age = None
    if src is not None:
        src = source_ref(src)
        parsed = parse_date(day, f"{key}.observed_on")
        age = (as_of - parsed).days
        if age < 0:
            fail(f"Future observation date: {key}")
    quality = "unknown" if value is None else "stale" if age > max_age else "fresh"
    return {"field": key,"value": value,"source": src,"observed_on": day,"age_days": age,"quality": quality}


def assess(ev, predicate, required, criterion):
    q = ev["quality"]
    state = ("pass" if predicate(ev["value"]) else "fail") if q == "fresh" else q
    return {**ev, "state": state, "required": required, "criterion": criterion}


def build_row(raw, c, as_of):
    l = mapping(raw, "listing")
    if set(l) != {"id", "fields"}:
        fail("Listing must contain only id and fields")
    ident = clean_text(l["id"], "id", 80)
    if not re.fullmatch(r"[A-Za-z0-9_-]+", ident):
        fail("Listing id may contain letters, digits, underscores and hyphens")
    fields = mapping(l["fields"], "fields")
    if set(fields) - FIELDS:
        fail("Unsupported listing fields")
    if any(v is None for v in fields.values()):
        fail("Use an evidence object with value=null or omit a field")
    ev = {k: evidence(fields.get(k), k, as_of, c["max_age_days"]) for k in sorted(FIELDS)}
    checks = []
    def add(k, predicate, criterion, required=True):
        checks.append(assess(ev[k], predicate, required, criterion))
    add("city", lambda v: normalized(v)==normalized(c["city"]), c["city"])
    add("transaction", lambda v: v==c["transaction"], c["transaction"])
    if c["districts"]:
        add("district", lambda v: normalized(v) in {normalized(x) for x in c["districts"]}, c["districts"])
    if c["kinds"]:
        add("kind", lambda v: v in c["kinds"], c["kinds"])
    add("available", lambda v: v is True, True)
    limit = c["max_price_try"]
    add("price_try", lambda v: v<=limit, {"max": limit})
    if c["budget_mode"] == "rent_plus_maintenance":
        p, m = ev["price_try"], ev["maintenance_try"]
        quality = "unknown" if "unknown" in (p["quality"], m["quality"]) else "stale" if "stale" in (p["quality"],m["quality"]) else "fresh"
        total = p["value"] + m["value"] if p["value"] is not None and m["value"] is not None else None
        total_ev = {"field": "total_try","value": total,"source": [p["source"],m["source"]],
                    "observed_on": [p["observed_on"],m["observed_on"]], "age_days": None,
                    "quality": quality, "components": [p,m]}
        checks.append(assess(total_ev,lambda v:v<=limit, True, {"max": limit}))
    for key, field in (("min_rooms", "rooms"), ("min_area_m2","area_m2")):
        if key in c:
            add(field, lambda v, threshold=c[key]: v>=threshold, {"min": c[key]})
    for f in c["required_features"]:
        add(f, lambda v: v is True, True)
    for f in c["preferred_features"]:
        add(f, lambda v: v is True, True, required=False)
    required = [x for x in checks if x["required"]]
    status = "rejected" if any(x["state"]=="fail" for x in required) else "verify" if any(x["state"]!="pass" for x in required) else "eligible"
    preferred_matches = sum(not x["required"] and x["state"]=="pass" for x in checks)
    price = next((x["value"] for x in checks if x["field"] == "total_try" and x["quality"] == "fresh"), None) if c["budget_mode"] != "asking_price" else ev["price_try"]["value"] if ev["price_try"]["quality"]=="fresh" else None
    return {"id":ident,"status":status,"preferred_matches":preferred_matches,"rank_price_try":price,
            "checks":checks,"evidence":ev}


def shortlist(data, as_of):
    doc=mapping(data,"input")
    if set(doc)!={"criteria","listings"}:
        fail("Expected criteria and listings only")
    if type(as_of) is not date:
        fail("as_of must be a date")
    c=validate_criteria(doc["criteria"])
    if not isinstance(doc["listings"],list) or len(doc["listings"])>1000:
        fail("listings must be a list with at most 1000 entries")
    rows=[build_row(x,c,as_of) for x in doc["listings"]]
    ids=[x["id"] for x in rows]
    if len(ids)!=len(set(ids)):
        fail("Duplicate listing IDs")
    def sort_key(r):
        if r["status"]=="eligible":
            return (0,-r["preferred_matches"],r["rank_price_try"],r["id"])
        return (1 if r["status"]=="verify" else 2,0,0,r["id"])
    rows.sort(key=sort_key)
    synthetic_present = any(isinstance(e["source"], str) and e["source"].startswith("synthetic:")
                            for r in rows for e in r["evidence"].values())
    return {"version":VERSION,"as_of":as_of.isoformat(),"criteria":c,"synthetic_present":synthetic_present,
            "counts": {s:sum(r["status"]==s for r in rows) for s in ("eligible","verify","rejected")},
            "rows":rows}


def md(value):
    if value is None:
        return "—"
    if isinstance(value,(dict,list,bool)):
        value=json.dumps(value,ensure_ascii=False,sort_keys=True)
    value=html.escape(str(value),quote=False)
    return re.sub(r"([\\`*_{}\[\]()#+.!|>-])",r"\\\1",value)


def render_markdown(report,lang="tr"):
    tr=lang=="tr"
    labels=LABELS[lang]
    lines=["# ASAYTECH Emlak Kısa Listesi" if tr else "# ASAYTECH Property Shortlist",
           "",f"{'Değerlendirme tarihi' if tr else 'As of'}: {report['as_of']}",
           "Veriler yalnızca girilen kayıt ve kaynaklara dayanır; gerçek ilan doğrulaması yapılmaz. Her koşulu, müsaitliği ve maliyeti karar vermeden önce doğrula." if tr else "Based only on submitted records and sources; no external listing verification. Confirm every restriction, availability and cost before a decision.",
           "Bu çıktı yatırım, değerleme veya hukuki tavsiye değildir; ücretler ve depozito bütçeye otomatik dahil değildir." if tr else "Not investment, valuation or legal advice; fees and deposits are not automatically covered.",
           "", " | ".join(f"{labels[k]}: {v}" for k,v in report["counts"].items()),
           "", "## "+("Kriterler" if tr else "Criteria"), ""]
    if report["synthetic_present"]:
        lines.insert(2,"**KURGUSAL VERİ İÇERİR — gerçek ilan olarak kullanma.**" if tr else "**CONTAINS SYNTHETIC DATA — do not treat as real listings.**")
        lines.insert(3,"")
    for k,v in report["criteria"].items():
        lines.append(f"- {md(k)}: {md(v)}")
    for r in report["rows"]:
        lines += ["", f"## {md(r['id'])} — {labels[r['status']]}",
                  f"{'Tercih eşleşmesi' if tr else 'Preferred matches'}: {r['preferred_matches']}",
                  "", "| "+("Koşul | Sonuç | Gözlem | Kaynak | Tarih |" if tr else "Criterion | Result | Observation | Source | Date |"),
                  "|---|---|---|---|---|"]
        for c in r["checks"]:
            lines.append(f"| {labels[c['field']]} ({md(c['criterion'])}) | {labels[c['state']]} | {md(c['value'])} | {md(c['source'])} | {md(c['observed_on'])} |")
    lines += ["", "Sıralama: yalnızca tüm zorunlu koşulları geçenler; taze tercih eşleşmesi, düşük karşılaştırılabilir bedel, ilan kimliği." if tr else "Ranking: only all-required-pass rows, by fresh preferred matches, comparable lower cost, then listing ID.",
              "Temas kurma, randevu veya ödeme otomatik yapılmaz." if tr else "No contact, appointment or payment is automated."]
    return "\n".join(lines)+"\n"


CSV_COLUMNS = (
    "listing_id", "status", "status_label", "data_label", "as_of", "budget_mode",
    "price_try", "price_freshness", "maintenance_try", "maintenance_freshness",
    "comparable_price_try", "preferred_matches", "check_summary",
    "evidence_sources_and_dates", "next_verification_step",
)
QUEUE_COLUMNS = (
    "listing_id", "status", "status_label", "data_label", "as_of", "field", "field_label",
    "evidence_freshness", "source", "observed_on", "age_days", "next_verification_step",
)
CSV_LABELS = {
    "en": {"synthetic": "SYNTHETIC DATA", "preferred": "Preferred",
           "unknown": "Obtain missing evidence for {field}",
           "stale": "Obtain an updated observation for {field}"},
    "tr": {"synthetic": "KURGUSAL VERİ", "preferred": "Tercih",
           "unknown": "Eksik kanıtı edin ({field})",
           "stale": "Güncel gözlem edin ({field})"},
}


def csv_cell(value):
    if not isinstance(value, str):
        return value
    # Keep cells single-line and remove invisible controls before checking formula prefixes.
    text = "".join(" " if unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zl", "Zp"} else c
                   for c in value)
    if unicodedata.normalize("NFKC", text).lstrip().startswith(("=", "+", "-", "@", "−")):
        return "'" + text
    return text


def verification_items(row):
    if row["status"] != "verify":
        return {}
    # The combined budget check can repeat the price check. Queue each unresolved field once.
    return {
        part["field"]: part
        for check in row["checks"] if check["required"]
        for part in check.get("components", (check,)) if part["quality"] in ("unknown", "stale")
    }


def write_csv_reports(report, lang, output):
    labels = LABELS[lang]
    wording = CSV_LABELS[lang]
    criteria = report["criteria"]
    sources = sorted({e["source"] for row in report["rows"] for e in row["evidence"].values()
                      if e["source"] is not None})
    # Use opaque aliases so a user-supplied URL or label cannot expose free text in a spreadsheet.
    source_ids = {source: f"{source.split(':', 1)[0].lower()}-{index}"
                  for index, source in enumerate(sources, start=1)}
    preferred = f" ({wording['preferred']})"
    with (
        (output / "shortlist.csv").open("x", encoding="utf-8-sig", newline="") as short_file,
        (output / "verification-queue.csv").open("x", encoding="utf-8-sig", newline="") as queue_file,
    ):
        shortlist_writer = csv.writer(short_file, quoting=csv.QUOTE_ALL)
        queue_writer = csv.writer(queue_file, quoting=csv.QUOTE_ALL)
        shortlist_writer.writerow(CSV_COLUMNS)
        queue_writer.writerow(QUEUE_COLUMNS)

        for row in report["rows"]:
            ev = row["evidence"]
            status = row["status"]
            synthetic = any((e["source"] or "").startswith("synthetic:") for e in ev.values())
            prefix = (row["id"], status, labels[status], wording["synthetic"] if synthetic else "",
                      report["as_of"])
            steps = []
            for field, item in verification_items(row).items():
                quality = item["quality"]
                step = wording[quality].format(field=labels[field])
                steps.append(step)
                queue_writer.writerow(map(csv_cell, (*prefix, field, labels[field], quality,
                    source_ids.get(item["source"]), item["observed_on"], item["age_days"], step)))

            price = ev["price_try"]
            transaction = ev["transaction"]
            fresh_transaction = transaction["quality"] == "fresh"
            is_rent = fresh_transaction and transaction["value"] == "rent"
            matching_transaction = fresh_transaction and transaction["value"] == criteria["transaction"]
            maintenance = ev["maintenance_try"] if is_rent else None
            comparable = row["rank_price_try"] if matching_transaction else None
            checked_fields = dict.fromkeys(part["field"] for check in row["checks"]
                                           for part in check.get("components", (check,)))
            if maintenance is not None:
                checked_fields.setdefault("maintenance_try")
            citations = "; ".join(f"{field}: {source_ids[ev[field]['source']]} ({ev[field]['observed_on']})"
                                  for field in checked_fields if ev[field]["source"] is not None)
            checks = "; ".join(
                f"{labels[c['field']]}{'' if c['required'] else preferred}: {labels[c['state']]}"
                for c in row["checks"]
            )
            shortlist_writer.writerow(map(csv_cell, (*prefix, criteria["budget_mode"],
                price["value"] if price["quality"] == "fresh" else None, price["quality"],
                maintenance["value"] if maintenance and maintenance["quality"] == "fresh" else None,
                maintenance["quality"] if maintenance else None, comparable, row["preferred_matches"],
                checks, citations, "; ".join(steps))))


def strict_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result: fail(f"Duplicate JSON key: {key}")
        result[key]=value
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description="Offline evidence-aware property comparison")
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("input", type=Path, nargs="?", help="input JSON file")
    inputs.add_argument("--demo", action="store_true", help="run the bundled synthetic example with CSV exports")
    parser.add_argument("--as-of",help="YYYY-MM-DD; default local today")
    parser.add_argument("--lang",choices=("tr","en"),default="tr")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--csv", action="store_true", help="also write shortlist and verification queue CSV files")
    a=parser.parse_args(argv)
    if a.demo and a.as_of is not None:
        parser.error(f"--demo uses the fixed as-of date {DEMO_AS_OF}")
    input_path = DEMO_INPUT if a.demo else a.input
    as_of = DEMO_AS_OF if a.demo else a.as_of
    try:
        if input_path.stat().st_size > 4_000_000:
            fail("Input exceeds 4 MB")
        raw=json.loads(input_path.read_text(encoding="utf-8-sig"),object_pairs_hook=strict_pairs)
        r=shortlist(raw,parse_date(as_of,"as-of") if as_of else date.today())
        a.out.mkdir(parents=True,exist_ok=False)
        with (a.out / "shortlist.json").open("x", encoding="utf-8") as out_json:
            out_json.write(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
        with (a.out / "shortlist.md").open("x", encoding="utf-8") as out_md:
            out_md.write(render_markdown(r,a.lang))
        if a.csv or a.demo:
            write_csv_reports(r, a.lang, a.out)
        print(json.dumps(r["counts"],ensure_ascii=False))
        return 0
    except (ValueError, OSError, TypeError) as ex:
        print(f"Error: {ex}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
