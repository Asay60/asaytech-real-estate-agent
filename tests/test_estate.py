import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from datetime import date
from estate import shortlist, render_markdown


def field(value, observed_on="2026-12-22"):
    return {"value": value, "source": "provided:demo", "observed_on": observed_on}


def listing(identifier="a", price=20000):
    return {"id": identifier, "fields": {
        "city": field("Bursa"), "district": field("Nilüfer"), "transaction": field("rent"),
        "kind": field("apartment"), "price_try": field(price), "rooms": field(3),
        "area_m2": field(90), "available": field(True), "elevator": field(True),
        "balcony": field(True), "maintenance_try": field(1000),
    }}


def data(*listings):
    return {"criteria": {"city": "Bursa", "districts": ["Nilüfer"],
        "transaction": "rent", "kinds": ["apartment"], "max_price_try": 25000,
        "min_rooms": 3, "min_area_m2": 80, "required_features": ["elevator"],
        "preferred_features": ["balcony"], "max_age_days": 7}, "listings": list(listings)}


def run(*listings):
    return shortlist(data(*listings), date(2026, 12, 24))


class Shortlist(unittest.TestCase):
    def test_eligible_has_traceable_reasons(self):
        r = run(listing())["rows"][0]
        self.assertEqual(r["status"], "eligible")
        check = next(c for c in r["checks"] if c["field"] == "price_try")
        self.assertEqual((check["state"], check["value"], check["source"]),
                         ("pass", 20000, "provided:demo"))

    def test_budget_exceeded(self):
        self.assertEqual(run(listing(price=25001))["rows"][0]["status"], "rejected")

    def test_missing_price_is_unknown_not_free(self):
        x = listing()
        del x["fields"]["price_try"]
        self.assertEqual(run(x)["rows"][0]["status"], "verify")

    def test_unknown_feature_does_not_assume_false(self):
        x = listing()
        x["fields"]["elevator"] = field(None)
        self.assertEqual(run(x)["rows"][0]["status"], "verify")

    def test_explicit_false_feature_rejects(self):
        x = listing()
        x["fields"]["elevator"] = field(False)
        self.assertEqual(run(x)["rows"][0]["status"], "rejected")

    def test_stale_availability_is_unknown(self):
        x = listing()
        x["fields"]["available"] = field(True, "2026-12-01")
        r = run(x)["rows"][0]
        self.assertEqual(r["status"], "verify")
        self.assertEqual(next(c["state"] for c in r["checks"] if c["field"] == "available"),"stale")

    def test_fresh_unavailable_rejects(self):
        x = listing()
        x["fields"]["available"] = field(False)
        self.assertEqual(run(x)["rows"][0]["status"], "rejected")

    def test_stale_over_budget_is_needs_verification(self):
        x = listing(price=50000)
        x["fields"]["price_try"]["observed_on"] = "2026-11-01"
        self.assertEqual(run(x)["rows"][0]["status"], "verify")

    def test_city_and_transaction_mismatch(self):
        x = listing()
        x["fields"]["city"] = field("Izmir")
        x["fields"]["transaction"] = field("sale")
        self.assertEqual(run(x)["rows"][0]["status"], "rejected")

    def test_turkish_case_matches(self):
        x = listing()
        x["fields"]["district"] = field("NİLÜFER")
        self.assertEqual(run(x)["rows"][0]["status"], "eligible")

    def test_rank_by_preference_then_price_then_id(self):
        x = listing("cheapest", 10000)
        x["fields"]["balcony"] = field(None)
        r = run(listing("c", 16000), x, listing("b", 16000), listing("a", 24000))
        self.assertEqual([v["id"] for v in r["rows"]], ["b","c","a","cheapest"])

    def test_rank_separate_statuses(self):
        a = listing("reject", 40000); b = listing("verify"); b["fields"].pop("price_try")
        c = listing("eligible", 25000)
        self.assertEqual([v["status"] for v in run(a,b,c)["rows"]], ["eligible","verify","rejected"])

    def test_optional_all_in_monthly_budget(self):
        x = listing(price=24500)
        d = data(x); d["criteria"]["budget_mode"] = "rent_plus_maintenance"
        self.assertEqual(shortlist(d,date(2026,12,24))["rows"][0]["status"], "rejected")
        x["fields"].pop("maintenance_try")
        self.assertEqual(shortlist(d,date(2026,12,24))["rows"][0]["status"], "verify")

    def test_stale_preference_never_earns_credit(self):
        x = listing()
        x["fields"]["balcony"]["observed_on"] = "2026-10-01"
        self.assertEqual(run(x)["rows"][0]["preferred_matches"], 0)

    def test_boolean_cannot_be_numeric(self):
        x = listing()
        x["fields"]["price_try"] = field(True)
        with self.assertRaises(ValueError):
            run(x)

    def test_future_date_rejected(self):
        x = listing()
        x["fields"]["available"]["observed_on"] = "2027-01-01"
        with self.assertRaises(ValueError):
            run(x)

    def test_observed_value_requires_source(self):
        x = listing()
        x["fields"]["price_try"]["source"] = ""
        with self.assertRaises(ValueError):
            run(x)

    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            run(listing(),listing())

    def test_unknown_criterion_rejected(self):
        d = data(listing()); d["criteria"]["religion"] = "anything"
        with self.assertRaises(ValueError):
            shortlist(d,date(2026,12,24))

    def test_unrecognized_fields_rejected(self):
        x = listing(); x["fields"]["ethnicity"] = field("anything")
        with self.assertRaises(ValueError):
            run(x)

    def test_reports_include_citations_and_no_contact(self):
        report = run(listing())
        md = render_markdown(report, "tr")
        self.assertIn("provided:demo",md)
        self.assertIn("Uygun",md)
        self.assertIn("doğrula",md.lower())

    def test_demo_cli_is_reproducible_and_refuses_overwrite(self):
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "demo"
            cmd = [sys.executable, "-X", "utf8", str(repo / "estate.py"), str(repo / "examples" / "synthetic-listings.json"), "--as-of", "2026-12-24", "--out", str(out)]
            first = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(first.returncode, 0, first.stderr)
            doc = json.loads((out / "shortlist.json").read_text(encoding="utf-8"))
            self.assertEqual(doc["counts"], {"eligible": 2, "verify": 2, "rejected": 2})
            self.assertIn("KURGUSAL", (out / "shortlist.md").read_text(encoding="utf-8"))
            second = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(second.returncode, 2)
            self.assertEqual(doc, json.loads((out / "shortlist.json").read_text(encoding="utf-8")))

    def test_empty_list_is_valid(self):
        r = run()
        self.assertEqual(r["rows"],[])
        self.assertEqual(r["counts"]["eligible"],0)


if __name__ == "__main__":
    unittest.main()
