# Grammar Validation Plan & Epistemic Status Matrix

> **Purpose:** Keep every claim in this repository strictly calibrated to what is **implemented**, **mathematically proven**, **empirically supported**, or **still hypothetical**. No quantum experiments, no Magahi/Maithili expansion, and no publication claims precede completion of Gates 1–3 below.

---

## 1. Epistemic Status Matrix (Honest Snapshot — `formal-grammar-v2`)

| Claim / Component | Implemented | Mathematically Proven | Empirically Supported | Hypothetical / Unvalidated |
| --- | :---: | :---: | :---: | :---: |
| **Blinded v2 annotation sheets & 28-item pilot** (`data/v2_blinded/`) | YES | Automated zero-leak & distinct-shuffle assertions PASS | Pending native speakers | Native-speaker acceptability & role judgments (**0 human ratings collected yet**) |
| **Repaired IAA script** (`scripts/compute_iaa_v2.py`) | YES | Unit `--self-test` verifies κ+CI, QWK+LWK, span F1/head, `na`-exclusion, multi-label Jaccard/F1 | Ready for pilot data | Actual cross-dialect IAA scores |
| **Non-ergative `ने` absence in written Bhojpuri** | Audit scripts in `v1` | n/a | **YES** (3 corpora: BHTB `27/0`, IIT-BHU `439/1`, BHLTR `960/7`; all 7 IIT-BHU `ने` tokens accounted for) | Whether *all* spoken urban/Purvanchal dialects uniformly reject `ने`/`को` |
| **`के` multifunctionality across genres/docs** | Audit + `v2` lexicon | n/a | **YES** (all 18 IIT-BHU docs; BHTB `440/907 = 48.5%` of `case`) | Exact spoken frequency of dual-`के` ambiguity vs. prosodic disambiguation |
| **Type-level `(;ll)/(;rr)` prover without `permutations()`** (`grammar_v2/pregroup_v2.py`) | YES | AST check (`0` `permutations`); **exhaustive `0/30` mismatches** (`2/6` trans, `6/24` ditrans V-final only) under `R1–R4` | Not yet tested on human-validated data | Whether owner-scoped `s^{2m}[\omega]` reduces to a standard pure-pregroup fragment (mentor review needed) |
| **Overgeneration counterexamples for unrestricted Eq. (7)/(8)** | YES (documented in `PRECYCLIC_RULES.md`) | **YES** (`SVO*`, `SOVI*` leak via base-arg smuggling; `6/24` ditransitive leaks without owner scope) | n/a | Comparison against CCG / Displacement Calculus / Lambek-Grishin |
| **v2 evaluation on `dev_bhojpuri` & `heldout_constructed`** (`grammar_v2/eval_results_v2.md`) | YES | Deterministic reproduction | Controlled syntactic check only (`16/16` cov, `0/10` FA, `16/16` role acc for `bho_poly_ke+anim` vs. `0/16` Hindi, `12/16` `mono-ke`, `3/16` `SOV-pos`) | **Provisional reference roles — NOT native-speaker gold** |
| **Open-domain corpus coverage** (`TEST-IIT-01..10`, `TEST-BHTB-01..10`) | YES | n/a | **`0/20` end-to-end (`83.5%` token OOV, `0` in-lexicon syntax failures)** | Requires morphological analyzer / supertagger before claiming real-world parsing coverage |
| **Verb $\phi$-agreement features (`डंटनी=3h`, `देखनीं=2hon`)** | Provisional lexicon entries | n/a | `MP-01a` attested in IIT-BHU `doc4:L29275` | **HYPOTHESIS** — requires ≥2-dialect native verification |
| **Postverbal extraposition (`E1`) acceptability** | Optional toggle (`default False`) | Precision/recall tradeoff measured (`+2` dev cov, `+2/10` held-out FA on `SIVO`/`SVO`) | `BHO-124/128/132/135/137/138` & `BHTB f2-15` attested | Whether speakers judge single postverbal arguments (`MP-08d`, `09d`, `11d`) grammatical or degraded |
| **Quantum advantage / QNLP superiority** | **PAUSED** | **NOT proven** (v1 toy sim was tautological; `lambeq` had `2/6` unresolved seeds at 4,096 shots) | **None** | Deferred until Gates 1–4 complete |

---

## 2. Step-by-Step Validation Gates

