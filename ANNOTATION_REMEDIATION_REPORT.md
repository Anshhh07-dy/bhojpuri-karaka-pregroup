# Annotation Remediation Report (`ANNOTATION_REMEDIATION_REPORT`)

> **Research Remediation Stage 1 — Part A Deliverable (Branch `evidence-v3`, baseline `ac43c10`)**
>
> **Status:** Complete (infrastructure repaired & verified; local commit prepared on `evidence-v3`, **not pushed**). **No** grammar redesign, **no** new QNLP experiments. **Native-speaker validation (`[T4]`) remains `0` items.** All v1 (`data/`) and v2 (`data/v2_blinded/`) baselines and private keys are preserved untouched.

---

## 1. Defects Found in Existing Annotation Sheets & Scripts

### A. Legacy v1 Sheets (`data/annotator_1_sheet.csv`, `data/annotator_2_sheet.csv`) — **DO NOT DISTRIBUTE**
1. **Severe ID & metadata leakage:** Exposes `sentence_id` (`BHO-022`, `MP-01d`), `pair_id`, `section` (`part1_corpus_sentences` vs. `part2_minimal_pairs`), `source_type` (`iitbhu_corpus` vs. `minimal_pair_proposed`), and `source_location` (`bhojpuri-chunked-ver-1.3.txt doc=13 sent=283 lines=135070-135085`).
2. **Hypothesis-leaking `task_prompt` (49 unique prompts):** Directly tells annotators the manipulation being tested — e.g.:
   - `Minimal pair MP-01 (hindi_ne_probe): judge naturalness, role assignment, and compare core meaning to MP-01a.`
   - `Minimal pair MP-02 (hindi_ne_ko_probe): …`
   - `Minimal pair MP-01 (role_reversed): …`
   - `Minimal pair MP-01 (scrambled_OSV): …`
3. **Unshuffled Part 2 minimal pairs:** Part 1 was shuffled differently for A1 vs. A2 (`A1==A2? False`), **but** Part 2 (`MP-01a..MP-12d`) appeared in the **identical unshuffled grouped order** for both annotators (`A1==A2? True`: `['MP-01a', 'MP-01b', 'MP-01c', 'MP-01d', 'MP-02a', 'MP-02b']`).
4. **Misplaced paired column:** `same_core_meaning_as_pair_a` sat inside the single-sentence sheet where it is inapplicable to all `142` Part 1 rows and `12` `pair-a` rows (`154/190`).

### B. v2 Blinded Sheets (`data/v2_blinded/`) — Strong Repair, 4 Remaining Gaps
1. **Pilot too small & missing Stage-Four discriminators:** `pilot_annotator_{1,2}.csv` contained `28` items (below the `30–50` target) and missed decisive Stage-Four / Stage-5B items (`के:WQ` `EV-IIT-0896` & `EV-IIT-0075`, `CP S O V`, `O EXP V_inf Modal`, `N+PL+के` vs. `*N+के+PL`, postverbal `सभे`/`सन`, fused `ओकराके`/`खोलेके` vs. emphatic `मालिके`/`मुल्के`).
2. **Sequential numeric opaque IDs (`ITEM-001`..`ITEM-190`)** still look ordered rather than random alphanumeric tokens.
3. **Conflated `missing`, `UNSURE`, `NA`, and `PRO_DROP`:** `ANNOTATION_GUIDE_V2.md` had no explicit `NA` code for `ke_function` (using `none`) or role spans, and did not cleanly distinguish skipped cells (`""`) from genuine non-applicability.
4. **Incomplete leak-detector regex:** `build_v2_blinded_sheets.py` did not check for `ev-iit`, `ev-bhtb`, `f1-/f2-/f3-`, `doc=`, `doc_seq`, `sent=`, `lines=`, `cc by`, `github`, `http`, `mmccg`, `pregroup`, `displacement`, `gold`, `expected`, `target`, or `P1–P9`.

