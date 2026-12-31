# Public-Data-First Formalism Benchmark Specification (`FORMALISM_BENCHMARK_DATASET_SPEC_V1`)

> **Repository:** `bhojpuri-karaka-pregroup` | **Branch:** `evidence-v3` | **Baseline Commit:** `bcae1379e5e42af8516928cf05e686b3c40d61d7`
>
> **Purpose:** Pre-register a **48-item** matched benchmark specification for a future head-to-head comparison of **`MMCCG`** vs. **Displacement Calculus (`D`)**, with **`MILL1` proof nets** strictly as an argument-bijection/ambiguity audit lens and frozen **`pregroup_v2` (`66bea83`)** as a historical ablation baseline.
>
> **Strict Boundaries:**
> - **Does NOT select a winning formalism yet.**
> - **Does NOT implement either parser or run quantum experiments.**
> - **Author-only review scope (`[T4-EXT] = 0`):** Every `Author Review Status` starts as `PENDING_AUTHOR_REVIEW` — no judgements are fabricated.
> - **Zero `CC BY-NC-SA 4.0` bulk redistribution:** `IIT-BHU` items are referenced by exact `evidence_id`, `doc_seq`/`lines`, and structural gloss only — regenerate sentence strings locally via `scripts/download_public_data.sh && python3 evidence_v3/extract_evidence.py`. Original constructed contrasts contain zero third-party text.

---

## 1. Benchmark Composition (`48` Items — Target `30–50`)

| Source Sub-Slice | Count | License | Evidence Status | Notes |
| --- | ---: | --- | --- | --- |
| **A. `UD_Bhojpuri-BHTB`** (exact `sent_id`) | **`12`** | **`CC BY-SA 4.0`** | `[T1]` (human UD tree, noisy!) | Tracked in `evidence_v3/evidence_ud_bhtb.csv` |
| **B. `IIT-BHU v1.3`** (exact `doc_seq`/`lines`) | **`14`** | **`CC BY-NC-SA 4.0`** | `[T1]` (BIS/SSF chunks, no dep tags) | Load locally from git-ignored `evidence_v3/evidence_iitbhu.csv` |
| **C. Project-authored contrasts & negatives** | **`22`** | Original project items (`CC BY-NC-SA 4.0` compat.) | `[T2]` (*author review pending*) | Zero external text; distinct lexemes to prevent template overlap |
| **Total** | **`48`** | **Keep separated by slice!** | **`26` `[T1]` attested + `22` `[T2]` constructed** | Covers **all `P1–P9`**, positive, negative, ambiguous, discontinuous |

### Phenomenon Coverage Balance (`48` Items)
- **Attested positives & morphological edge cases (`[T1]`):** `26` (`12` UD-BHTB + `14` IIT-BHU)
- **Constructed positive / order-permutation / discontinuity probes (`[T2]`):** `13` (`6` ditransitive perms, `3` 4-arg causatives, `2` `CP` orders, `1` `O EXP V_inf Modal`, `1` `N+PL+के`)
- **Constructed ambiguity probes (`[T2]`):** `2` (dual-`के` bracketing, bare-animate `SOV`)
- **Constructed negative / boundary contrasts (`[T2]`, *author confirmation required!*):** `7` (`*N+के+PL`, `*SOV CP`, active-agent `-के` [note `GEN` coercion check!], `1sg`-vs-`3nh` agreement mismatch, Hindi `ने`/`को` contact probe, bare-oblique vs `के`-marked goal/experiencer contrast)
*(Note: several `[T1]` items such as `EV-IIT-0896`, `EV-IIT-0804`, `EV-IIT-1635`, `EV-BHTB-0072`, `EV-BHTB-0117`, `EV-BHTB-0173`, `EV-IIT-0028`, `EV-IIT-0075` simultaneously test ambiguity, fusion, discontinuity, and non-V-final order!)*

---

## 2. Anti-Leakage Split Design (`Dev = 20` / `Held-Out = 28`)

