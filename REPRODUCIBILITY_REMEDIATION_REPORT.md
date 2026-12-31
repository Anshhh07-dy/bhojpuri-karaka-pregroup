# Reproducibility Remediation Report (`REPRODUCIBILITY_REMEDIATION_REPORT`)

> **Research Remediation Stage 1 — Part B & C Deliverable (Branch `evidence-v3`, baseline `ac43c10`)**
>
> **Status:** Complete (all identified portability, hashing, dependency, README, and licensing gaps repaired and verified; local commit prepared on `evidence-v3`, **not pushed**). **No** grammar redesign, **no** new QNLP experiments.

---

## 1. Machine-Specific Paths Audited & Fixed

### Fixed in Active Tracked Files
| File & Line(s) | Previous Hardcoded Path | Remediation Applied |
| --- | --- | --- |
| [`scripts/audit_corpus_artifacts.py`](scripts/audit_corpus_artifacts.py) (lines 23–25) | `Path("/home/antigravity/bhojpuri_public_data")`, `Path("/home/antigravity/bhojpuri-karaka-pregroup/data/...")` | `ROOT = Path(__file__).resolve().parent.parent`; `DATA_ROOT = Path(os.environ.get("BHO_DATA_ROOT", ROOT.parent / "bhojpuri_public_data"))`; relative `OUT_JSON` / `OUT_MD`. |
| [`scripts/mine_candidates.py`](scripts/mine_candidates.py) (lines 27–28) | `Path("/home/antigravity/bhojpuri-karaka-pregroup/data")`, `Path("/home/antigravity/bhojpuri_public_data/...")` | `ROOT = Path(__file__).resolve().parent.parent`; `DATA_ROOT = Path(os.environ.get("BHO_DATA_ROOT", ROOT.parent / "bhojpuri_public_data"))`; relative `OUT_DIR` / `IIT_PATH`. |
| [`README.md`](README.md) (line 37) | `/home/antigravity/bhojpuri_public_data/` | Replaced with `../bhojpuri_public_data` / `$BHO_DATA_ROOT` override instructions. |

### Intentionally Preserved Historical Audit Logs & Colab Comments (Documented, Not Rewritten)
- `VALIDATION_REPORT.md` (lines 30, 38, 78) and `validation_audit/lambeq_cells_execution.txt` (line 2) record the exact paths used during the historical v1 audit (`/home/antigravity/...`, `/tmp/qnlp_cpu_venv`, `/tmp/pre_audit_sha256.txt`). Left untouched to preserve audit provenance.
- `qnlp/bhojpuri_qnlp_colab.ipynb` (line 151) contains a commented example `# e.g. "/content/annotation_sheet_master.csv"` — standard optional Google Colab upload path, harmless.

---

## 2. Non-Deterministic `hash()` Audit & Fixes

- **Found & fixed (`3` calls in [`qnlp/bhojpuri_qnlp_colab.ipynb`](qnlp/bhojpuri_qnlp_colab.ipynb)):**
  - `Cell 2`: Added `import hashlib` and deterministic helper `det_seed(key: str) -> int` using `int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big") % (2**32)`.
  - `Cell 4` (`tok_vec`, `contract_ditrans`, `elman_rnn`, formerly lines 173, 178, 195): Replaced `abs(hash(...)) % (2**32)` (which varies with `PYTHONHASHSEED`) with `det_seed(...)`.
- **Audited and verified clean (left untouched to preserve baselines):**
  - `scripts/`, `evidence_v3/`, `grammar/`, `grammar_v2/`, `qnlp/classical_and_sim_check.py`: **zero** calls to built-in `hash()` (confirmed via AST check in `tests/test_remediation.py`).
  - Note on `qnlp/classical_and_sim_check.py` (lines 46, 53, 75): Uses `random.Random(f"{seed}:{token}")`, which in Python `3.x` (`version=2`) seeds deterministically via **SHA-512** (unaffected by `PYTHONHASHSEED`). Left untouched so frozen `qnlp/sim_results.{json,md}` numbers remain byte-identical.
- **New `scripts/build_v3_pilot_sheets.py` & `scripts/compute_iaa_v3.py`:** Use explicit `hashlib.sha256` (`det_seed`) for all opaque IDs, shuffles, and bootstrap RNG seeding. Cross-process test with `PYTHONHASHSEED=1` vs. `PYTHONHASHSEED=99999` produced **byte-identical** outputs.

---

## 3. Dependency & Version Documentation

- Created [`requirements.txt`](requirements.txt) — explicitly documents that the **entire core pipeline** (corpus audits, evidence extraction, annotation generation, IAA v1–v3, frozen `grammar`/`grammar_v2`, remediation tests) requires **only Python `>= 3.12` stdlib** (tested on `Python 3.12.16`).
- Created [`requirements-qnlp.txt`](requirements-qnlp.txt) — records optional pinned versions verified in the existing CPU-only audit environment (`lambeq==0.5.0`, `torch==2.16.0` [note `+cpu` wheel], `transformers==5.27.1`, `numpy==2.6.0`, `scipy==1.18.1`, `pandas==3.1.2`, `scikit-learn==1.10.0`). Note: **no new QNLP runs were executed.**