### C. Mined Part-1 Low-Precision Audit (`data/v2_blinded/v2_sheet_summary.json`)
Manual review of the `142` mined `IIT-BHU` Part-1 rows confirmed **high noise in several v1 heuristic buckets** — justifying excluding off-target rows from the clean pilot:

| v1 Mining Category | On-Target (`yes`) | Borderline | Off-Target (`no`) | Precision (`yes`) | Typical Off-Target Failure |
| --- | ---: | ---: | ---: | ---: | --- |
| `bare_obj_trans` (`n=28`) | `6` | `1` | `21` | `21.4%` | Compound intransitives (`हो गइल`, `बन गइल`), copulas, modal |
| `ditrans_recip` (`n=8`) | `1` | `2` | `5` | `12.5%` | Passives (`दिहल गइल बा`, `कहल जाँय`) |
| `non_sov_or_front` (`n=20`) | `6` | `0` | `14` | `30.0%` | Vocatives (`सरकार`, `मेठ जी`), adverbs, postverbal `लो`/`लोग`, chunker `VGNF` error |
| `ke_obj_trans` (`n=32`) | `11` | `6` | `15` | `34.4%` | Copular origin/age (`मेरठ के हउंए`), experiencers, relational PP (`लगे`), horoscopes |
| `ke_poss` (`n=30`) | `24` | `2` | `4` | `80.0%` | `BHO-071` dative-possessive, `BHO-074` `CP`, `BHO-087` scrambled `DOM`, `BHO-075` typo |
| `perf_trans_no_ne` (`n=24`) | `21` | `2` | `1` | `87.5%` | Pro-drop/directional/participial fragments |
| **Total Part 1 (`n=142`)** | **`69`** | **`13`** | **`60`** | **`48.6%`** | **Clean subset reused in v3 pilot (excluding OCR typo `BHO-010`)** |

### D. IAA Calculator Defects (`scripts/compute_iaa.py` & `scripts/compute_iaa_v2.py`)
- **`compute_iaa.py` (v1):** Applied Cohen's κ to **free-text argument spans** (`agent_who_does_action`, `patient_what_is_affected`, `recipient_or_beneficiary`), mixed `part1` & `pair-a` rows into `same_core_meaning_as_pair_a`, omitted linear weighted κ & bootstrap CIs, silently dropped blanks, and hid missingness asymmetry from `disagreements.csv`.
- **`compute_iaa_v2.py` (v2):** Fixed free-text κ and Pass-2 separation, **but** still had **5 subtle gaps**:
  1. Treated `SPECIAL_SPAN_TOKENS = {"pro_drop", "none", "unsure"}` as ordinary text — **`UNSURE`/`UNSURE` falsely scored `exact_span_match = 1.0` and `head_token_match = 1.0`!**
  2. Mixed `none`/`unsure` into multi-label `ke_roles_list` Jaccard/F1.
  3. Silently dropped blank/`na`/`unsure` cells without per-column accounting or separate `applicability_kappa`.
  4. `disagreements_v2.csv` skipped missingness asymmetry (`if v1 and v2 and v1 != v2`).
  5. `load_csv_by_id` silently overwrote duplicate IDs instead of raising `ValueError`.

---

## 2. Remediations Implemented (`data/v3_pilot_blinded/` & `scripts/*_v3*`)

