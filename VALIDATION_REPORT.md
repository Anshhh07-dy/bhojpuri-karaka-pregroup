# Scientific Validation & Critical Audit Report

**Repository:** `Anshhh07-dy/bhojpuri-karaka-pregroup` (baseline commit `cddfd52`)
**Date:** 2026-12-31 (UTC)
**Scope:** Independent audit items **1–16** covering reproducibility, simulator/baseline validity, actual `lambeq` and pretrained-encoder execution, row-by-row dataset inspection, blinding audit, IAA statistics, formal-grammar review, related work, and required next experiments.

> **Preservation guarantee:** No pre-existing script, CSV, notebook, or result file was modified or overwritten. New execution logs from this audit are saved strictly under `validation_audit/` (`lambeq_cells_execution.txt`, `pretrained_encoder_results.json`). No quantum advantage or linguistic novelty is claimed here.

---

## Executive Summary

| Component | Audit Status | Honest Verdict |
| --- | --- | --- |
| **Determinism & README reproduction** | **PASS** | Byte-for-byte identical `sha256sum` across all CSV/JSON/MD outputs; `10/10` unit tests pass (`0.018s`); `compute_iaa.py --self-test` passes. |
| **Corpus-artifact audit** | **MOSTLY SOUND** | Strong evidence that `ने`/`को` absence in native Bhojpuri is not a TAM gap (`439` vs. `1` in IIT-BHU; `960` vs. `7` in BHLTR). Two caveats added: `doc_18` (`489` sents) is 100% duplicated from `doc_1–17`, and `HINDI_DIAG` *underestimates* Hindi/MT contamination in BHLTR. |
| **190-row annotation dataset** | **NEEDS CLEANUP** | Provenance is real (`145` IIT-BHU verbatim + `45` constructed probes), **but** Part 1 heuristic precision is low in 3 of 6 buckets (`bare_obj_trans` ≈ 25%, `non_sov_or_front` ≈ 25–30%, `ditrans_recip` ≈ 12.5% prototypical `के`-recipient). |
| **Blinding of annotator sheets (Item 11)** | **FAIL — URGENT** | Four active blinding leaks exist in `annotator_1_sheet.csv` / `annotator_2_sheet.csv`. **Do not hand these sheets to native speakers until fixed.** |
| **IAA script `compute_iaa.py` (Item 9)** | **FAIL (STATS)** | Improperly computes Cohen's κ on free-text span columns (`agent`, `patient`, `recipient`) and includes 154 `na` rows inside `same_core_meaning_as_pair_a` when run on `ALL`. |
| **Pregroup engine `pregroup_engine.py` (Item 14)** | **PARTIAL / MISNOMER** | Stage-2 does **not** execute real type-level precyclic `LL`/`RR` rewrite rules; it enumerates `permutations(all_args)` and labels bubble-sort swaps `RR`/`LL`. |
| **Custom quantum simulator `classical_and_sim_check.py` (Item 3)** | **TAUTOLOGICAL** | Double oracle + `SWAP · SWAP⁻¹ = I` cancellation. Algebraically, `F(R, C)` also cancels `CZ` gates and the verb (`HI-DAT == BHO-DAT == 0.5697` identically). |
| **`Case-aware` & `Bag-bind` baselines (Item 4)** | **ORACLE / SEMI-ORACLE** | `Case-aware` receives gold `it["roles"]`; `Bag-bind` receives manually pre-chunked `it["nps"]`. Only `Bag-add` and `Seq-RNN` read raw tokens. |
| **Live `lambeq 0.5.0` execution (Item 6)** | **EXECUTED — WORKS (WITH CAVEATS)** | `BHO-DAT` (`R`, `V3`, `C`) compiles (`cod = s`, 13 symbols) and simulates: `F(R, V3) = 1.0`, while `F(R, C)` shows severe random-seed fragility (`2/6` seeds unresolved at 4,096 shots; seed 45 gives `F = 0.999998`, `0/20`). `HI-DAT` and `BHO-DUAL-KE` diagrams are **not yet implemented** in Cell 6. |
| **Live pretrained encoders (Item 5–6)** | **EXECUTED (n=1/family)** | `google/muril-base-cased`: `0/8` pass (fails even Hindi `HI-DAT`). `xlm-roberta-base`: `2/8` pass (`BHO-BARE-ANIM` only). Tiny anisotropic cosine distances (`10⁻⁵–10⁻³`) — **not** sufficient to judge syntactic understanding without probing/fine-tuning. |

---

## 1. Reproduction of All `README.md` Commands & Regression Tests (Items 1–2)

Executed in `/home/antigravity/bhojpuri-karaka-pregroup` using Python `3.12.16` (stdlib only), comparing `sha256sum` before and after across `data/*.csv`, `data/*.json`, `data/*.md`, `grammar/*.json`, `grammar/*.md`, `qnlp/*.json`, `qnlp/*.md`:

