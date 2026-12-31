# Bhojpuri Computational Grammar & Kāraka-Role Research

**Research Question:** Can we develop a mathematically precise, computationally executable formal grammar of Bhojpuri that captures its grammatical relations, multifunctional postposition `के`, dialectal variation, and word-order patterns more faithfully than approaches transferred directly from Hindi?

> **Current Status (Honest Snapshot — Branch `evidence-v3`):**
> - **Native-speaker validation (`[T4]`) is currently `0` items.** All corpus tags and grammar evaluations remain provisional pending Stage Four elicitation (`P1–P9`).
> - **Formalism choice is currently OPEN** (between `MMCCG` and Displacement Calculus `D`, with `MILL1` proof nets strictly as a verification lens; see [`FORMALISM_COMPARISON_V1.md`](FORMALISM_COMPARISON_V1.md) and [`FORMALISM_ADVERSARIAL_REVIEW_V1.md`](FORMALISM_ADVERSARIAL_REVIEW_V1.md)).
> - **QNLP development is ON HOLD** — existing quantum scripts/logs are exploratory toy baselines only. **No quantum advantage is claimed.**
> - **Do NOT distribute legacy `data/annotator_{1,2}_sheet.csv` (v1)** — they leak IDs, source metadata, and task prompts. Use **`data/v3_pilot_blinded/`** instead (see below).

---

## Git Branches (Frozen Baselines vs. Active Stage)

| Branch | Commit | Purpose |
| --- | --- | --- |
| `main` | `f0e8ea4` | **Frozen** v1 exploratory pipeline + [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md) |
| `formal-grammar-v2` | `66bea83` | **Frozen** v2 type-level pregroup prototype (`s^{2m}[ω]`), blinded v2 packets, IAA v2 |
| `evidence-v3` *(active)* | `ac43c10` *(remote)*; local Stage 5 / Remediation commit prepared *(not pushed)* | Public corpus evidence pipeline, adversarial audits, formalism comparison/review, clean v3 pilot builder (local corpus required, zero embedded IIT-BHU fallbacks), and reproducibility fixes |

---

## Key Documents & Repository Map

- **Audits & Reviews:**
  - [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md) — v1 audit (exposes oracle baselines, tautological `SWAP·SWAP⁻¹=I`, live `lambeq 0.5.0` shot-noise fragility)
  - [`ADVERSARIAL_AUDIT_V2.md`](ADVERSARIAL_AUDIT_V2.md) — 5 structural bugs & 3 methodological gaps in `grammar_v2`
  - [`FORMALISM_COMPARISON_V1.md`](FORMALISM_COMPARISON_V1.md) — 4-framework comparison (`Pregroup`, `D`, `MMCCG`, `MILL1` meta-logic)
  - [`FORMALISM_ADVERSARIAL_REVIEW_V1.md`](FORMALISM_ADVERSARIAL_REVIEW_V1.md) — adversarial counterexamples breaking `MMCCG`'s provisional selection
  - [`ANNOTATION_REMEDIATION_REPORT.md`](ANNOTATION_REMEDIATION_REPORT.md) — Stage 1 annotation repairs
  - [`REPRODUCIBILITY_REMEDIATION_REPORT.md`](REPRODUCIBILITY_REMEDIATION_REPORT.md) — Stage 1 reproducibility repairs
- **Evidence & Planning:**
  - [`RESOURCE_INVENTORY.md`](RESOURCE_INVENTORY.md) — public corpus catalog & licensing notes
  - [`EVIDENCE_ANALYSIS_V3.md`](EVIDENCE_ANALYSIS_V3.md) — empirical findings (`≥11` `के` uses, `0` ergative `ने` in BHTB, `965` `का`=`"what"` traps, `N+PL+के`)
  - [`VALIDATION_GAPS_V3.md`](VALIDATION_GAPS_V3.md) — `P1–P9` native-speaker validation priorities