### New Files Created
- [`scripts/build_v3_pilot_sheets.py`](scripts/build_v3_pilot_sheets.py) — deterministic builder (supports `--n-annotators 2..6`; **zero private-file dependencies & zero embedded IIT-BHU sentence fallbacks** — loads all `22` IIT-BHU examples directly from local `evidence_v3/evidence_iitbhu.csv` and all `7` UD-BHTB examples from tracked `evidence_v3/evidence_ud_bhtb.csv`, with no dependency on `data/v2_blinded/reclassified_190_audit.csv`, preserving `source_id`, `attribution`, `doc_seq`, and `line_range` and failing gracefully with instructions if absent or incomplete).
- [`scripts/compute_iaa_v3.py`](scripts/compute_iaa_v3.py) — strict 5-way accounting IAA calculator (`--self-test` PASS).
- [`data/v3_pilot_blinded/ANNOTATION_GUIDE_V3.md`](data/v3_pilot_blinded/ANNOTATION_GUIDE_V3.md) — 100% neutral instructions (zero linguistic jargon/hypothesis leakage).
- [`data/v3_pilot_blinded/LICENSE_V3_PILOT.md`](data/v3_pilot_blinded/LICENSE_V3_PILOT.md) — explicit mixed-license notice.
- `data/v3_pilot_blinded/pilot_v3_annotator_{1,2}.csv` *(git-ignored, excluded from public GitHub — mixed-license; regenerate locally via `build_v3_pilot_sheets.py`)* — **44 Pass-1 blinded items** (zero duplicates, distinct lexemes across constructed probes so no twin leakage inside Pass 1):
  - **`22` verified `IIT-BHU v1.3`** rows (`CC BY-NC-SA 4.0`, incl. `BHO-007`, `BHO-031`/`EV-IIT-0910`, `BHO-034`, `BHO-039`, `BHO-044`, `BHO-060`, `BHO-071`, `BHO-087`, `BHO-121`, `BHO-124`, `BHO-138`, `MP-11a`/`EV-IIT-0028`, `EV-IIT-0276` nested `GEN` [chosen over Mojibake `EV-IIT-0696`], `EV-IIT-0769`, `EV-IIT-0804`, `EV-IIT-0896`, `EV-IIT-0075`, `EV-IIT-1826`)
  - **`7` verified `UD_Bhojpuri-BHTB`** rows (`CC BY-SA 4.0`: `EV-BHTB-0045`, `0072`, `0117`, `0136`, `0161`, `0173`, `0265`)
  - **`15` constructed non-twin probes** covering `P1–P9` (incl. `C02_KE_ERG_TEST`, `C03_INANIM_DOM`, `C04_SOIV`, `C05_OSIV`, `C06_OISV`, `C07_SOVI`, `C08_PL_BEFORE_KE`, `C09_KE_BEFORE_PL`, `C10_DUAL_KE`, `C11_BARE_ANIM`, `C12_AGR_MISMATCH`, `C13_HINDI_NE_KO`, `C14_CP_INITIAL`, `C15_MODAL_SCRAMBLE`)
- `data/v3_pilot_blinded/pilot_v3_pass2_annotator_{1,2}.csv` *(git-ignored, excluded from public GitHub)* — **12 Pass-2 paired `X/Y` comparisons** (`X/Y` order randomized per pair; covers `P3`, `P4`, `P5`, `P7`, `P8`, `P9`).
- `data/v3_pilot_blinded/annotator_metadata_v3_template.csv` — includes `is_researcher_self_yes_no` so researcher self-ratings are excluded from independent-validation eligibility!
- `data/v3_pilot_blinded/pilot_v3_summary.json` — summary metadata.
- **Private keys (`.gitignore`d, kept strictly outside public files & annotator packets):**
  - `data/v3_pilot_blinded/pilot_v3_key_PRIVATE.csv`
  - `data/v3_pilot_blinded/pilot_v3_pass2_key_PRIVATE.csv`

### Modified Existing Files (Minimal)
- [`.gitignore`](.gitignore) — added ignore rules for `data/v3_pilot_blinded/pilot_v3_*.csv` (excludes generated mixed-license annotator CSVs + private keys), `*_PRIVATE.csv`, `*_completed*.csv`, `*_raw*.csv`, `annotator_metadata_v3_filled*.csv`, and `iaa_results/`.