Unlike `v2` (`100%` constructed template overlap), splits are **stratified by upstream document/file and lexeme/construction family** so held-out items test genuine generalization:

- **`UD_Bhojpuri-BHTB`:** `f1` + `f2` split across `Dev` (`f1`/`f2` core subset: `5` items) vs. `Held-Out` (`f2` distinct constructions + **all `f3`**: `7` items).
- **`IIT-BHU v1.3`:** `Dev` uses **`doc_seq=1..6`** (`7` items); `Held-Out` uses **`doc_seq=7..17`** (`7` items) — **strictly document-disjoint!**
- **Constructed (`22`):** `Dev` (`8` items) vs. `Held-Out` (`14` items) — **disjoint lexemes** and held-out syntactic families (e.g., `SOIV`, `OSIV`, `COISV`, `OCISV`, `CP O S V`, `O EXP V_inf Modal`, `*SOV CP`, `*N+के+PL` sit in **`Held-Out`** so grammar tuning on `Dev` cannot memorize them!).

*(Freeze this exact split BEFORE implementing either `MMCCG` or `D`!)*

---

## 3. Complete `48`-Item Benchmark Specification

### Slice A — `UD_Bhojpuri-BHTB` (`12` items, `CC BY-SA 4.0`, `[T1]`)

| Bench ID | Source ID (`sent_id`) | Split | `P` | Class | Construction / Diagnostic Pattern | Discriminates | Pre-Review Status |
| --- | --- | :---: | :---: | --- | --- | --- | --- |
| `BM-01` | `EV-BHTB-0199` (`f2-98`) | Held-Out | `P1` | Attested contrast | Intra-sentence bare `हमरा` vs. `केहूँ के` psych (`लागे`/`लागी`) | Case-typed `NP_{exp}` vs. `NP_{exp,ke}` | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-02` | `EV-BHTB-0161` (`f2-59`) | Dev | `P1,P3` | Attested OSV | `OSV` experiencer `पढाई हमनी के अतना भावल` | `>T+>B_×` vs. `D` lift; `अतना` lock | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-03` | `EV-BHTB-0211` (`f2-110`) | Held-Out | `P1,P4` | Attested psych+PL | `ओहु लोग के मालूम बा` + `कि`-clause (`SVO` artifact!) | `N+PL+के` lock + `कि`-complement | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-04` | `EV-BHTB-0257` (`f3-59`) | Held-Out | `P1` | Attested psych | `हमनी के अतना विश्वास हो गइल रहे` (`f3` unseen doc!) | LVC `विश्वास हो` + experiencer | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-05` | `EV-BHTB-0173` (`f2-72`) | Dev | `P1,P8,P9` | Discontinuous/fused | `बुद्धिजीवी लोग के ... जाके ... खोलेके चाहीं` (`PL`+`CP`+fused `INF`) | Upstream segmentation + `VP_inf` modal | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-06` | `EV-BHTB-0233` (`f2-132`) | Held-Out | `P8` | Attested modal | `चौकन्ना रहे के पड़त रहुवे` (obligative `रहे के पड़त`) | `के:INF` + oblique modal frame | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-07` | `EV-BHTB-0182` (`f2-81`) | Held-Out | `P3,P8` | Attested `SIOV` | `हमरा खयाल से हमनी सभ लेखकन के ... रहेके चाहीं` | `N+PL+के` + fused `रहेके` modal | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-08` | `EV-BHTB-0117` (`f2-15`) | Dev | `P3,P5` | Non-V-final `VSO` | Copular `VSO` + nested `GEN` (`दोसर विशेषता बा लेखक के ...`) | **Breaks `MMCCG` & `D` w/o `E1`/forward `/`** | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-09` | `EV-BHTB-0136` (`f2-34`) | Dev | `P1,P9` | Fused ditransitive | `ओकराके तीन बोतल खूनो दिहले` (pro-drop `S` + fused `ओकराके`) | Tokenizer + pro-drop + classifier | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-10` | `EV-BHTB-0077` (`f1-77`) | Dev | `P2` | Attested `DOM` | `हम ओह चीफ के डपटनी कि ...` (clean human `DOM` + `कि`) | `DOM` typing + finite `कि`-clause | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-11` | `EV-BHTB-0072` (`f1-72`) | Held-Out | `P9` | Emphatic `-ए` trap | `ओकरा मालिके के इन्टरव्यू ...` (false-positive fused `*के`!) | Morphological boundary vs. emphatic `-ए` | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-12` | `EV-BHTB-0265` (`f3-99`) | Held-Out | `P4,P6` | Postverbal clitic | `जवन घर-घर में लइका-लइकी सुनतारे सन` (`f3` unseen doc!) | Postverbal `सन` (`NUM` tagger error!) | `[T1]` / `PENDING_AUTHOR_REVIEW` |

### Slice B — `IIT-BHU v1.3` (`14` items, `CC BY-NC-SA 4.0`, `[T1]` — *no verbatim text; load locally by ID*)

| Bench ID | Source ID (`doc_seq` / `lines`) | Split | `P` | Class | Structural Gloss (Non-Redistributive) | Discriminates | Pre-Review Status |
| --- | --- | :---: | :---: | --- | --- | --- | --- |
| `BM-13` | `EV-IIT-0878` (`doc_seq=4`, `29326-29349`) | Dev | `P1,P6` | Attested ditrans | Active ditransitive; `1SG` `के`-marked goal + `सुनवनी` | Contrasts w/ `BM-01` bare `हमरा` (Verma 1990!) | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-14` | `EV-IIT-0028` (`doc_seq=1`, `998-1016`) | Dev | `P8` | Object sharing | Repeated `o,o` + `CP` object sharing + postverbal `सऽ` | **Breaks pure linear `MMCCG` & `D` + `v2` Bug #1!** | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-15` | `EV-IIT-0910` (`doc_seq=4`, `30186-30205`) | Dev | `P8` | Dual-`के` `CP`+`DOM` | Pro-drop `S` + `GEN` + `DOM` + `CP` + causative `बोलवइनी` | Causative arity + `CP` control | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-16` | `EV-IIT-0276` (`doc_seq=1`, `8735-8764`) | Dev | `P5` | Nested `GEN` | Clean triple-nested `GEN` chain (no Mojibake) | `⋆`-locked `GEN` (`MMCCG`) vs. `□⁻¹` (`D`) | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-17` | `EV-IIT-0769` (`doc_seq=3`, `26527-26543`) | Dev | `P2,P8` | Inanimate `DOM` | Inanimate NP + `के` + fused `CP` `लेके` | Rejects hard binary `[+anim]` gate | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-18` | `EV-IIT-0804` (`doc_seq=3`, `27376-27392`) | Dev | `P1,P5,P8` | Ambiguous `INF` | Ambiguous `NP के` + infinitival `बदले के पड़ल` | `ke:INF` + `ke:DOM/EXP` ambiguity | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-19` | `EV-IIT-0896` (`doc_seq=4`, `29853-29873`) | Dev | `P5` | Multiple `wh` | `केकरा के` + homographic `के:WQ` (`पूछेला`) | **`D` yields 2 `wh`-scopes; `MMCCG` 1** | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-20` | `EV-IIT-0075` (`doc_seq=1`, `2374-2385`) | Held-Out | `P3,P5` | Verb-medial `wh` | 3-word verb-medial `के:WQ` question | **Fails `MMCCG` & `D` w/o `E1`/forward `/`** | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-21` | `EV-IIT-1826` (`doc_seq=7`, `66622-66650`) | Held-Out | `P4` | Postverbal `सभे` | `[N1 के] लोग` (`ke_before_PL` FP!) + postverbal `सभे` | Disambiguates head-noun `लोग` vs. clitic `सभे` | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-22` | `EV-IIT-3139` (`doc_seq=11`, `111877-111900`) | Held-Out | `P2,P8` | Passive+inanim | Passive + inanimate `के` + `CP` (`निपटावल गइल`) | Voice-conditioned `DOM` + `CP` | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-23` | `EV-IIT-3867` (`doc_seq=13`, `138412-138428`) | Held-Out | `P2` | Abstract `AGT`/`DOM` | Abstract agent + abstract `DOM` (`मोह लेता`) | Soft vs. hard animacy gate | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-24` | `EV-IIT-4320` (`doc_seq=15`, `155939-155970`) | Held-Out | `P1` | Bare-obl psych | Unmarked `1SG` oblique `हमरा` + `मालूम ना रहल` | Tests Verma (1990) bare-obl psych in `IIT-BHU` | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-25` | `EV-IIT-5573` (`doc_seq=17`, `207911-207925`) | Held-Out | `P1,P6` | Dat-possessive | `के`-marked possessor + kinship + fem `बाड़ी` | Separate `NP_{poss}` + theme agreement | `[T1]` / `PENDING_AUTHOR_REVIEW` |
| `BM-26` | `EV-IIT-2619` (`doc_seq=9`, `91339-91360`) | Held-Out | `P3` | Poetic `VOS` | Literary verb-medial / `VOS` inversion (`बुलावति बा`) | Tests `E1` vs. pragmatic extraposition | `[T1]` / `PENDING_AUTHOR_REVIEW` |