- `python3 scripts/audit_corpus_artifacts.py` → exit `0`
- `python3 scripts/mine_candidates.py` → exit `0` (`190` rows, `0` exact normalized duplicates)
- `python3 scripts/compute_iaa.py --self-test` → exit `0` (`PASS: perfect, textbook k=0.40, skewed-prevalence paradox, QWK, empty-input`)
- `python3 -m unittest -v grammar/test_pregroup_grammars.py` → exit `0` (**`Ran 10 tests in 0.018s — OK`**; all 10 regression tests passed)
- `python3 grammar/evaluate_grammars.py` → exit `0`
- `python3 qnlp/classical_and_sim_check.py` → exit `0`
- **`diff -u /tmp/pre_audit_sha256.txt /tmp/post_audit_sha256.txt`** → **empty (zero byte difference across all outputs)**.

**One reproducibility bug found outside stdlib scripts:** `qnlp/bhojpuri_qnlp_colab.ipynb` Cell 4 (`tok_vec`, `contract_ditrans`, `elman_rnn`) uses Python's built-in `hash(...)`, which changes across processes under `PYTHONHASHSEED`. Running Cell 4 produced `Seq-RNN` scores `BHO-DAT: 1/6, HI-DAT: 0/6, BHO-BARE-ANIM: 0/6`, differing from `classical_and_sim_check.py`'s `BHO-DAT: 0/6, HI-DAT: 1/6, BHO-BARE-ANIM: 1/6`. Fix later using `hashlib` or `random.Random(f"{seed}:{token}")`.

---

## 2. Critical Audit of the Custom Quantum Simulator (Item 3)

File: `qnlp/classical_and_sim_check.py`

1. **Oracle role assignment (lines 149–168, 314):** `simulate_role_circuit(it["roles"], verb, seed, it["swaps"])` receives manually specified `agent`, `recip`, `theme` directly into qubits `q0`, `q1`, `q2`. It **never** reads `it["tokens"]`, **never** parses `के`/`ने`/`को`, and **never** runs `pregroup_engine.py`.
2. **Self-canceling SWAP gates (lines 170–173):**
   ```python
   for q1, q2 in swaps:
       _swap(state, q1, q2)
   for q1, q2 in reversed(swaps):
       _swap(state, q1, q2)
   ```
   This applies $U^\dagger U = I$. Scrambling invariance ($F(R, V_i) = 1.0$) is **hard-coded as an algebraic identity**, not discovered by quantum computation. Removing the inverse `SWAP(0, 2)` drops fidelity from `1.0` to **`0.0966` (seed 42)** and **`0.0488` (seed 43)**.
3. **Algebraic cancellation of verb and `CZ` gates:** In `sim_results.json`, `HI-DAT` (verb `दी`) and `BHO-DAT` (verb `देलस`) gave **identical** fidelities to full precision across all 6 seeds (mean `0.5697`, min `0.0723`, max `0.959826`; seed 42: `0.95982628 == 0.95982628`; seed 43: `0.17864223 == 0.17864223`). Because all `CZ` gates are diagonal in the computational basis and symmetric between `q0` and `q1` (and `q2`, `q3` are identical in `R` and `C`), the verb unitary and `CZ` entanglement cancel out in $|\langle \psi_R | \psi_C \rangle|^2$, reducing the comparison to a 2-qubit product state overlap!
4. **Noiseless invariance assumption in shot sampling (lines 323–330):** `F(R, V_i) = 1.0` is treated as noiseless, and `sample_fidelity()` runs a Bernoulli coin flip against true `f_c` rather than sampling bitstrings from $|\psi|^2$ on a quantum statevector.
5. **Contrast with `lambeq`:** The toy simulator falsely suggested `6/6 Robust` at 512 shots on every family, whereas real `lambeq 0.5.0` (Section 4 below) exposes **`2/6` unresolved seeds even at 4,096 shots** — demonstrating why toy simulators cannot substitute for `lambeq`.

**Verdict:** The custom simulator results (`qnlp/sim_results.md`) must be labeled strictly as an **illustrative sanity check / oracle toy simulation**, not experimental evidence about QNLP or Bhojpuri.

---

## 3. Audit of Classical Baselines (Item 4)

| Model (`classical_and_sim_check.py`) | Input Actually Received | Model Type | What Its Pass Rate Actually Shows |
| --- | --- | --- | --- |
| **`Case-aware`** (lines 296–304) | Oracle `it["roles"]` dict (`agent`, `recip`, `theme`) | **Oracle upper bound** | Nothing about parsing. `R, V1, V2, V3` literally pass the identical tuple into `contract_ditrans`, so `d(R, V_i) = 0` holds by Python equality. |
| **`Bag-bind`** (lines 260–267) | Manually pre-chunked `it["nps"]` pairs `(noun, marker)` | **Semi-oracle** (gold NP chunking + gold noun–marker attachment) | Even *with* gold chunking, surface marker binding drops from `6/6` (`HI-DAT`, `BHO-DAT`) to **`0/6` (`RSS = 0.0`)** on `BHO-DUAL-KE` and `BHO-BARE-ANIM` — a valid *negative* structural bound on surface marker-bags (assuming gold segmentation). |
| **`Bag-add`** (lines 253–257) | Raw `it["tokens"]` | Order-free non-oracle baseline | Correctly fails (`0/6`, exact tie `RSS = 0.0`) because all 5 conditions share the same token multiset. |
| **`Seq-RNN`** (lines 94–106) | Raw `it["tokens"]` | Untrained random baseline | Shows only that a *random, untrained* Elman tanh RNN reacts more strongly to word permutation than to marker swaps (`0/6–1/6`). Says **nothing** about trained RNNs/LSTMs. |