### Design Highlights Verified
- **Random non-sequential IDs:** `S-xxxxxx` (Pass 1) and `Q-xxxxxx` (Pass 2), hex digests from `SHA-256(seed:internal_key:salt)` — deterministic across `PYTHONHASHSEED` and completely free of source/condition ordering.
- **Independent shuffling:** Every annotator gets a distinct deterministic permutation (`det_seed(f"{seed}:p{1,2}:A{k}")`) verified unequal pairwise.
- **Strict 5-way response separation in `compute_iaa_v3.py`:** `missing` (`""`), `NA`, `UNSURE`, `PRO_DROP`, and substantive `value`. Only `both_value` pairs enter label κ / QWK / LWK / span F1 / Jaccard; `NA` agreement is reported separately via `applicability_kappa`; duplicate IDs raise `ValueError`; `disagreements_v3.csv` logs `missing_asymmetry`, `na_mismatch`, `unsure_flag`, `pro_drop_mismatch`, `span_diff`, `multilabel_diff`, and `label_diff`.

---

## 3. Verification Results

- `python3 scripts/build_v3_pilot_sheets.py` → **PASS** (`44` Pass-1 items, `12` Pass-2 pairs, `0` leaks across all 4 annotator CSVs; missing `--iit-csv` exits cleanly with code `1`, zero traceback, clear instructions, and no output directory created; succeeds in an isolated fresh clone without `reclassified_190_audit.csv`).
- `python3 scripts/compute_iaa_v3.py --self-test` → **PASS** (verified textbook κ=0.40, zero `UNSURE`/`NA`/`PRO_DROP` span inflation, ordinal filtering).
- `python3 scripts/compute_iaa.py --self-test` & `compute_iaa_v2.py --self-test` → **PASS** (legacy baselines preserved).
- `python3 -m unittest tests/test_remediation.py -v` → **`8/8` OK (`1.391s`)**, validating ID uniqueness, regex leak detection, independent shuffles (incl. 4-annotator scaling), missing/`NA`/`UNSURE`/`PRO_DROP` separation, duplicate-ID rejection, researcher self-flagging, `PYTHONHASHSEED` determinism, zero hardcoded machine paths, expanded `test_07` (4 private keys + 4 mixed-license pilot CSVs + 2 large corpus extracts are both `.gitignore`d and untracked), and `test_08` (zero `reclassified_190_audit.csv` / private-file dependency, zero embedded IIT-BHU verbatim sentences/`source_ref`s across all `22` IDs, graceful failure on missing/truncated CSV, successful generation in a simulated fresh public clone, and preserved `source_id`/`attribution`/`doc_seq`/`line_range`).
- `python3 -m unittest grammar/test_pregroup_grammars.py -v` → **`10/10` OK (`0.018s`)**; `python3 -m unittest grammar_v2/test_pregroup_v2.py -v` → **`8/8` OK (`11.424s`)**.

---

## 4. Unresolved Annotation Issues (Require Human Action)

1. **Zero native-speaker responses yet (`[T4] = 0`).** Recruiting `4–6` speakers across `≥2` dialect regions remains the #1 scientific blocker.
2. **Mixed-license private pilot packet:** `data/v3_pilot_blinded/` combines `37` `CC BY-NC-SA 4.0` items (`22` IIT-BHU + `15` constructed) and `7` `CC BY-SA 4.0` items (`UD_Bhojpuri-BHTB`). Keep under `CC BY-NC-SA 4.0` terms for private annotation and **split by `source_license`** before any public archival deposit.
3. **Full `142`-row `IIT-BHU` & `BHLTR` corpus triage remains incomplete:** The `v3` pilot solves the clean `30–50` sentence elicitation bottleneck, **not** full-corpus annotation. In particular, `BHLTR` still contains pervasive Hindi/MT contamination (`EVIDENCE_ANALYSIS_V3.md`).
4. **Raw source spelling/OCR quirk preserved verbatim:** Items like `EV-IIT-0769` (`भाड़ा`) and `EV-IIT-0804` (`पड़ल`) keep upstream precomposed nukta characters; Devanagari normalization should be documented consistently if annotators report confusion.
5. **Two-item check:** `BHO-045` and `EV-IIT-1635` both contain the proper noun `जोखन` (different sentences/phenomena, not minimal-pair twins); monitor whether annotators comment on it during piloting.