- **Annotation Packets & IAA:**
  - `data/v3_pilot_blinded/` *(recommended guide/schema; generated `pilot_v3_*.csv` excluded from GitHub!)* — regenerate clean **44-item blinded Pass 1 + 12-pair Pass 2** pilot CSVs locally via `scripts/build_v3_pilot_sheets.py` (**zero private files required** — uses tracked `evidence_ud_bhtb.csv` + locally generated `evidence_iitbhu.csv`); neutral [`ANNOTATION_GUIDE_V3.md`](data/v3_pilot_blinded/ANNOTATION_GUIDE_V3.md) separates `missing`, `UNSURE`, `NA`, and `PRO_DROP`
  - `data/v2_blinded/` *(archived)* — 190-item blinded v2 packet & 28-item pilot
  - `data/` *(archived legacy v1 — DO NOT distribute)* — original 190-row master + leaky v1 sheets
  - `scripts/build_v3_pilot_sheets.py` & `scripts/compute_iaa_v3.py` — Stage 1 remediated tools
- **Frozen Grammar & Exploratory QNLP Code:**
  - `grammar/` (v1 baseline) & `grammar_v2/` (v2 prototype, archived; see `ADVERSARIAL_AUDIT_V2.md`)
  - `qnlp/` (exploratory toy simulator + Colab notebook; `hash()` replaced with SHA-256 for reproducibility)
  - `validation_audit/` — historical logs from live `lambeq 0.5.0` & pretrained-encoder audits
- **Tests & Licensing:**
  - `tests/test_remediation.py` — checks ID uniqueness, zero leak, independent shuffles, missing/`NA`/`UNSURE` IAA, deterministic hashing, zero hardcoded paths, untracked restricted CSVs, and fresh-clone pilot generation
  - [`LICENSE`](LICENSE) (code-only MIT, provisional) & [`LICENSE_NOTES.md`](LICENSE_NOTES.md) (per-dataset `CC BY-SA 4.0` / `CC BY-NC-SA 4.0` matrix)
  - [`requirements.txt`](requirements.txt) (core: Python `>=3.12` stdlib only) & [`requirements-qnlp.txt`](requirements-qnlp.txt) (optional pinned QNLP/encoder deps)

---

## Reproducible Execution (Python `>=3.12`, stdlib only)

### 1. Fetch public upstream corpora (outside Git)
```bash
# Default location: ../bhojpuri_public_data  (override with BHO_DATA_ROOT=/your/path for audit/mine)
bash scripts/download_public_data.sh
```

### 2. Run core pipelines & tests (zero third-party dependencies, zero private files required)
```bash
# Evidence extraction & artifact audit (must run extract_evidence.py before build_v3_pilot_sheets.py)
python3 evidence_v3/extract_evidence.py
python3 scripts/audit_corpus_artifacts.py
python3 scripts/mine_candidates.py

# Stage 1 remediation & blinded pilot generation (requires evidence_iitbhu.csv + tracked evidence_ud_bhtb.csv)
python3 scripts/build_v3_pilot_sheets.py
python3 scripts/compute_iaa_v3.py --self-test
python3 -m unittest tests/test_remediation.py

# Frozen baseline grammar regression tests (do not treat v2 as finalized formalism!)
python3 -m unittest grammar/test_pregroup_grammars.py
python3 -m unittest grammar_v2/test_pregroup_v2.py
python3 scripts/compute_iaa_v2.py --self-test

# Compute IAA on completed v3 pilot annotations (after Stage Four elicitation)
python3 scripts/compute_iaa_v3.py \
  --a1 path/to/pilot_v3_annotator_1_completed.csv \
  --a2 path/to/pilot_v3_annotator_2_completed.csv \
  --pass2-a1 path/to/pilot_v3_pass2_annotator_1_completed.csv \
  --pass2-a2 path/to/pilot_v3_pass2_annotator_2_completed.csv \
  --dialect-meta path/to/annotator_metadata_v3_filled.csv \
  --out-dir data/v3_pilot_blinded/iaa_results
```

*(Optional QNLP/encoder dependencies are listed in [`requirements-qnlp.txt`](requirements-qnlp.txt). Do **not** rerun QNLP claims until Paper 1's grammar is validated and selected.)*

---

## Immediate Next Steps
1. Recruit `4–6` native Bhojpuri speakers across `≥2` dialect regions to complete `data/v3_pilot_blinded/` (`P1–P9`, especially `P3`, `P4`, `P8`, `P9`).
2. Run a matched 30–50-sentence `MMCCG` vs. Displacement Calculus (`D`) bake-off on the validated pilot before redesigning the grammar engine.
3. Confirm final code license (`LICENSE`) and keep private keys (`*_PRIVATE.csv`) and participant responses out of Git.
