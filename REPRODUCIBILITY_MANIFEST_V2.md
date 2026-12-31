# Publication-Safe File Inventory & Reproducibility Manifest (`formal-grammar-v2`)

- **Baseline commit (`main`, immutable):** `f0e8ea454ba2f96481ac01df0de2f7b04736fa80`
- **Branch:** `formal-grammar-v2` (do **not** merge into `main` until independent review completes)
- **Runtime:** Python `3.12` (stdlib only — zero external dependencies for all v2 scripts & tests)

---

## 1. Publication-Safe Files Included in `formal-grammar-v2`

| Path | Role | Licensing / Safety Status |
| --- | --- | --- |
| `.gitignore` | Updated to block private blinding keys, unblinding audit mapping, and future participant/response files | Repo config (safe) |
| `FORMAL_GRAMMAR_SPEC.md` | Atomic types, partial orders, 5-way `के`, plural clitics, 10 open questions | Original documentation (safe) |
| `PRECYCLIC_RULES.md` | D&S (2019) Eq. (7)/(8) rules, overgeneration counterexamples, `R1–R4`/`E1` restrictions | Original documentation (safe) |
| `MATHEMATICAL_DERIVATIONS.md` | Verbatim machine-verified proof traces & unprovable negative examples | Original documentation (safe) |
| `GRAMMAR_VALIDATION_PLAN.md` | Epistemic status matrix & Gates 1–4 validation roadmap | Original documentation (safe) |
| `REPRODUCIBILITY_MANIFEST_V2.md` | This file inventory, exclusion list, license audit & exact commands | Original documentation (safe) |
| `scripts/build_v2_blinded_sheets.py` | Deterministic generator for blinded Pass 1, Pass 2, and 28-item pilot packets | Original code, stdlib-only (safe) |
| `scripts/compute_iaa_v2.py` | Repaired IAA script (span F1/head match, QWK+LWK, `na` exclusion, multi-label Jaccard/F1, dialect pair) | Original code, stdlib-only (safe) |
| `grammar_v2/__init__.py` | Package init | Original code (safe) |
| `grammar_v2/pregroup_v2.py` | Bounded BFS type-level pregroup prover (zero `itertools.permutations`) | Original code, stdlib-only (safe) |
| `grammar_v2/lexicon_v2.py` | Transparent lexicons for `hindi_karaka`, `bho_mono_ke`, `bho_poly_ke` | Original code, stdlib-only (safe) |
| `grammar_v2/test_pregroup_v2.py` | 8 positive, negative, exhaustive 30-permutation & AST regression tests | Original code, stdlib-only (safe) |
| `grammar_v2/evaluate_v2.py` | Formal dev vs. held-out unseen evaluator & proof-trace generator | Original code, stdlib-only (safe) |
| `grammar_v2/dev_split.json` | Controlled dev examples (`28` items: `3` HI, `25` BHO) | Constructed / published D&S (2019) + 3 cited IIT-BHU seeds (CC BY-NC-SA 4.0) |
| `grammar_v2/heldout_test_split.json` | `26` unseen constructed controls + `20` unseen corpus sentences (`10` IIT-BHU, `10` UD_Bhojpuri-BHTB) | **Mixed license note — see §3** |
| `grammar_v2/eval_results_v2.json` | Machine-readable evaluation outputs | Derived metrics (safe) |
| `grammar_v2/eval_results_v2.md` | Human-readable evaluation summary | Derived metrics (safe) |
| `grammar_v2/sample_proof_traces_v2.txt` | Verbatim proof traces backing `MATHEMATICAL_DERIVATIONS.md` | Derived traces (safe) |
| `data/v2_blinded/ANNOTATION_GUIDE_V2.md` | Blinded two-pass native-speaker annotation instructions | Original guide (safe) |
| `data/v2_blinded/annotator_metadata_template.csv` | Blank dialect-background form (only `A1`/`A2` placeholders) | Blank template, zero PII (safe) |
| `data/v2_blinded/full_annotator_1_blind.csv` | Blank, blinded, shuffled Pass 1 sheet (`n=190`) | CC BY-NC-SA 4.0 derived (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/full_annotator_2_blind.csv` | Blank, blinded, shuffled Pass 1 sheet (`n=190`, distinct shuffle) | CC BY-NC-SA 4.0 derived (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/pilot_annotator_1.csv` | Blank, blinded 28-item pilot sheet | CC BY-NC-SA 4.0 derived (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/pilot_annotator_2.csv` | Blank, blinded 28-item pilot sheet (distinct shuffle) | CC BY-NC-SA 4.0 derived (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/paired_pass2_annotator_1.csv` | Blank, blinded Pass 2 paired sheet (`n=36`, randomized X/Y) | Constructed minimal pairs (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/paired_pass2_annotator_2.csv` | Blank, blinded Pass 2 paired sheet (`n=36`, distinct shuffle) | Constructed minimal pairs (blank, zero PII, zero blinding leaks) |
| `data/v2_blinded/v2_sheet_summary.json` | Aggregate counts only (no sentence-level mapping or IDs) | Aggregate stats (safe) |

---

## 2. Files Excluded from Git (`.gitignore`)

| Excluded Path | Reason |
| --- | --- |
| `data/v2_blinded/blind_key_PRIVATE.csv` | Maps opaque `ITEM-###` IDs back to `v1_sentence_id`, `pair_id`, `condition`, `source_type`, and `source_location`. Publishing would unblind annotator sheets. |
| `data/v2_blinded/paired_pass2_key_PRIVATE.csv` | Maps `PAIR-##` IDs and X/Y swaps back to `anchor` vs. `target` condition labels. Publishing would unblind Pass 2. |
| `data/v2_blinded/reclassified_190_audit.csv` | Contains **both** `opaque_item_id` and `v1_sentence_id` / `condition` / `source_type` / `source_location`. Excluded to prevent indirect reconstruction of `blind_key_PRIVATE.csv` on a public repository. *(A separate copy with `opaque_item_id` and `in_pilot_28` stripped can be created locally if public reclassification audit review is desired.)* |
| `grammar_v2/__pycache__/`, `*.pyc` | Machine-generated Python bytecode. |
| `bhojpuri_public_data/` | Raw upstream corpora (~14 MB); fetch reproducibly via `scripts/download_public_data.sh`. |
| Future `*_completed*.csv`, `*_raw*.csv`, `annotator_metadata_filled*.csv`, `iaa_results/` | Prevents accidental commit of confidential participant identities or raw human responses. |

---

## 3. Unresolved Licensing / Attribution Note

1. **Public derived blank sheets (`data/v2_blinded/*.csv`):** Contain verbatim sentences derived from **IIT (BHU) Project Varanasi (`ver-1.3`)**, licensed **CC BY-NC-SA 4.0** (non-commercial, attribution, ShareAlike — attributed in `LICENSE_NOTES.md` and `ANNOTATION_GUIDE_V2.md`).
2. **Mixed-license file (`grammar_v2/heldout_test_split.json`):** Contains `10` unseen sentences from **IIT-BHU `ver-1.3`** (`CC BY-NC-SA 4.0`) and `10` unseen sentences from **`UD_Bhojpuri-BHTB`** (`CC BY-SA 4.0`). While both allow non-commercial research redistribution with attribution, `CC BY-NC-SA 4.0` adds a NonCommercial restriction absent from `CC BY-SA 4.0`. Before any formal archival deposit (e.g., Zenodo), split the two corpus subsets into separately licensed files (or store IDs/pointers only).

---

## 4. Reproducibility Commands (Zero External Dependencies)

```bash
# 1. Verify v2 formal pregroup tests (incl. AST no-permutations + 30/30 exhaustive order checks)
python3 -m unittest -v grammar_v2/test_pregroup_v2.py

# 2. Verify repaired IAA calculator
python3 scripts/compute_iaa_v2.py --self-test

# 3. Verify v1 baseline tests remain intact
python3 -m unittest -v grammar/test_pregroup_grammars.py
python3 scripts/compute_iaa.py --self-test

# 4. Regenerate dev/held-out evaluation & proof traces (requires ../bhojpuri_public_data/ for corpus sampling)
python3 -m grammar_v2.evaluate_v2

# 5. Regenerate blinded v2 sheets (writes local *_PRIVATE.csv keys, which stay .gitignored)
python3 scripts/build_v2_blinded_sheets.py
```

> **Note on reproducing `scripts/build_v2_blinded_sheets.py`:** Because `blind_key_PRIVATE.csv` and `paired_pass2_key_PRIVATE.csv` are excluded from Git, deterministic seeds inside `build_v2_blinded_sheets.py` (`20261231`, `101`, `202`, `303`, `404`, `505`, `606`, `707`) allow authorized researchers with `data/annotation_sheet_master.csv` to reproduce the exact opaque-ID mapping locally.