---

## 4. Separation of Toy Simulations, Real `lambeq`, and Pretrained Encoders (Items 5–6)

Executed locally inside a temporary CPU-only venv (`/tmp/qnlp_cpu_venv`: `lambeq=0.5.0`, `torch=2.16.0+cpu`, `transformers=5.27.1`, `numpy=2.6.0`, `pandas=3.1.2`). Note: newer `lambeq 0.5.0` no longer requires the external `discopy` package. Original `qnlp/bhojpuri_qnlp_colab.ipynb` was preserved untouched; logs saved in `validation_audit/lambeq_cells_execution.txt` and `validation_audit/pretrained_encoder_results.json`.

### Track A — Toy Simulation (`qnlp/classical_and_sim_check.py`)
Already documented above: oracle-fed 4-qubit statevector with `SWAP · SWAP = I` (`6/6 Robust` at 512 shots). Do **not** mix with real `lambeq` results.

### Track B — Actual `lambeq 0.5.0` Execution (Notebook Cells 6 & 7)
- **What succeeded:**
  - `BHO-DAT` diagrams (`R`, `V3`, `C`) built with `lambeq.backend.grammar` (`Ty`, `Word`, `Cup`, `Swap`, `Diagram`); verified `diag_R.cod == s`.
  - Compiled with `IQPAnsatz({N:1, O:1, P:1, S:1, K1:1, K4:1, K6:1}, n_layers=1, n_single_qubit_params=3)` → **13 free symbols** on `R`.
  - Evaluated exact statevectors and finite-shot compute–uncompute SNR (`512`, `1024`, `4096` shots × `20` reps):

| Seed | `F(R, V3)` | `F(R, C)` | 512 shots (`D/SE`, class, reps) | 1024 shots (`D/SE`, class, reps) | 4096 shots (`D/SE`, class, reps) |
| ---: | ---: | ---: | --- | --- | --- |
| 42 | `1.0` | `0.792939` | `11.56`, Robust, `20/20` | `16.35`, Robust, `20/20` | `32.70`, Robust, `20/20` |
| 43 | `1.0` | `0.602515` | `18.38`, Robust, `20/20` | `25.99`, Robust, `20/20` | `51.98`, Robust, `20/20` |
| 44 | `1.0` | `0.999806` | `0.31`, **Not res.**, `1/20` | `0.45`, **Not res.**, `4/20` | `0.89`, **Not res.**, `8/20` |
| 45 | `1.0` | `0.999998` | `0.03`, **Not res.**, `0/20` | `0.05`, **Not res.**, `0/20` | `0.09`, **Not res.**, `0/20` |
| 46 | `1.0` | `0.994939` | `1.61`, Marginal, `20/20` | `2.28`, Marginal, `20/20` | `4.56`, Robust, `20/20` |
| 47 | `1.0` | `0.635389` | `17.14`, Robust, `20/20` | `24.24`, Robust, `20/20` | `48.48`, Robust, `20/20` |

- **What is missing or buggy in the notebook:**
  1. Despite Cell 6's Markdown description promising `HI-DAT` and `BHO-DUAL-KE` diagrams, Cell 6 **only** constructs `BHO-DAT` (`R`, `V3`, `C`) — `V1` and `V2` are also absent.
  2. `diag_R`, `diag_V3`, `diag_C` are still hand-constructed Python functions using `Swap` (symmetric monoidal identity), not automatically parsed from raw Bhojpuri text.
  3. Cell 4 uses non-deterministic `hash(...)`.
  4. Cell 5 reloads Hugging Face models inside the inner loop (`2 × 2 × 4 = 16` loads instead of `2`).
  5. Cell 8 failed with `NameError: name 'df_enc' is not defined` only because our audit runner deferred Cell 5 to a separate script; in linear Colab execution Cell 8 will run after Cell 5.
  6. Note: `lambeq` `0.5.0` gave `F(R, V3) = 1.0` because `V3` applies `Swap` gates inside a symmetric monoidal functor (`FHilb`/`Qubits`), which again guarantees scrambling invariance **by construction**. Un-trained circuit evaluation measures *shot-noise detection cost*, **not** learned linguistic generalization.

### Track C — Pretrained Multilingual Encoders (`google/muril-base-cased`, `xlm-roberta-base`)
Run with each model loaded once (same `FAMILIES` and `score_cell` from the notebook, **`n = 1` lexical group per family**, raw frozen last-layer representations):

