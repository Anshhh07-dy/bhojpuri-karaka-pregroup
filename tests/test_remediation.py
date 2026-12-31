#!/usr/bin/env python3
"""
Remediation Stage 1 verification test suite (Part C).

Tests:
  1. Annotation ID uniqueness, non-sequential format, and determinism across PYTHONHASHSEED.
  2. Zero source/answer leakage across all annotator-facing v3 pilot CSVs.
  3. Independent sheet shuffling between annotators and zero duplicate utterances in Pass 1.
  4. Correct separation of missing (blank), UNSURE, NA, and PRO_DROP in compute_iaa_v3.py
     (incl. duplicate-ID rejection, applicability kappa, zero span inflation, missingness
     asymmetry in disagreements CSV, and researcher self-annotation flagging).
  5. Deterministic SHA-256 hashing (no built-in hash() calls in active .py or .ipynb code).
  6. Zero hardcoded /home/antigravity/ or /Users/ machine-specific paths in active scripts/README.
  7. Restricted private keys, mixed-license pilot CSVs, and large extracts are git-ignored and untracked.
  8. Zero private-file dependencies (no reclassified_190_audit.csv) and zero embedded verbatim IIT-BHU fallbacks (all 22 IDs) in build_v3_pilot_sheets.py; graceful failure on missing/truncated corpus; successful generation in simulated fresh public clone; preserved source metadata.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import ast
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_v3_pilot_sheets as bvp
import compute_iaa_v3 as iaa3


class TestRemediationStage1(unittest.TestCase):
    def setUp(self) -> None:
        self.v3_dir = ROOT / "data" / "v3_pilot_blinded"

    def test_01_id_uniqueness_and_non_sequential_format(self) -> None:
        p1_a1 = self.v3_dir / "pilot_v3_annotator_1.csv"
        p2_a1 = self.v3_dir / "pilot_v3_pass2_annotator_1.csv"
        with p1_a1.open(encoding="utf-8-sig", newline="") as f:
            r1 = list(csv.DictReader(f))
        with p2_a1.open(encoding="utf-8-sig", newline="") as f:
            r2 = list(csv.DictReader(f))
        self.assertGreaterEqual(len(r1), 30)
        self.assertLessEqual(len(r1), 50)
        ids1 = [r["item_id"] for r in r1]
        ids2 = [r["pair_id"] for r in r2]
        self.assertEqual(len(ids1), len(set(ids1)), "Duplicate Pass 1 item_ids!")
        self.assertEqual(len(ids2), len(set(ids2)), "Duplicate Pass 2 pair_ids!")
        for oid in ids1:
            self.assertRegex(oid, r"^S-[0-9a-f]{6}$")
        for pid in ids2:
            self.assertRegex(pid, r"^Q-[0-9a-f]{6}$")
        # Non-sequential check (sorted hex IDs differ from original insertion order)
        self.assertNotEqual(ids1, sorted(ids1))

    def test_02_zero_source_or_answer_leakage(self) -> None:
        public_csvs = [
            self.v3_dir / "pilot_v3_annotator_1.csv",
            self.v3_dir / "pilot_v3_annotator_2.csv",
            self.v3_dir / "pilot_v3_pass2_annotator_1.csv",
            self.v3_dir / "pilot_v3_pass2_annotator_2.csv",
        ]
        for p in public_csvs:
            self.assertTrue(p.exists(), f"Missing {p}")
            bvp.assert_no_leaks(p)
        # Ensure leak detector actually catches injected leaks!
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.csv"
            bad.write_text("item_id,utterance\nBHO-001,test\n", encoding="utf-8")
            with self.assertRaises(AssertionError):
                bvp.assert_no_leaks(bad)
            bad2 = Path(td) / "bad2.csv"
            bad2.write_text("item_id,utterance,task_prompt\nS-123456,test,ok\n", encoding="utf-8")
            with self.assertRaises(AssertionError):
                bvp.assert_no_leaks(bad2)

    def test_03_independent_shuffling_and_unique_utterances(self) -> None:
        def load_ids_utts(path: Path, id_col: str, text_col: str):
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            return [r[id_col] for r in rows], [re.sub(r"\s+", " ", r[text_col].strip()) for r in rows]

        ids1, utts1 = load_ids_utts(self.v3_dir / "pilot_v3_annotator_1.csv", "item_id", "utterance")
        ids2, utts2 = load_ids_utts(self.v3_dir / "pilot_v3_annotator_2.csv", "item_id", "utterance")
        self.assertEqual(set(ids1), set(ids2))
        self.assertNotEqual(ids1, ids2, "Pass 1 sheets were NOT independently shuffled!")
        self.assertEqual(len(utts1), len(set(utts1)), "Duplicate utterances in Pass 1!")

        p_ids1, _ = load_ids_utts(self.v3_dir / "pilot_v3_pass2_annotator_1.csv", "pair_id", "utterance_X")
        p_ids2, _ = load_ids_utts(self.v3_dir / "pilot_v3_pass2_annotator_2.csv", "pair_id", "utterance_X")
        self.assertEqual(set(p_ids1), set(p_ids2))
        self.assertNotEqual(p_ids1, p_ids2, "Pass 2 sheets were NOT independently shuffled!")

        # Also test scaling to 4 annotators in temp dir
        with tempfile.TemporaryDirectory() as td:
            bvp.generate(Path(td), n_annotators=4, seed=99)
            orders = []
            for a in range(1, 5):
                oids, _ = load_ids_utts(Path(td) / f"pilot_v3_annotator_{a}.csv", "item_id", "utterance")
                orders.append(tuple(oids))
            self.assertEqual(len(set(orders)), 4)

    def test_04_missing_na_unsure_prodrop_and_self_flag_in_iaa_v3(self) -> None:
        # Closed categorical accounting
        y1 = ["yes", "no", "NA", "NA", "UNSURE", "", "yes", "no"]
        y2 = ["yes", "yes", "NA", "no", "UNSURE", "yes", "", "no"]
        cm = iaa3.closed_categorical_metrics(y1, y2, "c", n_boot=100)
        self.assertEqual(cm["n"], 3)
        self.assertEqual(cm["accounting"]["both_na"], 1)
        self.assertEqual(cm["accounting"]["na_disagree"], 1)
        self.assertEqual(cm["accounting"]["both_unsure"], 1)
        self.assertEqual(cm["accounting"]["a1_missing_only"], 1)
        self.assertEqual(cm["accounting"]["a2_missing_only"], 1)
        self.assertIsNotNone(cm["accounting"]["applicability"])

        # Span metrics: UNSURE/UNSURE, NA/NA, PRO_DROP/PRO_DROP must NOT inflate exact_span_match
        s1 = ["UNSURE", "NA", "PRO_DROP", "", "राम", "कुशल के बाबूजी"]
        s2 = ["UNSURE", "NA", "PRO_DROP", "सीता", "मोहन", "बाबूजी"]
        sm = iaa3.span_metrics(s1, s2)
        self.assertEqual(sm["n"], 2)
        self.assertEqual(sm["exact_span_match"], 0.0)
        self.assertTrue(math.isclose(sm["head_token_match"], 0.5, abs_tol=1e-4))
        self.assertEqual(sm["accounting"]["both_pro_drop"], 1)
        self.assertNotIn("kappa", sm)

        # End-to-end duplicate ID rejection, missing asymmetry export, researcher self-flag
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            dup = tp / "dup.csv"
            dup.write_text("item_id,utterance\nS-1,a\nS-1,b\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                iaa3.load_csv_strict(dup, "item_id")

            hdr = ["item_id", "utterance", iaa3.ORDINAL_COL] + iaa3.CLOSED_CATEGORICAL_COLS + iaa3.SPAN_COLS + [iaa3.MULTILABEL_COL]
            def write(path: Path, header: list[str], rows: list[list[str]]) -> None:
                with path.open("w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(header)
                    w.writerows(rows)

            a1 = tp / "a1.csv"
            a2 = tp / "a2.csv"
            dm = tp / "dm.csv"
            write(a1, hdr, [
                ["S-aaaaaa", "उदाहरण एक", "5", "no", "no", "NA", "SOV", "high", "राम", "NA", "NA", "NA"],
                ["S-bbbbbb", "उदाहरण दो", "UNSURE", "no", "yes", "object", "SOV", "med", "PRO_DROP", "", "NA", "object"],
            ])
            write(a2, hdr, [
                ["S-aaaaaa", "उदाहरण एक", "4", "no", "no", "NA", "SOV", "high", "राम", "NA", "NA", "NA"],
                ["S-bbbbbb", "उदाहरण दो", "3", "no", "yes", "UNSURE", "SOV", "med", "मोहन", "किताब", "NA", "NA"],
            ])
            write(dm, ["annotator_id", "dialect_area_group", "is_researcher_self_yes_no"], [
                ["A1", "Saran", "yes"],
                ["A2", "Varanasi", "no"],
            ])
            rep = iaa3.run_report(a1, a2, tp / "out", dialect_meta_path=dm, n_boot=50)
            self.assertTrue(rep["dialect_and_independence"]["includes_researcher_self"])
            self.assertFalse(rep["dialect_and_independence"]["independent_validation_eligible"])
            self.assertIn("missing_asymmetry", rep["disagreement_types"])
            self.assertIn("unsure_flag", rep["disagreement_types"])
            self.assertIn("na_mismatch", rep["disagreement_types"])
            self.assertIn("pro_drop_mismatch", rep["disagreement_types"])

    def test_05_deterministic_hashing_across_pythonhashseed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d1, d2 = Path(td) / "r1", Path(td) / "r2"
            for out, hseed in ((d1, "1"), (d2, "99999")):
                env = dict(os.environ)
                env["PYTHONHASHSEED"] = hseed
                subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "build_v3_pilot_sheets.py"), "--out-dir", str(out)],
                    check=True, env=env, capture_output=True, text=True,
                )
            for name in ("pilot_v3_annotator_1.csv", "pilot_v3_annotator_2.csv", "pilot_v3_pass2_annotator_1.csv", "pilot_v3_summary.json"):
                self.assertEqual((d1 / name).read_bytes(), (d2 / name).read_bytes(), f"Non-deterministic output in {name}")

        # Verify zero built-in hash() calls in active .py scripts and Colab notebook code cells
        py_files = list((ROOT / "scripts").glob("*.py")) + list((ROOT / "evidence_v3").glob("*.py")) + list((ROOT / "qnlp").glob("*.py")) + list((ROOT / "grammar").glob("*.py")) + list((ROOT / "grammar_v2").glob("*.py"))
        for pf in py_files:
            tree = ast.parse(pf.read_text(encoding="utf-8"), filename=str(pf))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "hash":
                    self.fail(f"Non-deterministic built-in hash() call found in {pf}:{node.lineno}")

        nb = json.loads((ROOT / "qnlp" / "bhojpuri_qnlp_colab.ipynb").read_text(encoding="utf-8"))
        for idx, cell in enumerate(nb["cells"]):
            if cell.get("cell_type") == "code":
                src = "".join(cell.get("source", []))
                # Ignore pip/shell magics starting with !
                clean = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("!"))
                tree = ast.parse(clean, filename=f"colab_cell_{idx}")
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "hash":
                        self.fail(f"Non-deterministic built-in hash() call found in Colab cell {idx}:{node.lineno}")

    def test_06_no_hardcoded_machine_paths_in_active_files(self) -> None:
        targets = (
            [ROOT / "README.md", ROOT / "LICENSE", ROOT / "LICENSE_NOTES.md"]
            + list((ROOT / "scripts").glob("*.py"))
            + list((ROOT / "evidence_v3").glob("*.py"))
            + list((ROOT / "qnlp").glob("*.py"))
            + list((ROOT / "grammar").glob("*.py"))
            + list((ROOT / "grammar_v2").glob("*.py"))
            + [ROOT / "qnlp" / "bhojpuri_qnlp_colab.ipynb"]
        )
        pat = re.compile(r"/home/antigravity|/Users/|C:\\\\Users", re.IGNORECASE)
        for p in targets:
            txt = p.read_text(encoding="utf-8")
            m = pat.search(txt)
            self.assertIsNone(m, f"Hardcoded machine-specific path '{m.group(0) if m else ''}' found in {p.relative_to(ROOT)}")

    def test_07_private_keys_and_mixed_pilot_csvs_gitignored(self) -> None:
        for rel in (
            "data/v2_blinded/blind_key_PRIVATE.csv",
            "data/v2_blinded/paired_pass2_key_PRIVATE.csv",
            "data/v3_pilot_blinded/pilot_v3_key_PRIVATE.csv",
            "data/v3_pilot_blinded/pilot_v3_pass2_key_PRIVATE.csv",
            "data/v3_pilot_blinded/pilot_v3_annotator_1.csv",
            "data/v3_pilot_blinded/pilot_v3_annotator_2.csv",
            "data/v3_pilot_blinded/pilot_v3_pass2_annotator_1.csv",
            "data/v3_pilot_blinded/pilot_v3_pass2_annotator_2.csv",
            "evidence_v3/evidence_iitbhu.csv",
            "evidence_v3/evidence_bhltr.csv",
        ):
            r = subprocess.run(["git", "check-ignore", "-q", rel], cwd=str(ROOT))
            self.assertEqual(r.returncode, 0, f"Restricted/private file NOT git-ignored: {rel}")
            tracked = subprocess.run(
                ["git", "ls-files", "--error-unmatch", rel],
                cwd=str(ROOT), capture_output=True, text=True,
            )
            self.assertNotEqual(tracked.returncode, 0, f"Restricted/private file IS tracked by git: {rel}")

    def test_08_no_embedded_iitbhu_fallbacks_and_graceful_missing_corpus(self) -> None:
        script_path = ROOT / "scripts" / "build_v3_pilot_sheets.py"
        script_text = script_path.read_text(encoding="utf-8")
        # Must NOT depend on any git-ignored private/v2 audit file
        self.assertNotIn("reclassified_190_audit", script_text)
        self.assertNotIn("V2_AUDIT", script_text)
        self.assertNotIn("v2_audit", script_text)
        self.assertNotIn("blind_key_PRIVATE", script_text)

        iit_csv = ROOT / "evidence_v3" / "evidence_iitbhu.csv"
        self.assertTrue(iit_csv.exists(), f"Local corpus required for test_08: {iit_csv}")
        with iit_csv.open(encoding="utf-8-sig", newline="") as f:
            iit_rows = {r["evidence_id"]: r for r in csv.DictReader(f)}
        self.assertEqual(len(bvp.REQUIRED_IIT_IDS), 22)
        for eid in bvp.REQUIRED_IIT_IDS:
            utt = iit_rows[eid]["original_sentence"].lstrip("\ufeff").strip()
            self.assertNotIn(utt, script_text, f"Verbatim IIT-BHU sentence for {eid} still embedded in {script_path.name}!")
            ref = iit_rows[eid]["source_ref"].strip()
            self.assertNotIn(ref, script_text, f"Hardcoded source_ref for {eid} still embedded in {script_path.name}!")

        # Missing evidence_iitbhu.csv must fail gracefully with clear instructions and write no files
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "does_not_exist.csv"
            out_missing = Path(td) / "out_missing"
            res = subprocess.run(
                [sys.executable, str(script_path), "--iit-csv", str(missing), "--out-dir", str(out_missing)],
                cwd=str(ROOT), capture_output=True, text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertNotIn("Traceback", res.stderr)
            self.assertIn("evidence_iitbhu.csv", res.stderr)
            self.assertIn("extract_evidence.py", res.stderr)
            self.assertIn("CC BY-NC-SA 4.0", res.stderr)
            self.assertIn("No fallback sentences or constructed examples were substituted", res.stderr)
            self.assertFalse(out_missing.exists(), "Output directory should not be created when corpus is missing!")

            # Truncated evidence_iitbhu.csv missing required IDs must also fail gracefully
            trunc = Path(td) / "trunc.csv"
            trunc.write_text("evidence_id,original_sentence,source_corpus,source_ref,source_license\n", encoding="utf-8")
            res2 = subprocess.run(
                [sys.executable, str(script_path), "--iit-csv", str(trunc), "--out-dir", str(out_missing)],
                cwd=str(ROOT), capture_output=True, text=True,
            )
            self.assertNotEqual(res2.returncode, 0)
            self.assertNotIn("Traceback", res2.stderr)
            self.assertIn("EV-IIT-0878", res2.stderr)
            self.assertIn("EV-IIT-0276", res2.stderr)
            self.assertFalse(out_missing.exists())

            # Simulated fresh public clone: ONLY build script + tracked evidence_ud_bhtb.csv
            # + locally regenerated evidence_iitbhu.csv (NO reclassified_190_audit.csv or private keys!)
            clone = Path(td) / "fresh_clone"
            (clone / "scripts").mkdir(parents=True)
            (clone / "evidence_v3").mkdir(parents=True)
            (clone / "scripts" / "build_v3_pilot_sheets.py").write_bytes(script_path.read_bytes())
            (clone / "evidence_v3" / "evidence_ud_bhtb.csv").write_bytes(
                (ROOT / "evidence_v3" / "evidence_ud_bhtb.csv").read_bytes()
            )
            (clone / "evidence_v3" / "evidence_iitbhu.csv").write_bytes(iit_csv.read_bytes())
            res_ok = subprocess.run(
                [sys.executable, str(clone / "scripts" / "build_v3_pilot_sheets.py")],
                cwd=str(clone), capture_output=True, text=True,
            )
            self.assertEqual(res_ok.returncode, 0, res_ok.stderr)
            out_ok = clone / "data" / "v3_pilot_blinded"
            with (out_ok / "pilot_v3_key_PRIVATE.csv").open(encoding="utf-8-sig", newline="") as f:
                key_rows = list(csv.DictReader(f))
            self.assertEqual(len(key_rows), 44)
            by_id = {r["source_id"]: r for r in key_rows}
            for eid in bvp.REQUIRED_IIT_IDS:
                self.assertIn(eid, by_id)
                kr = by_id[eid]
                self.assertEqual(kr["source_license"], "CC BY-NC-SA 4.0")
                self.assertIn("Project Varanasi", kr["attribution"])
                self.assertTrue(kr["doc_seq"], f"Missing doc_seq for {eid}")
                self.assertTrue(kr["line_range"], f"Missing line_range for {eid}")
                self.assertEqual(kr["source_ref"], iit_rows[eid]["source_ref"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