### Gate 1 — Blinded Native-Speaker Pilot (`n = 28`)
1. Recruit **≥2 independent native Bhojpuri speakers** from **different dialect areas** (e.g., Southern/Saran vs. Western/Varanasi, Northern/Gorakhpur, or Nepal Terai).
2. Send each annotator **only**: `ANNOTATION_GUIDE_V2.md`, `annotator_metadata_template.csv` (their row), and `pilot_annotator_{1,2}.csv`. Keep `blind_key_PRIVATE.csv`, `paired_pass2_key_PRIVATE.csv`, and `reclassified_190_audit.csv` **strictly withheld**.
3. Run:
   ```bash
   python3 scripts/compute_iaa_v2.py \
     --a1 <completed_pilot_1.csv> \
     --a2 <completed_pilot_2.csv> \
     --private-key data/v2_blinded/blind_key_PRIVATE.csv \
     --dialect-meta <completed_metadata.csv> \
     --out-dir data/v2_blinded/pilot_iaa_results
   ```
4. Inspect low-agreement items (`disagreements_v2.csv`):
   - Check ordinal naturalness (`QWK`, `LWK`, `MAE`), closed categorical (`κ`, `BP/PABAK`, 95% CI), free-text role spans (`exact`, `token F1`, `head match`), and `ke_roles_list` (`Jaccard`, `F1`).
   - Revise **guide wording** (without dictating item answers), lock `ANNOTATION_GUIDE_V2.md`.

### Gate 2 — Full Blinded Pass 1 (`n = 190`) + Pass 2 Paired (`n = 36`)
1. Annotators complete `full_annotator_{1,2}_blind.csv`, freeze raw copies, and **only afterwards** open and complete `paired_pass2_annotator_{1,2}.csv`.
2. Run `scripts/compute_iaa_v2.py` with `--pass2-a1`, `--pass2-a2`, `--private-key`, and `--dialect-meta`.
3. Report agreement **overall**, **by source type** (`iitbhu_corpus` [145] vs. `minimal_pair_proposed` [45]), **by reclassified phenomenon**, and **by dialect pair** (flagging `n < 10` strata honestly).
4. Adjudicate disagreements while **preserving genuine dialect splits** (do not force false consensus on e.g. `डंटनी` or `MP-08d`).
5. **Cleanup follow-up:** Replace Part 1 false-positive buckets (`bare_obj_trans` 6/28, `ditrans_recip` 1/8, `non_sov_or_front` 6/20) with manually triaged corpus sentences if a larger corpus benchmark is needed.

### Gate 3 — Formal-Grammar Mentor Review & Frozen Held-Out Test
1. Share `FORMAL_GRAMMAR_SPEC.md`, `PRECYCLIC_RULES.md`, `MATHEMATICAL_DERIVATIONS.md`, and Gate 2 human-adjudicated tables with a formal-grammar mentor.
2. Resolve the key theoretical decisions:
   - Owner-scoped `s^{2m}[\omega]` vs. pure pregroup / Displacement Calculus / Lambek-Grishin.
   - `UNIT-LL` soundness for semantic functors (`FHilb` / `lambeq`).
   - Animacy vs. definiteness/specificity gating on `ke:DOM` (cf. `BHO-034`, `BHO-039`).
   - `E1` extraposition gate based on native ratings of `MP-08d`, `MP-09d`, `MP-11d`, and `BHO-124/132/137/138`.
   - Compositional treatment of light/compound verbs, passives, and pro-drop.
3. Update `grammar_v2` on a **development split** derived from adjudicated items (e.g., 50% of corpus + 6 of 12 `MP` families), **freeze** the grammar (git tag), and evaluate **once** on the untouched **held-out test split** (remaining 50% + 6 `MP` families + `TEST-IIT-01..10` / `TEST-BHTB-01..10` **with a separately built, blind-annotated POS/morphological lexicon** rather than ad-hoc rule tweaking!).
4. Report coverage (in-lexicon & end-to-end), false-acceptance rate on native-rated ungrammatical items, role-assignment exact/F1 against adjudicated gold, and ambiguity rate vs. Hindi `κ_i` and `SOV-positional`.

### Gate 4 — Only After Gates 1–3 Pass: Non-Oracle NLP & QNLP Applications
- Build a **non-oracle** parser/tagger pipeline (no gold `roles` or gold `nps`).
- Probe/fine-tune multilingual encoders (`MuRIL`, `IndicBERTv2`, `XLM-R`) on ≥20–50 human-validated minimal-pair sets (not `n = 1` frozen cosine distance).
- Fix `qnlp/bhojpuri_qnlp_colab.ipynb` (`hashlib` seeding, single model load, add `HI-DAT` and `BHO-DUAL-KE`), then run **trained** `lambeq` circuits against matched classical neural/tensor baselines on identical data and parameter budgets — treating QNLP strictly as an empirical application, **not** a pre-committed advantage claim.
- **Do not expand** to Magahi or Maithili until the Bhojpuri formal grammar passes Gates 1–3.
