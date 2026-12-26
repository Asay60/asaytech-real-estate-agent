import codecs
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from estate import csv_cell, shortlist, write_csv_reports
from test_estate import data, field, listing


REPO = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 12, 24)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def export(document):
    report = shortlist(document, AS_OF)
    with tempfile.TemporaryDirectory() as temp:
        output = Path(temp)
        write_csv_reports(report, "en", output)
        return read_csv(output / "shortlist.csv"), read_csv(output / "verification-queue.csv")


def cli(*args, cwd):
    return subprocess.run([sys.executable, "-X", "utf8", str(REPO / "estate.py"), *args],
                          cwd=cwd, capture_output=True, encoding="utf-8")


class CsvReports(unittest.TestCase):
    def test_freshness_boundary_and_fresh_failure_precedence(self):
        edge = listing("edge", 25000)
        edge["fields"]["price_try"] = field(25000, "2026-12-17")
        stale = listing("stale", 25001)
        stale["fields"]["price_try"] = field(25001, "2026-12-16")
        unknown = listing("unknown")
        unknown["fields"]["price_try"] = field(None)
        rejected = listing("rejected", 25001)
        del rejected["fields"]["available"]

        rows, queue = export(data(unknown, rejected, stale, edge))
        self.assertEqual([(r["listing_id"], r["status"], r["price_freshness"], r["comparable_price_try"])
                          for r in rows], [("edge", "eligible", "fresh", "25000"),
                                           ("stale", "verify", "stale", ""),
                                           ("unknown", "verify", "unknown", ""),
                                           ("rejected", "rejected", "fresh", "25001")])
        self.assertEqual([(q["listing_id"], q["field"], q["evidence_freshness"], q["age_days"])
                          for q in queue], [("stale", "price_try", "stale", "8"),
                                           ("unknown", "price_try", "unknown", "2")])
        self.assertEqual(queue[0]["observed_on"], "2026-12-16")
        self.assertIn("updated observation", rows[1]["next_verification_step"])
        self.assertIn("missing evidence", rows[2]["next_verification_step"])
        self.assertIn("Advertised price (TRY): mismatch", rows[3]["check_summary"])
        self.assertEqual(rows[3]["next_verification_step"], "")

    def test_combined_budget_queue_lists_actual_missing_and_stale_components_once(self):
        fresh = listing("fresh")
        fresh["fields"]["maintenance_try"] = field(0)
        gap = listing("gap")
        gap["fields"]["price_try"] = field(50000, "2026-12-16")
        del gap["fields"]["maintenance_try"]
        stale_fee = listing("stale-fee")
        stale_fee["fields"]["maintenance_try"] = field(6000, "2026-12-16")
        doc = data(stale_fee, gap, fresh)
        doc["criteria"]["budget_mode"] = "rent_plus_maintenance"

        rows, queue = export(doc)
        self.assertEqual([(r["listing_id"], r["maintenance_try"], r["maintenance_freshness"],
                           r["comparable_price_try"]) for r in rows],
                         [("fresh", "0", "fresh", "20000"), ("gap", "", "unknown", ""),
                          ("stale-fee", "", "stale", "")])
        self.assertEqual([(q["listing_id"], q["field"], q["evidence_freshness"]) for q in queue],
                         [("gap", "price_try", "stale"), ("gap", "maintenance_try", "unknown"),
                          ("stale-fee", "maintenance_try", "stale")])
        self.assertIn(f"price_try: {queue[0]['source']} (2026-12-16)", rows[1]["evidence_sources_and_dates"])
        self.assertEqual((queue[1]["source"], queue[1]["observed_on"]), ("", ""))

    def test_maintenance_is_rental_only_and_comparison_needs_matching_transaction(self):
        sale = listing("sale")
        sale["fields"]["transaction"] = field("sale")
        rent = listing("rent")
        unknown = listing("unknown")
        del unknown["fields"]["transaction"]
        doc = data(rent, sale, unknown)
        doc["criteria"]["transaction"] = "sale"

        rows, queue = export(doc)
        self.assertEqual([(r["listing_id"], r["maintenance_try"], r["comparable_price_try"]) for r in rows],
                         [("sale", "", "20000"), ("unknown", "", ""), ("rent", "1000", "")])
        self.assertEqual([q["field"] for q in queue], ["transaction"])

    def test_csv_neutralizes_formula_prefixes_and_keeps_sources_opaque(self):
        for unsafe in ("=1", "+1", "-1", "@A1", "\t=1", "\ufeff@A1", "\u200b＋1", "\u00a0−1"):
            with self.subTest(unsafe=unsafe):
                self.assertTrue(csv_cell(unsafe).startswith("'"))
        self.assertEqual(csv_cell("a\t\r\n\0\x85\u2028b"), "a      b")
        self.assertEqual(csv_cell(0), 0)

        x = listing("-synthetic-id")
        x["fields"]["city"] = {
            **field("Bursa", "2026-12-16"), "source": "https://example.invalid/opaque-example"
        }
        rows, queue = export(data(x))
        self.assertEqual(rows[0]["listing_id"], "'-synthetic-id")
        self.assertEqual(queue[0]["listing_id"], "'-synthetic-id")
        self.assertRegex(queue[0]["source"], r"^https-\d+$")
        self.assertIn(f"city: {queue[0]['source']} (2026-12-16)", rows[0]["evidence_sources_and_dates"])
        self.assertNotIn("example.invalid", str(rows + queue))
        self.assertNotIn("Bursa", str(rows + queue))

    def test_bilingual_demo_repeats_and_refuses_overwrite(self):
        for lang, synthetic, field_label in (("en", "SYNTHETIC DATA", "Availability"),
                                              ("tr", "KURGUSAL VERİ", "Müsaitlik")):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as temp:
                work = Path(temp)
                args = ("--demo", "--lang", lang, "--out")
                first = cli(*args, "first", cwd=work)
                self.assertEqual(first.returncode, 0, first.stderr)
                second = cli(*args, "second", cwd=work)
                self.assertEqual(second.returncode, 0, second.stderr)
                output = work / "first"
                snapshot = {p.name: p.read_bytes() for p in output.iterdir()}
                self.assertEqual(set(snapshot), {"shortlist.json", "shortlist.md", "shortlist.csv",
                                                 "verification-queue.csv"})
                self.assertEqual(snapshot, {p.name: p.read_bytes() for p in (work / "second").iterdir()})
                for filename in ("shortlist.csv", "verification-queue.csv"):
                    self.assertTrue(snapshot[filename].startswith(codecs.BOM_UTF8))
                report = json.loads(snapshot["shortlist.json"])
                self.assertEqual(report["as_of"], "2026-12-24")
                rows = read_csv(output / "shortlist.csv")
                queue = read_csv(output / "verification-queue.csv")
                self.assertEqual([r["listing_id"] for r in rows], [r["id"] for r in report["rows"]])
                self.assertTrue(all(r["data_label"] == synthetic for r in rows + queue))
                self.assertEqual([(r["listing_id"], r["evidence_freshness"]) for r in queue],
                                 [("SYN-04", "stale"), ("SYN-05", "unknown")])
                self.assertEqual(queue[0]["field_label"], field_label)
                self.assertEqual(cli(*args, "first", cwd=work).returncode, 2)
                self.assertEqual(snapshot, {p.name: p.read_bytes() for p in output.iterdir()})

    def test_empty_exports_have_headers(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            write_csv_reports(shortlist(data(), AS_OF), "en", output)
            for path in output.iterdir():
                with path.open(encoding="utf-8-sig", newline="") as handle:
                    reader = csv.DictReader(handle)
                    self.assertEqual(reader.fieldnames[0], "listing_id")
                    self.assertEqual(list(reader), [])

    def test_regular_cli_csv_is_opt_in(self):
        fixture = REPO / "examples" / "synthetic-listings.json"
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            args = (str(fixture), "--as-of", "2026-12-24", "--out")
            for options in ((*args, "default"), (*args, "export", "--csv")):
                result = cli(*options, cwd=work)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({p.name for p in (work / "default").iterdir()}, {"shortlist.json", "shortlist.md"})
            for filename in ("shortlist.json", "shortlist.md"):
                self.assertEqual((work / "default" / filename).read_bytes(),
                                 (work / "export" / filename).read_bytes())
            self.assertEqual(len(read_csv(work / "export" / "shortlist.csv")), 6)
            self.assertEqual(len(read_csv(work / "export" / "verification-queue.csv")), 2)


if __name__ == "__main__":
    unittest.main()