| Encoder | Pooling | Family | Pass (`ROLE_GT_ALL_INV`) | `d(R, C)` | `max d(R, V_i)` | `RSS` |
| --- | --- | --- | :---: | ---: | ---: | ---: |
| `google/muril-base-cased` | `mean` | `HI-DAT` | `False` | `0.000086` | `0.000613` | `-0.000324` |
| `google/muril-base-cased` | `mean` | `BHO-DAT` | `False` | `0.000158` | `0.001311` | `-0.000734` |
| `google/muril-base-cased` | `mean` | `BHO-DUAL-KE` | `False` | `0.000145` | `0.000824` | `-0.000391` |
| `google/muril-base-cased` | `mean` | `BHO-BARE-ANIM` | `False` | `0.000152` | `0.000243` | `-0.000064` |
| `google/muril-base-cased` | `cls` | `HI-DAT` | `False` | `0.000010` | `0.000095` | `-0.000050` |
| `google/muril-base-cased` | `cls` | `BHO-DAT` | `False` | `0.000023` | `0.000219` | `-0.000122` |
| `google/muril-base-cased` | `cls` | `BHO-DUAL-KE` | `False` | `0.000049` | `0.000222` | `-0.000092` |
| `google/muril-base-cased` | `cls` | `BHO-BARE-ANIM` | `False` | `0.000022` | `0.000028` | `-0.000004` |
| `xlm-roberta-base` | `mean` | `HI-DAT` | `False` | `0.000024` | `0.000300` | `-0.000176` |
| `xlm-roberta-base` | `mean` | `BHO-DAT` | `False` | `0.000058` | `0.000225` | `-0.000129` |
| `xlm-roberta-base` | `mean` | `BHO-DUAL-KE` | `False` | `0.000182` | `0.000359` | `-0.000103` |
| `xlm-roberta-base` | `mean` | `BHO-BARE-ANIM` | **`True`** | `0.000222` | `0.000126` | `+0.000119` |
| `xlm-roberta-base` | `cls` | `HI-DAT` | `False` | `0.000005` | `0.000069` | `-0.000039` |
| `xlm-roberta-base` | `cls` | `BHO-DAT` | `False` | `0.000015` | `0.000131` | `-0.000071` |
| `xlm-roberta-base` | `cls` | `BHO-DUAL-KE` | `False` | `0.000108` | `0.000120` | `+0.000012` |
| `xlm-roberta-base` | `cls` | `BHO-BARE-ANIM` | **`True`** | `0.000047` | `0.000040` | `+0.000010` |

**Interpretation (strictly cautious):**
- All cosine distances are tiny (`10⁻⁵–10⁻³`) — classic **anisotropy** in raw frozen MLM embeddings.
- Both encoders fail on Hindi `HI-DAT` as well as Bhojpuri `BHO-DAT`/`BHO-DUAL-KE` because moving tokens shifts contextual/position embeddings more than swapping `ने`/`को` or `के`.
- `xlm-roberta-base` passing `BHO-BARE-ANIM` is **not** proof of Bhojpuri syntactic competence: `n = 1`, `C` swaps the two *leading proper names* whereas `V1–V3` shift only the adverb `कल`.
- **Conclusion:** Raw MLM cosine distance is a **poor** proxy for role comprehension; supervised/cloze/QA/attention-or-linear probes across many lexical groups are required before claiming anything about MuRIL or XLM-RoBERTa on Bhojpuri.

---

## 5. Audit of the 190 Annotation Rows & Corpus Representativeness (Items 7–8)

### Provenance Split (Correcting `README.md` Imprecision)
- By `section`: **142** `part1_corpus_sentences` + **48** `part2_minimal_pairs` = 190.
- By `source_type`: **145** `iitbhu_corpus` (**142** Part 1 + **3** verbatim Part 2 seeds verified in IIT-BHU: `MP-01a` → doc 4 line 29275, `MP-09a` → doc 1 line 1619, `MP-11a` → doc 1 line 998) + **45** `minimal_pair_proposed` (constructed minimal-pair variants).
- **Part 1 corpus check:** `0` `ने`, `0` `को`, `0` `की`; `16` `का` (mixed interrogative *"what"* / oblique-genitive), `12` `क` (short genitive), `13` questions (`?`), `4–12` content tokens.
- **Why `doc_18` had 0 rows:** Verified directly that **all 489/489 sentences in `doc_18` are verbatim duplicates of `doc_1–17`**, explaining 489 of IIT-BHU's 1,427 duplicate sentences.
- **Corpus audit caveat (`BHLTR`):** Inspecting 8 `BHLTR` `को` sentences where `hindi_cue=False` (`97/103` `को` lines lacked `HINDI_DIAG` words) revealed severe Hindi/MT interference (`मेरे बच्चे को बर्बाद करेवाला`, `अपने प्रस्न को दोहराए`, garbled translations). Thus `HINDI_DIAG` **underestimates** Hindi contamination in `BHLTR`. Also, in IIT-BHU, all `7` `ने` tokens (not just 5 PSPs) are accounted for: 6 verbatim Hindi (`5` PSP + `1` RP at doc 16 L184386) + 1 zodiac syllable list (`doc 5 L45866`); the lone `न:PSP` (`doc 10 L97908`) is split tokenization of `जकड़न`.

### Manual Row-by-Row Precision Audit of Part 1 (All 142 Rows)