*(Extra optional `T1` add-ons if expanding from `48` → `50`: `EV-IIT-1635` [`doc_seq=6`, idiom `आँख लागलि` + `का`] and `EV-IIT-3877` [`doc_seq=13`, scrambled `OSV` DOM]. Kept outside the core `48` here to stay clean.)*

### Slice C — Project-Authored Constructed, Ambiguity & Negative Contrasts (`22` items, `[T2]`, Zero Third-Party Text)

> **Important:** All `expected_polarity` values below are **pre-review hypotheses `[T2]`** — freeze final polarity labels after author review (`AUTHOR_ONLY_VALIDATION_PROTOCOL_V1.md`) and **before** building either parser!

| Bench ID | Split | `P` | Class | Constructed Form (Original) | Discriminates | Pre-Review Polarity (`[T2]`) | Author Status |
| --- | :---: | :---: | --- | --- | --- | :---: | --- |
| `BM-27` | Dev | `P3` | Ditrans `SIOV` | `राम सीता के किताब देलस ।` | Baseline canonical order; spurious count | `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-28` | Held-Out | `P3` | Ditrans `SOIV` | `अमित किताब राधा के देलस ।` | **Fails `MMCCG` w/ `T={S}` (`4/6`); needs `VP` lift** | `+` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-29` | Dev | `P3` | Ditrans `ISOV` | `सीता के राम फल देलस ।` | Fronted recipient scrambling | `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-30` | Dev | `P3` | Ditrans `IOSV` | `मोहन के कलम गीता देलसि ।` | `IOSV` scrambling + fem `-लसि` | `+` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-31` | Held-Out | `P3` | Ditrans `OSIV` | `झोला गोपाल मीरा के थम्हवलस ।` | **Fails `MMCCG` w/ `T={S}`; distinct lexemes** | `+` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-32` | Held-Out | `P3` | Ditrans `OISV` | `मिठाई बचवन के माई बँटलसि ।` | Object-initial scrambling | `+` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-33` | Dev | `P3` | `4-arg` `SCIOV` | `बाबूजी मोहन से सीता के किताब पढ़ववलन ।` | **Triggers `16` spurious parses in `MMCCG`!** | `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-34` | Held-Out | `P3` | `4-arg` `COISV` | `नौकर से चिट्ठी मालिक के बाबूजी लिखववलन ।` | **Fails `MMCCG` even w/ `4` `T`-targets (`22/24`)!** | `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-35` | Held-Out | `P3` | `4-arg` `OCISV` | `चाय दाई से मेहमान के दीदी बनववली ।` | **Fails `MMCCG` even w/ `4` `T`-targets (`22/24`)!** | `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-36` | Held-Out | `P8` | `CP S O V` | `खबर सुन के चंदा दरवाजा खोललसि ।` | **Breaks single `MMCCG` `ke:CP` entry!** | `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-37` | Held-Out | `P8` | `CP O S V` | `फूल तोड़ के माला दीदी गूँथलसि ।` | **Breaks both `CP_subj` & `CP_pre` in `MMCCG`!** | `?` / `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-38` | Held-Out | `P8` | Discont. modal | `दवा मरीज़ के खाए के चाहीं ।` | **Breaks `MMCCG`; `D` extracts `t_o` cleanly!** | `+` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-39` | Dev | `P4` | `N+PL+के` (`+`) | `हम लड़का लोग के देखनी ।` | Baseline Saran `N+PL+के` lock | `+` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-40` | Held-Out | `P4` | `*N+के+PL` (`-`) | `हमनी बिटिया के सभ झोला देनीं ।` | Must reject `*N+के+PL` (`⋆` vs. `□⁻¹`) | `-` (hyp., Saran) | `PENDING_AUTHOR_REVIEW` |
| `BM-41` | Dev | `P5` | Dual-`के` ambig | `राजू के काका मुन्ना के घड़ी देलन ।` | `2` genuine readings vs. spurious count (`MILL1`!) | `+` (ambig, `≥2`) | `PENDING_AUTHOR_REVIEW` |
| `BM-42` | Dev | `P5` | Bare-anim ambig | `श्याम करीम देखलस ।` | `2` role-swapped readings (`SOV` vs. `OSV`) | `+` / `?` (ambig) | `PENDING_AUTHOR_REVIEW` |
| `BM-43` | Held-Out | `P8` | `*SOV CP` (`-`) | `दिनेश चिट्ठी पढ़लस लिख के ।` | Must catch `pregroup_v2.py:473` `CP`-drop bug! | `-` / `?` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-44` | Held-Out | `P3` | Postverbal `SOVI` | `सुनील खाना परोसलस मेहमान के ।` | **Missed by `MMCCG` `E1_outer`; leaked by `E1_post`** | `?` (hyp. edge) | `PENDING_AUTHOR_REVIEW` |
| `BM-45` | Held-Out | `P1` | Bare-obl vs. `के` goal | `हमरा किताब दऽ ।` vs. `हमरा के किताब दऽ ।` *(pair; score goal `के`)* | Direct test of Verma (1990) goal-`के` constraint | `-` / `?` vs. `+` | `PENDING_AUTHOR_REVIEW` |
| `BM-46` | Dev | `P1` | `*AGT-के` *(anti-coercion!)* | `हमरा के रोटी खइलस ।` | Avoids `GEN`-NP coercion of `महेश के चिट्ठी` (`1SG` obl) | `-` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-47` | Held-Out | `P6` | Agr mismatch (`-`) | `हम रउआ के देखलस ।` | `1SG` subject vs. `3NH` verb mismatch | `-` (hyp.) | `PENDING_AUTHOR_REVIEW` |
| `BM-48` | Held-Out | `P7` | Hindi `ने`/`को` (`-`) | `गोपाल ने राधा को फल देलस ।` | Rejects Hindi ergative `ने` / `को` in Bhojpuri mode | `-` (hyp., contact) | `PENDING_AUTHOR_REVIEW` |