---

## 4. `README.md` Audit & Overhaul

### Stale / Misleading Items Fixed
- Previously only described `main` (`f0e8ea4`), omitted `formal-grammar-v2` (`66bea83`) and `evidence-v3` (`ac43c10`), and **dangerously instructed native speakers to fill legacy leaky `data/annotator_{1,2}_sheet.csv`**.
- Previously highlighted v1 `27/28` and toy simulator `6/6` without linking `VALIDATION_REPORT.md`, `ADVERSARIAL_AUDIT_V2.md`, `FORMALISM_COMPARISON_V1.md`, or `FORMALISM_ADVERSARIAL_REVIEW_V1.md`.
- Updated [`README.md`](README.md) to reflect: frozen vs. active branches (including accurate local-commit status on `evidence-v3`), **`[T4] = 0` speaker validation**, **open formalism decision (`MMCCG` vs. `D`)**, **QNLP on hold / zero quantum advantage**, prominent warning against legacy v1 sheets, pointer to `data/v3_pilot_blinded/`, portable `$BHO_DATA_ROOT` commands, and links to every audit/comparison/remediation report.

---

## 5. Code & Dataset Licensing Verification

- **Added [`LICENSE`](LICENSE):** Explicit **MIT License scoped strictly to original source code, scripts, and test utilities** — explicitly excluding upstream corpora and dataset-derived CSVs/audits. *(Marked provisional pending repository owner confirmation of MIT vs. CC BY-NC-SA 4.0 for code before public release.)*
- **Removed all 6 verbatim `IIT-BHU v1.3` fallback sentences AND the private `reclassified_190_audit.csv` dependency from [`scripts/build_v3_pilot_sheets.py`](scripts/build_v3_pilot_sheets.py):** All `22` IIT-BHU examples (`16` mapped from former `BHO-*`/`MP-11a` IDs + `6` direct `EV-IIT-*` IDs) are now loaded exclusively from the locally supplied, properly licensed `evidence_v3/evidence_iitbhu.csv` (`CC BY-NC-SA 4.0`, regenerated from public upstream data via `bash scripts/download_public_data.sh && python3 evidence_v3/extract_evidence.py`), and all `7` UD-BHTB examples come from the tracked `evidence_v3/evidence_ud_bhtb.csv` (`CC BY-SA 4.0`), preserving `source_id`, `attribution`, `doc_seq`, and `line_range`. Zero private files are required on a fresh public clone; missing or incomplete corpus files fail gracefully with clear instructions and write no output files.
- **Updated [`LICENSE_NOTES.md`](LICENSE_NOTES.md):** Full per-directory / per-dataset license matrix separating:
  - `MIT` (code only, provisional)
  - **`CC BY-SA 4.0`**: `evidence_v3/evidence_ud_bhtb.csv` (`UD_Bhojpuri-BHTB`)
  - **`CC BY-NC-SA 4.0`**: `IIT-BHU v1.3` (`evidence_iitbhu.csv`, local-only), `BHLTR` (`evidence_bhltr.csv`, local-only), `data/*.csv`, `data/v2_blinded/*.csv`, `data/v3_pilot_blinded/pilot_v3_*.csv` (git-ignored mixed-license packet; per-row license tracked in git-ignored `pilot_v3_key_PRIVATE.csv`), aggregate audits/stats
  - **Restricted / NOT downloaded**: LDC-IL *Bhojpuri Parallel Text Corpus* (2026, CIIL Mysore, ISBN `978-81-69099-95-0`).

---

## 6. Complete Verification & Test Results

Executed after removing the private `reclassified_190_audit.csv` dependency on `Python 3.12.16` (stdlib only, no third-party packages imported):