| Category | `n` | Clean Target Examples | Est. On-Target | Main False-Positive Sources (Actual IDs) |
| --- | ---: | --- | ---: | --- |
| `ditrans_recip` | 8 | `BHO-007` (clear `के` ditrans); borderline 3-arg `BHO-002`, `BHO-003` | **1/8** strict (3/8 loose) | Passives & naming (`BHO-001` बदल दिहल जाव, `BHO-004` आर्डर दिहल गइल बा, `BHO-005` राजा कहल जाँय, `BHO-006` कहल जाई, `BHO-008` दिहल गइल बा) |
| `ke_obj_trans` | 32 | Active/passive DOM: `BHO-009, 010, 012, 015, 022, 029, 031, 032, 034, 036, 039` (+3 ditrans/caus: `017, 021, 038`; +6 experiencer/dative: `013, 016, 026, 027, 030, 033`) | **11/32** DOM (20/32 non-gen `के`) | Copulas/origins/genitives/fragments/typos (`BHO-018, 019, 023, 024, 025, 028` [astrology/typo `जोगबा`], `035, 037, 040`; OCR/typos `बोलार्इं` in `010`) |
| `perf_trans_no_ne` | 24 | `BHO-041–049, 051–056, 058, 060–064` | **~21/24 (88%)** | Pro-drop/missing obj (`BHO-050`, `057`), participial/elliptical (`BHO-059`); occasional Hindi loans (`कोशिष`, `पास`, `बरबाद`) |
| `ke_poss` | 30 | `BHO-065–070, 072–073, 076–086, 088–094` | **~25/30 (83%)** | Non-possessives: `BHO-071` (dative poss.), `BHO-074` (conjunctive participle `बनठन के`), `BHO-075` (temporal/typo), `BHO-087` (scrambled DOM object!). Also ~17 sit in copular/intransitive clauses; `BHO-065, 090` are horoscope lines (`जोग`/`योग`). |
| `bare_obj_trans` | 28 | `BHO-095, 099, 101, 110` (pro-drop?), `117, 120` (LV), `121` | **~6–7/28 (21–25%)** | **Heuristic bug:** only checked `COPULAR_OR_INTRANS` on first verb token. Missed compound intransitives (`हो गइल`, `बन गइल`, `चल गइले`, `मानल जात रहलन`), `ह`/`हऊ`, `चाहीं`, `लागे` (`BHO-096–098, 100, 102–109, 111–116, 118–119, 122`). |
| `non_sov_or_front` | 20 | `BHO-124` (postverbal `केहू से`), `128`, `132` (extrap. `पंजाब के`), `135`, `137`, `138` (poetic VOS!) | **~5–6/20 (25–30%)** | IIT-BHU chunker mis-tags postverbal adverbs (`अब`, `एहीजा`, `थोरे`), vocatives (`सरकार`, `मेठ जी`, `बछिया`, `इयवा`), plural clitics (`लो`, `लोग`), verbless lines (`136, 140`), and `VGNF` (`खाए` in `134`) as `NP`/`VGF`. |

**Overall Part 1 audit:** Only **~70–79 / 142 (~49–56%)** are clean instances of their *exact* named subcategory (though many off-target rows remain valid Bhojpuri clauses illustrating `के` multifunctionality or copular syntax). Future mining must use dependency/finite-verb filtering + manual triage — **not** chunk-only heuristics.

---

## 6. Review of `scripts/compute_iaa.py` (Item 9)

Issues identified in the current script (preserved untouched):
1. **Inappropriate metric on free-text spans (lines 25–34):** `agent_who_does_action`, `patient_what_is_affected`, and `recipient_or_beneficiary` are listed in `CATEGORICAL_COLS` and scored with **Cohen's κ**. Free-text spans have an unbounded label space and partial-boundary differences (e.g., `"कुशल के बाबूजी"` vs. `"बाबूजी"`). **Fix needed:** compute **exact-span agreement**, **normalized token-overlap span F1** (macro & micro), and **head-token agreement** — NOT Cohen's κ.
2. **`na`-inflation bug on `same_core_meaning_as_pair_a`:** When evaluated on `ALL` (`n=190`), 142 Part 1 rows + 12 Part 2 `a`-items = **154 `na` rows (81%!)** inflate observed agreement and κ massively. **Fix needed:** restrict `same_core_meaning_as_pair_a` strictly to Part 2 non-`a` rows (`n = 36`).
3. **Appropriate metrics to keep:**
   - **Unweighted Cohen's κ** (+ observed `P_o` + Brennan-Prediger/PABAK + 95% bootstrap CI): `is_hindi_influenced_yes_no_unsure`, `ke_function`, `word_order_label`, `same_core_meaning_as_pair_a` (Part 2 `b/c/d` only!), `annotator_confidence`.
   - **Quadratic (and linear) weighted Cohen's κ** + MAE + within-±1: `is_natural_bhojpuri_1to5` (ordinal).
4. **Missing dialect-stratified reporting (Item 15):** No annotator dialect metadata column or per-dialect breakdown exists yet.
5. **Minor edge case:** `annotator_1_sheet.csv` / `annotator_2_sheet.csv` allow `ke_function = multiple` as a single flat label, hiding whether both annotators identified the *same* two functions of `के` (`के1=poss; के2=dom`). Score multi-label `ke` sets via Jaccard/micro-F1 once structured.