*(Count verification: Slice A = `12` [`BM-01..12`], Slice B = `14` [`BM-13..26`], Slice C = `22` [`BM-27..48`] → **`48` items total**. Split verification: `Dev` = `BM-02,05,08,09,10` [5 UD] + `BM-13..19` [7 IIT] + `BM-27,29,30,33,39,41,42,46` [8 Con] = **`20` Dev**; `Held-Out` = `BM-01,03,04,06,07,11,12` [7 UD] + `BM-20..26` [7 IIT] + `BM-28,31,32,34,35,36,37,38,40,43,44,45,47,48` [14 Con] = **`28` Held-Out**. `20 + 28 = 48`.)*

---

## 4. Pre-Registered Bake-Off Protocol & Evaluation Metrics

**Execution Gate (Strict Order):**
1. Author completes `AUTHOR_ONLY_VALIDATION_PROTOCOL_V1.md` on all `48` items (filling `Author Interpretation`, `Alternative Readings`, `Confidence`, and **freezing final polarity labels** in Git *before* writing parser code).
2. Implement **minimal, bounded, reproducible** prototypes of `MMCCG` and `D` (with optional `MILL1` proof-net checker and frozen `pregroup_v2` `66bea83` baseline) — **keeping the morphological segmenter identical** across both systems so tokenization bugs (`BM-05`, `BM-09`, `BM-11`) never confound syntax!
3. Develop rules on **`Dev` (`20`) only**; evaluate once on **`Held-Out` (`28`)** with **zero post-hoc rule edits**.

