# Does a Hindi Kāraka Grammar Hold for Bhojpuri Word Scrambling and Role Reversal?

A reproducible empirical study building on **Debnath & Shrivastava (2019, 2023)** and **Naik, Krishnan, Bhatia & Babu (2026, [arXiv:2612.30698v2](https://arxiv.org/html/2612.30698v2))**.

---

## Repository Structure

```
bhojpuri-karaka-pregroup/
├── README.md
├── LICENSE_NOTES.md
├── data/
│   ├── corpus_artifact_audit.md       # Honest audit: native grammar vs. corpus/annotation artifacts
│   ├── corpus_artifact_audit.json
│   ├── annotation_sheet_master.csv    # 190 rows: 142 real IIT-BHU + 48 minimal-pair rows
│   ├── annotator_1_sheet.csv          # Blind independent sheet (Part 1 shuffled, seed 42)
│   ├── annotator_2_sheet.csv          # Blind independent sheet (Part 1 shuffled, seed 99)
│   └── ANNOTATION_GUIDE.md            # Neutral native-speaker instructions & adjudication protocol
├── scripts/
│   ├── audit_corpus_artifacts.py      # Reproduces corpus_artifact_audit.{md,json}
│   ├── mine_candidates.py             # Reproduces annotation CSVs (0 duplicates, ISO-15919 translit)
│   └── compute_iaa.py                 # Cohen's κ, QWK (1–5), BP/PABAK, disagreements export (--self-test)
├── grammar/
│   ├── pregroup_engine.py             # Two-stage pregroup checker (Hindi κ_i vs. Bhojpuri mono/poly-के)
│   ├── test_pregroup_grammars.py      # 10 unittest regression checks (passing)
│   ├── evaluate_grammars.py           # Side-by-side suite evaluator (35 sentences)
│   ├── comparison_report.md           # Derivability & ambiguity table
│   └── comparison_results.json
└── qnlp/
    ├── classical_and_sim_check.py     # Pure-Python classical baselines + 4-qubit statevector sim
    ├── sim_results.md                 # Verified local simulation results
    ├── sim_results.json
    └── bhojpuri_qnlp_colab.ipynb      # Google Colab notebook: lambeq + MuRIL + XLM-R + baselines
```

Source corpora live in `/home/antigravity/bhojpuri_public_data/` (see [LICENSE_NOTES.md](LICENSE_NOTES.md)).

---

## Key Empirical Findings (Pre-Annotation Stage — Pending Native Checkers)

### 1. Corpus-Artifact Audit (`data/corpus_artifact_audit.md`)
- **Absence of ergative `ने` is NOT a lack of perfective transitives:**
  - `UD_Bhojpuri-BHTB` (268 unique / 357 raw): **27** past-transitive Bhojpuri verbs without `ने`, **0** with `ने`.
  - `IIT-BHU v1.3` (7,804 sents, 1,427 dups): **439** without `ने`, **1** with `ने` (long mixed essay with verbatim Hindi quote).
  - `BHLTR` train (28,999 pairs): **960** without `ने`, **7** with `ने`; `ने` sentences show **24.3%** Hindi-only cues vs. **2.6%** baseline (~9.3× enrichment).
- **Every `ने` PSP in BHTB (1/1) and IIT-BHU (5/5) is Hindi code-switching/quotation**, and **`Case=Erg` in BHTB (4 unique hits) is 100% annotation artifact** (`ओतने`, `माने`, `हम`, `आपने`).
- **`को` enrichment in IIT-BHU:** 21 PSP tokens; **47.6%** occur in Hindi-cue sentences vs. **13.8%** baseline.
- **`का` false-positive trap:** IIT-BHU tags `का` as `WQ` ("what") 182× (vs. 1,032 `PSP`), and 882 BHLTR `का` sentences align to English `"what"`.
- **`के` multifunctionality is genuine across all 18 IIT-BHU docs** (329–448 `के` PSPs in standard ~5.6k-token docs) and confirmed in BHTB (`nmod`: 274, `nsubj`: 21, `obl`: 8, `iobj`: 4, `obj`: 1, deduped).
- **Word-order warning:** Inspecting all 8 raw non-SOV clauses in deduped BHTB reveals **most are UD parser/annotation errors, copular clauses, or embedded clauses** — only `f2-59` is a clear dative-experiencer inversion (`पढाई हमनी के अतना भावल...`). Do not rely on raw UD non-SOV counts without manual review!

### 2. Pregroup Comparison (`grammar/comparison_report.md`)
- **Hindi `κ_i` (Debnath & Shrivastava 2019):** `7/7` on Hindi, **`3/28`** on Bhojpuri (`0` valid native Bhojpuri sentences pass; falsely accepts Hindi `ने`/`को` probes!).
- **Bhojpuri mono-`के`:** `20/28` (`9` ambiguous; fails dual-`के` `कुशल के बाबूजी सरिता के डंटनी`, experiencer `के`, postverbal orders).
- **Bhojpuri poly-`के` (no animacy):** `25/28`, **`12` ambiguous** (bare noun arguments allow *"The book gave Ram to Sita"*!).
- **Bhojpuri poly-`के` + animacy:** `25/28`, **`4` ambiguous** (cleanly exposes genuine `के`-bracketing ambiguities on `BHO-12` & `BHO-13` and zero-marked animate ambiguity on `BHO-03`!).
- **Bhojpuri poly-`के` + animacy + extraposition:** `27/28`, `4` ambiguous (only `BHO-23` remains: `पान के बाप बीड़ा थम्हवलन` parses syntactically as *"[paan's father] handed over [paan-leaf]"*, requiring semantic selection!).

### 3. Classical & Quantum-Simulated Results (`qnlp/sim_results.md`)
- On Hindi `HI-DAT` and Bhojpuri `BHO-DAT`, `Bag-bind` passes **`6/6`** (reproducing Naik et al., 2026).
- On **`BHO-DUAL-KE`** (`राम के भाई सोहन के किताब देलस`) and **`BHO-BARE-ANIM`** (`मोहन सोहन कल देखलस`), **`Bag-bind` collapses to `0/6` (RSS = 0.0)** — because both names bind to the identical `के` token (or zero marker). Unlike the Hindi benchmark, **case-marker binding alone fails in Bhojpuri**.
- Untrained 4-qubit statevector circuits inherit exact invariance/separation (`6/6` at 512–4096 shots on the 4-qubit toy register; **no quantum advantage claimed**).

---

## Reproducing Everything (Python 3.12 stdlib only!)

```bash
python3 scripts/audit_corpus_artifacts.py
python3 scripts/mine_candidates.py
python3 scripts/compute_iaa.py --self-test
python3 -m unittest grammar/test_pregroup_grammars.py
python3 grammar/evaluate_grammars.py
python3 qnlp/classical_and_sim_check.py
```

### Next Steps Requiring Human Contributors
1. **Two independent native Bhojpuri speakers:** Fill `data/annotator_1_sheet.csv` and `data/annotator_2_sheet.csv` following `data/ANNOTATION_GUIDE.md`, then run:
   ```bash
   python3 scripts/compute_iaa.py --a1 data/annotator_1_sheet.csv --a2 data/annotator_2_sheet.csv --out-dir data/iaa_results
   ```
2. **Formal-grammar mentor:** Audit the type assignments and precyclic locking rules in `grammar/pregroup_engine.py` (especially `ke:GEN`, `ke:DOM`, `ke:DAT`, `ke:EXP`, `ke:CP`, `n_nom` vs. `n_φ`, and extraposition).
3. **Google Colab run:** Upload `qnlp/bhojpuri_qnlp_colab.ipynb` to Colab (free tier) to execute `google/muril-base-cased`, `xlm-roberta-base`, and `lambeq` `IQPAnsatz` circuits (plugging in your adjudicated CSV once complete).