---

## 7. Blinding & Shuffling Audit of Annotator Sheets (Item 11 — URGENT)

**Do NOT distribute `data/annotator_1_sheet.csv` or `data/annotator_2_sheet.csv` in their current form.** Four blinding leaks were verified directly:
1. **`source_type` column** exposes `iitbhu_corpus` vs. `minimal_pair_proposed`.
2. **`task_prompt` column** literally states condition labels — verified examples:
   - `MP-01d`: `Minimal pair MP-01 (hindi_ne_probe)...`
   - `MP-06a`: `Minimal pair MP-06 (possessive_frame)...`
   - `MP-09c`: `Minimal pair MP-09 (split_ke_ungramm)...`
   - `MP-12d`: `Minimal pair MP-12 (agr_mismatch_ctrl)...`
3. **`source_location` column** exposes seed sentences and test goals verbatim (e.g., `MP-06`: `"Tests syncretism of 'के' (possessive vs. recipient/object) directly"`; `MP-12`: `"Tests verbal person/number/honorificity marking as role cue when 'ने' is absent"`).
4. **IDs and ordering leak structure:** `sentence_id` groups Part 1 sequentially by mined category (`BHO-001–008` = `ditrans_recip`, `009–040` = `ke_obj_trans`, etc.), and **Part 2 is unshuffled** (`a, b, c, d` always in fixed order: original → scrambled → role-reversed → probe).

**Required fix before ANY human annotation:** Strip `source_type`, `source_location`, `condition`, and hypothesis-bearing `task_prompt`; replace `sentence_id`/`pair_id` with opaque random IDs (`ITEM-001..ITEM-190`) mapped via a private key kept *outside* the annotator packet; **shuffle all 190 rows jointly** (or present paired comparison judgments in a separate second pass *after* blind single-sentence naturalness + role labeling!).

---

## 8. Formal-Grammar Engine Review (Item 14)

File: `grammar/pregroup_engine.py` (lines 374–408)
- **Critical finding:** `_assign_clause_with_precyclic` does **NOT** implement genuine Casadio & Sadrzadeh (2011/2014) or Debnath & Shrivastava (2019) type-level precyclic rewrite rules (`p^r q ⊢ q p^l` via double adjoints `(ll)`/`(rr)` with constituent-type restrictions). Instead, line 378 runs **`for perm in permutations(all_args):`** (accepting *every* permutation of locked argument blocks that passes `_slot_accepts`) and then retroactively names bubble-sort swaps `"RR"`/`"LL"` by index parity (`cur_pos % 2 == 1`).
- **Consequence:** Today's engine is a **slot-matching constituent-locked permutation checker**, *not* a formal precyclic pregroup prover. It must either (a) be rewritten to execute real `(ll)`/`(rr)` double-adjoint type rewrites and block ungrammatical orders via formal restrictions (as in Debnath & Shrivastava 2019), or (b) be renamed honestly and stop calling its Stage-2 traces "precyclic derivations."
- **Additional formal gaps to bring to the mentor:**
  - `bho_poly_ke` was tested only on `35` hand-picked toy sentences (`n=28` BHO, `n=7` HI), **zero** unseen held-out corpus sentences (Item 13).
  - Case syncretism + null subjects + honorific plural clitics (`लोग`/`सभ`/`सन`/`सऽ`) + compound/light verbs + classifiers (`गो`, `ठो`) + fused determiners/emphatics are unmodeled.
  - `MP-01a` (`डंटनी`) and `MP-12c` (`देखनीं`) verb-agreement features (`phi="3h"` vs. `"2hon"`) were assigned **without** dialect verification from native Bhojpuri speakers.

---

## 9. Related Work Beyond Hindi (Item 16)

Literature identified for grounding the revised theory (note: beyond Debnath & Shrivastava 2019/2023 and Naik et al. 2026 `arXiv:2612.30698v2`):
- **Pregroups for SOV / DOM / clitic / freer-order languages:**
  - **Persian (SOV + DOM `-rā` + clitics):** Sadrzadeh (2007/2008), *Pregroup analysis of Persian sentences* (`PersPreGroup.pdf`), plus cyclic pregroup treatment of Persian `man Nadia-ra didam` / clitic reordering in Casadio & Sadrzadeh (2011, `CEUR Vol-810`). Directly relevant analog because Persian has SOV order + a specific-object marker `-rā` without ergative subjects!
  - **Sanskrit (free order + case):** Casadio & Sadrzadeh (2014), *Word Order Alternation in Sanskrit via Precyclicity in Pregroup Grammars* (LNCS 8464) — the formal source of precyclicity `(ll)`/`(rr)`.
  - **Hungarian (focus reordering):** Sadrzadeh (2011) cyclic pregroups for focus-driven scrambling.
  - **Polish (rich case + freer order + partial orders):** Kislak-Malinowska (2008) / extended pregroup grammars (`n ≤ o` partial orders for nominative/accusative syncretism — directly analogous to bare/syncretic Bhojpuri NPs!).
  - **Japanese (SOV + case particles):** Cardinal (2002); *An algebraic approach to translating Japanese* (`arXiv:2303.05834`).
  - **Arabic (word-order discrimination in QNLP):** Bargelli & Lambek (2001b); Mohammed (2026, `arXiv:2607.14100`).
  - **Turkish:** Cited in Béchet & Foret (2010, TALN pregroup toolbox) for SOV agglutinative case.