| Metric | Definition | Reported Separately By |
| --- | --- | --- |
| **Correct acceptance (Recall+)** | `%` of author-accepted grammatical items deriving `≥1` valid parse | `Dev` vs. `Held-Out`; `[T1]` attested vs. `[T2]` constructed |
| **Correct rejection (Spec-)** | `%` of author-rejected `*` items yielding `0` parses | Negative slice (`BM-40,43,46,47,48` + any `?→-` items) |
| **Role-assignment accuracy** | Exact `(arg_span, karaka_role)` bijection matching — catches `v2` `o,o` overwrite (`BM-14`) & `GEN`-coercion (`BM-46`)! | All accepted items |
| **Spurious derivation count** | Mean & max *semantically equivalent* parses per sentence **before and after** NF / focalization (`BM-27..35`) | Ditransitive vs. 4-arg causative vs. ambiguous |
| **True ambiguity preservation** | `%` of multi-reading items (`BM-18,19,41,42`) yielding **all distinct** semantic readings (`MILL1` verified) | Ambiguity slice |
| **Stipulation / rule complexity** | Exact count of `T`-targets, composition degree `d`, duplicate `के:CP` entries, `E1`/forward-`/` overrides, or `□⁻¹`/contraction rules | Per formalism |
| **Abstention & failure taxonomy** | Breakdown of failures: `segmenter`, `OOV/morphology`, `word-order`, `CP-control`, `object-sharing`, `idiom/MWE`, `search-timeout` | Full benchmark |

### Pre-Registered Decision Conditions *(NO Winner Selected Yet!)*
- **`MMCCG` wins** *only if*: `BM-36`/`BM-37` (`CP S O V`/`CP O S V`) and `BM-38` (`O EXP V_inf Modal`) are rejected/marginal *or* handled cleanly without proliferating duplicate `के:CP` entries, **and** `4-arg` spurious blowup (`BM-33..35`) is controlled by a proven modal Eisner NF.
- **`D` wins** *only if*: `BM-36..38` (and/or attested discontinuous `CP`/modal examples mined in Stage 6.5) are accepted cleanly in Bhojpuri, **and** `D`'s hypersequent/proof-net implementation handles `BM-19`, `BM-33..35`, and `BM-38` tractably without overgenerating `BM-40,43,47,48`.
- **Neither pure linear calculus suffices** *if*: object sharing (`BM-14` `EV-IIT-0028`) and/or `CP S O V` (`BM-36`) + verb-medial `EV-IIT-0075`/`EV-BHTB-0117` (`BM-08`, `BM-20`) are all judged fully productive — pointing instead toward **limited contraction (`DLA`) / Lambek–Grishin / morphemic categorial grammar** plus a separate extraposition component.