| Command | Result | Details |
| --- | :---: | --- |
| `BHO_DATA_ROOT=../bhojpuri_public_data python3 scripts/audit_corpus_artifacts.py` + `mine_candidates.py` + `sha256sum -c` | **PASS** | `data/corpus_artifact_audit.{json,md}`, `data/annotation_sheet_master.csv`, `data/annotator_{1,2}_sheet.csv` all **byte-identical (`OK`)** *(scripts unchanged in amendment)*! |
| `python3 scripts/build_v3_pilot_sheets.py` *(with local corpus & simulated fresh clone)* | **PASS** | `44` Pass-1 items (`22` IIT-BHU + `7` UD-BHTB + `15` constructed), `12` Pass-2 pairs, `0` leaks, zero private files required; missing `--iit-csv` exits `1`, zero traceback, no output dir created. |
| `python3 -m unittest tests/test_remediation.py -v` | **PASS (`8/8`, `1.391s`)** | ID uniqueness & hex format, leak detection (incl. injected leak test), independent shuffles (incl. 4-annotator test), missing/`NA`/`UNSURE`/`PRO_DROP` IAA + duplicate-ID rejection + self-flag, `PYTHONHASHSEED=1` vs `99999` byte-identical + AST zero `hash()` scan, zero hardcoded `/home/antigravity`/`/Users/` scan, **expanded `test_07`** (4 private keys + 4 mixed-license pilot CSVs + 2 large corpus CSVs verified both `.gitignore`d and untracked), and **updated `test_08`** (zero `reclassified_190_audit.csv` / private-file dependency, zero embedded IIT-BHU sentences/`source_ref`s across all `22` IDs, graceful missing/truncated corpus exits, successful fresh-clone execution, preserved `source_id`/`attribution`/`doc_seq`/`line_range`). |
| `python3 scripts/compute_iaa.py --self-test` | **PASS** | Legacy v1 baseline intact |
| `python3 scripts/compute_iaa_v2.py --self-test` | **PASS** | Frozen v2 baseline intact |
| `python3 scripts/compute_iaa_v3.py --self-test` | **PASS** | Strict 5-way accounting verified |
| `python3 -m unittest grammar/test_pregroup_grammars.py -v` | **PASS (`10/10`, `0.018s`)** | Frozen v1 grammar untouched |
| `python3 -m unittest grammar_v2/test_pregroup_v2.py -v` | **PASS (`8/8`, `11.424s`)** | Frozen v2 grammar untouched |
| Notebook JSON parse (`qnlp/bhojpuri_qnlp_colab.ipynb`) | **PASS** | `IPYNB_JSON_OK` |

---

## 7. Complete Inventory of Changes (Local Commit Prepared, Not Pushed)

- **Modified existing files (6):** `.gitignore`, `LICENSE_NOTES.md`, `README.md`, `qnlp/bhojpuri_qnlp_colab.ipynb`, `scripts/audit_corpus_artifacts.py`, `scripts/mine_candidates.py`.
- **New files created (14):**
  - `LICENSE`, `requirements.txt`, `requirements-qnlp.txt`
  - `scripts/build_v3_pilot_sheets.py`, `scripts/compute_iaa_v3.py`
  - `data/v3_pilot_blinded/` (public: `ANNOTATION_GUIDE_V3.md`, `LICENSE_V3_PILOT.md`, `annotator_metadata_v3_template.csv`, `pilot_v3_summary.json`; **git-ignored & excluded from GitHub:** all generated mixed-license `pilot_v3_annotator_{1,2}.csv`, `pilot_v3_pass2_annotator_{1,2}.csv`, and private keys `pilot_v3_key_PRIVATE.csv`, `pilot_v3_pass2_key_PRIVATE.csv`)
  - `tests/test_remediation.py`
  - `ANNOTATION_REMEDIATION_REPORT.md`, `REPRODUCIBILITY_REMEDIATION_REPORT.md`
  - *(Pre-existing uncommitted Stage 5 docs preserved untouched: `FORMALISM_COMPARISON_V1.md`, `FORMALISM_ADVERSARIAL_REVIEW_V1.md`.)*
- **Explicitly untouched frozen paths:** `grammar/`, `grammar_v2/`, `data/*.csv`, `data/v2_blinded/*`, `qnlp/classical_and_sim_check.py`, `qnlp/sim_results.*`, `validation_audit/*`, `evidence_v3/*`, `main` (`f0e8ea4`), `formal-grammar-v2` (`66bea83`).

---

## 8. Unresolved Reproducibility Issues

1. **Colab notebook was NOT re-executed after `det_seed()` replacement:** Replacing `hash()` with `hashlib.sha256` will change Cell 4's exact random draw numbers relative to the old `validation_audit/notebook_outputs/classical_results.csv` (expected; QNLP execution is on hold, so no new run was launched). Note that Cell 4 stays verified syntactically via AST parsing.
2. **Fresh-machine / clean-clone verification of `scripts/download_public_data.sh` & `requirements-qnlp.txt`:** Core stdlib scripts were verified locally via `BHO_DATA_ROOT=../bhojpuri_public_data`, but neither a fresh clone in an empty container (re-downloading upstream corpora) nor reinstalling `requirements-qnlp.txt` from PyPI was run here.
3. **Upstream dataset redistribution & code license confirmation:** Owner should confirm **MIT** vs. **CC BY-NC-SA 4.0** for `LICENSE` (code only) and verify `IIT-BHU` / `BHLTR` redistribution terms before ever removing `evidence_iitbhu.csv` / `evidence_bhltr.csv` from `.gitignore`.
4. **Known `grammar_v2` bugs deliberately NOT fixed:** All 5 bugs in `ADVERSARIAL_AUDIT_V2.md` remain untouched in `grammar_v2/` per Stage 1 restrictions; wait for Stage Four (`P1–P9`) and the `MMCCG` vs. `D` bake-off before redesigning the grammar engine.
5. **Minor CRLF line endings:** Python `csv.DictWriter` uses RFC 4180 `\r\n` by default across existing and new CSVs; ignore `*.csv` when running `git diff --check`.