- **Indo-Aryan DOM, ergativity, & Bhojpuri morphosyntax:**
  - **de Hoop & Narasimhan (2005)** / **LangSci Press *The rise of differential object marking in Hindi and related languages*** (DOM flagging/animacy/specificity and ergative-object interaction).
  - **Braj alignment variation** (*Braj in the Ergativity Hierarchy*, FASAL / `ojs.ub.uni-konstanz.de`) — shows Western vs. Eastern Indo-Aryan dialects vary internally in ergative marking by person/number/predicate!
  - **Bhojpuri pluralization, honorifics & non-ergativity:** Ojha et al. (2020/2021, *Linguistic Resources for Bhojpuri, Magahi and Maithili*, `arXiv:2004.13945v2` — non-ergativity, fused emphatics, classifiers `गो`/`ठो`); *Honorific Expansion and the Loss of Number Agreement in Bhojpuri* (2026, Saran dialect — analyzes `NP + Plural(log/sabh) + ke` ordering!).
- **Missing check:** Still search specifically for **CCG/HPSG/LFG/TAG formal grammars of Nepali, Marathi, Punjabi, Urdu, Georgian, or Basque** (split-ergative + DOM comparison) and verify whether *any* prior paper formalizes `ke`-style GEN/DAT/DOM syncretism in pregroups or Lambek calculus.

---

## 10. Structured Synthesis

### What Works
- Full **byte-for-byte reproducibility** across all stdlib scripts (`sha256sum` match).
- **`10/10` grammar regression tests pass** and **`lambeq 0.5.0`** installs and compiles `BHO-DAT` IQP circuits cleanly on CPU (`cod = s`, 13 symbols).
- **Corpus evidence for non-ergativity** across three independent corpora (`UD_Bhojpuri-BHTB`, `IIT-BHU v1.3`, `BHLTR`), accounting for every `ने` token in BHTB and IIT-BHU.
- **Pretrained encoder execution works locally** (`google/muril-base-cased`, `xlm-roberta-base`).
- **Clear negative result against surface marker-bags:** Under gold chunking, `Bag-bind` drops to `0/6` on `BHO-DUAL-KE` and `BHO-BARE-ANIM`.

### What Fails
- **Annotator sheets fail blinding** (4 active leaks — cannot be deployed as-is).
- **Part 1 mining fails high precision** in `ditrans_recip`, `bare_obj_trans`, and `non_sov_or_front` (~49–56% overall subcategory precision).
- **`compute_iaa.py` fails statistical appropriateness** (Cohen's κ on free-text spans; `na`-inflation on `same_core_meaning_as_pair_a`).
- **Custom quantum simulator fails non-tautological validity** (oracle roles + `SWAP · SWAP⁻¹ = I` + `CZ`/verb cancellation making `HI-DAT == BHO-DAT`).
- **`pregroup_engine.py` fails to implement true precyclic rewrites** (uses `permutations()` + post-hoc swap labels).
- **Raw MLM cosine distances fail to separate role reversal from scrambling** (`google/muril-base-cased`: `0/8`; `xlm-roberta-base`: `2/8`, anisotropy at `10⁻⁵–10⁻³`).
- **Colab notebook Cell 4 fails cross-process determinism** (`hash()` randomization) and Cell 6 omits `HI-DAT` and `BHO-DUAL-KE`.

### What Is Genuinely Demonstrated
1. Across the *written/literary/translated* registers audited (`UD_Bhojpuri-BHTB`, `IIT-BHU v1.3`, `BHLTR`), native past-transitive Bhojpuri clauses overwhelmingly omit `ने`, and the few `ने`/`को` tokens in BHTB and IIT-BHU are Hindi code-switching/quotations/noise.
2. `के` multifunctionality occurs consistently across all 18 IIT-BHU documents and in UD_Bhojpuri-BHTB (not a single-document fluke).
3. `UD_Bhojpuri-BHTB` raw non-SOV counts are largely noisy (`7/8` inspected are annotation/clause-structure artifacts), and `Case=Erg` tags (`4` unique) are artifacts.
4. `IIT-BHU` contains `1,427` duplicate sentences including **100% of `doc_18`**.
5. Any surface bag model that binds noun tokens to identical `के` tokens (`Bag-bind`) *cannot* distinguish `राम के भाई सोहन के किताब` from `सोहन के भाई राम के किताब`.
6. Un-trained `lambeq 0.5.0` `IQPAnsatz` circuits suffer severe seed-dependent shot-noise fragility (`2/6` seeds unresolved at 4,096 shots).

### What Is Only a Hypothesis (Not Yet Proven)
1. Whether *all* spoken Bhojpuri dialects uniformly reject `ने`/`को` (vs. marginal acceptance in Purvanchal/urban Hindi-contact speech).
2. Whether native speakers actually accept our 45 constructed minimal pairs (`MP-01b..MP-12d`), especially `डंटनी` (`MP-01`), `देखनीं` (`MP-12`), `राम के भाई सोहन के किताब देलस` (`MP-06c/d`), and postverbal scrambles (`MP-08d`, `MP-09d`, `MP-11d`).
3. Whether genuine `के`-bracketing ambiguities (`BHO-12`, `BHO-13`) are truly ambiguous in spoken prosody/pragmatics or resolved by word order/information structure.
4. Whether a **real** precyclic pregroup grammar (without `permutations()`) accurately separates licensed vs. unlicensed Bhojpuri scrambling on **unseen** sentences.
5. Whether **fine-tuned / probed** MuRIL, IndicBERT, or XLM-R genuinely fail on Bhojpuri role reversal vs. scrambling (raw frozen cosine distance does *not* settle this).

### What Needs Human Validation
- **Two+ native Bhojpuri speakers from ≥2 dialect areas (Item 15)** — e.g., **Southern/Saran** (Bhojpur/Saran/Siwan, Bihar) vs. **Western/Purvanchal** (Varanasi/Azamgarh/Ghazipur/Ballia, UP) or **Northern** (Gorakhpur/Champaran) / **Nepal Terai** — recording dialect metadata and reporting agreement **overall and by dialect** (if sample size allows).
- **Pilot first (Item 12):** Test **20–30 blinded items** (balanced across transitive, ditransitive, dual-`के`, bare animate, Hindi probes, and postverbal clauses) with both annotators, inspect confusions, revise `ANNOTATION_GUIDE.md`, and lock the guide *before* annotating the full set.
- **Formal-grammar mentor review:** Audit exact Bhojpuri lexical types, `(ll)`/`(rr)` restriction rules, `GEN`/`DOM`/`DAT`/`EXP`/`CP` separation, and plural-classifier (`लोग`/`सभ`) placement.

---

## 11. Precise Next Experiments Required (Ordered Gate Plan)

1. **Gate 1 — Re-blind, Clean & Pilot (Items 11–12, 15):**
   - Generate clean fully blinded sheets (opaque random IDs, zero `source_type`/`condition`/`source_location`/hypothesis text, shuffled order; separate pass for paired equivalence judgments).
   - Replace low-precision Part 1 false positives (`bare_obj_trans`, `ditrans_recip`, `non_sov_or_front`) after a manual triage pass (keeping the original 190-row CSV archived for transparency).
   - Run a **20–30 item pilot** across ≥2 dialect areas, finalize `ANNOTATION_GUIDE.md`, then collect full independent annotations.
2. **Gate 2 — Fix IAA Script (Item 9):**
   - Report **Cohen's κ** (+ BP/PABAK + bootstrap CIs) on closed categorical fields only (restricting `same_core_meaning_as_pair_a` to Part 2 `b/c/d`!); **weighted κ** (quadratic + linear) + MAE on `1–5` naturalness; **exact-span match, token-overlap span F1, and head match** on `agent`/`patient`/`recipient`; multi-label Jaccard/F1 for `multiple` `ke_function`. Stratify by dialect where `n` permits.
3. **Gate 3 — Rewrite Real Precyclic Engine & Freeze/Test Unseen (Items 13–14):**
   - Replace `permutations(all_args)` with true double-adjoint `(ll)`/`(rr)` type rewrites under explicit Debnath & Shrivastava (2019) restriction mechanisms (or explicitly adopt CCG/Lambek calculus with documented comparison!).
   - **Freeze** the grammar on a dev split (e.g., first 50% of adjudicated sentences) and measure coverage, precision on *ungrammatical* controls, and ambiguity count on an **unseen held-out test split** (remaining 50% + newly sampled IIT-BHU / BHTB sentences).
4. **Gate 4 — Non-Oracle Classical, Encoder & `lambeq` Experiments:**
   - Replace `hash()` with deterministic seeding in Colab Cell 4; fix Cell 5 redundant model loading; add `HI-DAT` and `BHO-DUAL-KE` diagrams to Cell 6.
   - Build a **non-oracle parser/tagger pipeline** (or explicitly separate oracle vs. predicted-parse tracks) for `lambeq` and `Case-aware`.
   - Test **many lexical groups** (≥20–50 validated minimal-pair sets, *not* `n = 1`) using **proper probes** on `MuRIL`, `IndicBERTv2`, `XLM-R` (e.g., cloze/masked-LM role preference, linear role-labeling probe, or fine-tuned classifier — **not** raw anisotropic cosine distance alone), **plus** a **trained** BiLSTM/GRU baseline.
   - Compare **real `lambeq` circuits** (`IQPAnsatz`, trained on a binary/role task + exact statevector + bitstring-sampled shot noise on both `R–V_i` and `R–C`) against matched classical tensor/neural twins with parameter counts reported honestly.
   - *Only after Gates 1–4 pass:* draft findings & consider cross-dialectal/cross-lingual comparison (do not expand to Magahi/Maithili yet).
