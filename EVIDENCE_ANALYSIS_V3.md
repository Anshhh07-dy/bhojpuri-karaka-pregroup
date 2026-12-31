# Stage Three — Descriptive Analysis of Bhojpuri Grammatical Evidence (`evidence_v3`)

> **Epistemic Tagging Legend (used throughout this document):**
> - **`[T1 — Attested]`**: Directly observed in `UD_Bhojpuri-BHTB` (`CC BY-SA 4.0`), `IIT-BHU v1.3` (`CC BY-NC-SA 4.0`), or `BHLTR` (`CC BY-NC-SA 4.0`) via [`evidence_v3/extract_evidence.py`](evidence_v3/extract_evidence.py).
> - **`[T2 — Proposed]`**: Analytical interpretation proposed by this project (not yet speaker-confirmed).
> - **`[T3 — Literature]`**: Supported by cited descriptive grammar or peer-reviewed paper.
> - **`[T4 — Speaker-confirmed]`**: Confirmed by native-speaker judgments (**currently `0` items — Stage Four not yet run!**).
> - **`[T5 — Uncertain/Disputed]`**: Ambiguous, heuristic-noisy, or dialect-sensitive pending targeted elicitation.

---

## 1. Corpus Scale, Contamination & Cross-Corpus Deduplication `[T1]`

| Corpus | Total Sents | Unique Normalized Sents | Dup Groups | Cross-Corpus Overlaps | Hindi-Cue Flagged |
| --- | ---: | ---: | ---: | --- | ---: |
| `UD_Bhojpuri-BHTB` | `357` | `267` | `89` | `0` | `28` (`10.5%`) |
| `IIT-BHU v1.3` *(excl. `doc_seq=18`)* | `7,804` | `6,332` (`5,588` extracted) | `988` | `13` w/ `BHLTR` | `957` (`17.1%`) |
| `BHLTR` parallel (`train`/`dev`/`test`) | `29,749` | `28,606` (`17,688` extracted) | `594` | `13` w/ `IIT-BHU` | `2,202` (`12.5%` — **underestimate!**) |

- **Exact `IIT-BHU`+`BHLTR` overlaps (`13`):** Include very short discourse tokens (`अच्छा`, `आर`, `ऊ का`, `ओह`, `काहें`); inspect `evidence_v3/cross_corpus_duplicates.json` before treating counts as content plagiarism.
- **`ने` & `को` distribution `[T1]`:**
  - `UD_Bhojpuri-BHTB`: **`1` `ने` sentence** (`f1-26`: *`… जनार्दन राय ने काव्य पाठ किया ।`* — **verbatim Hindi clause** inside a Bhojpuri news report!), **`0` `को`**.
  - `IIT-BHU v1.3` (deduped): **`6` `ने`**, **`19` `को`** (`7` raw `ने` tokens incl. zodiac syllable list previously audited in `VALIDATION_REPORT.md`).
  - `BHLTR`: **`40` `ने`**, **`106` `को`** (spot-checks confirm widespread Hindi/MT interference not caught by surface `HINDI_CUE_WORDS`).
  - **Analytical takeaway `[T2/T3]`:** Consistent with Ojha et al. (2021) and Shukla (1981), native written Bhojpuri in all three corpora shows nominative–accusative alignment without ergative `ने`; `ने`/`को` occurrences behave as Hindi code-switching/contamination, *pending spoken Purvanchal dialect check `[T5]`*.

---

## 2. `के` Is Far Broader Than `formal-grammar-v2`'s 5 Labels

Our Stage Two open-ended extractor deliberately avoided forcing `के` into the v2 `{DOM, DAT, GEN, EXP, CP}` set. Manual inspection of extracted rows proves **at least 11 distinct syntactic/orthographic uses** (plus `ka`/`क` variants) that Stage Five must account for:

| # | Function / Pattern | Heuristic Hits (`BHTB` / `IIT-BHU` / `BHLTR`) | Verified Attested Example & Source | Epistemic Tier |
| --- | --- | --- | --- | --- |
| 1 | **Adnominal genitive / relational** (`NP1 के NP2`) | `158` / `2,467` / `5,133` | `बाप पान के बीड़ा थम्हवलन` (`IIT-BHU doc1:L1619`) | `[T1, T3]` |
| 2 | **Conjunctive participle (`CP`)** (`V_stem के` / fused `लेके, जाके, कहिके`) | `37` / `1,038` / `157` *(+fused)* | `कहिके`/`पढ़िके` (`BHTB f2-9`), `लूटि के` (`IIT-BHU doc1:L998`) | `[T1, T3]` |
| 3 | **Interrogative pronoun *"who"*** (`के:WQ`) — **MISSING from v2!** | *Mixed into `dom_or_obj_candidate` / `unclassified`!* | **`के करी बिआह ?`** (`EV-IIT-0075`), **`हमरा अब के बा… ।`** (`EV-IIT-0223`), **`लेके के आइल`** (`BHTB f2-95`) | **`[T1]` — critical gap discovered** |
| 4 | **Infinitival / modal / obligative complement** (`V-वे/े के + चाहीं/पड़/बा`) | `15` / `203` / `267` *(+fused `खोलेके, करेके, होखेके, रहेके`)* | `खोलेके चाहीं` (`BHTB f2-72`), `तुरंते जोकर के बदले के पड़ल` (`EV-IIT-0804`), `रहे के पड़त रहुवे` (`BHTB f2-132`) | `[T1, T2]` |
| 5 | **Copular predicate (origin, class, price/value, quality, possession)** | `0` / `41` / `32` | `मैनेजर साहेब त मेरठ के हउंए` (`EV-IIT-0843`), `साढ़े पाँच हजार के हवे` (`EV-IIT-0733`), `लँगोट के पक्का रहलन` (`EV-IIT-0294`), `ई राधा के हऽ ?` (`EV-IIT-0055`) | `[T1, T2]` |
| 6 | **Relational PP complement** (`NP के लगे/आगे/बारे/सोझा/ओर/अलावे`) | `2` / `169` / `627` | `ओकर एक ओर के` (`BHTB f2-46`), `लोगन के लगे रहब` (`BHO-025`) | `[T1, T3]` |
| 7 | **Dative-experiencer / modal subject** (`NP के + भावल/मालूम/चाहीं/लागल`) | `12` / `45` / `32` (+ `15` `ke_marked_nsubj_audit`) | `पढाई हमनी के अतना भावल` (`BHTB f2-59`), `ओहु लोग के मालूम बा` (`BHTB f2-110`), `हमनी के अतना विश्वास हो गइल रहे` (`BHTB f3-59`) | `[T1, T3]` |
| 8 | **Dative-possessive** (`NP के + kinship/possessum + बा`) | `0` / `1` / `1` *(under-counted by heuristic!)* | `हमनियो के नु बेटी पतोह बाड़ी` (`BHO-071`), `हमनी के इहै नेति बा` (`BHO-013`) | `[T1, T5]` |
| 9 | **Differential Object Marking (`DOM`)** (`NP के + V_trans`) | `5` / `541` / `0` *(note: heuristic mixes in `के:WQ` and `CP`!)* | `हमरा के मारीं मति` (`EV-IIT-0225`), `मदन उनुकरा के चाहत बाड़न` (`EV-IIT-0142`), **`भाड़ा के लेके`** (`EV-IIT-0769`, inanimate!) | `[T1, T2]` |
| 10 | **Ditransitive recipient / goal** (`NP के + दे/सुनव/बतव`) | `4` (`BHTB`) / `69` ambig (`IIT-BHU`) | `सारा कथा … हमरा के सुनवनी` (`BHO-007`), `ओकराके तीन बोतल खूनो दिहले` (`BHTB f2-34`) | `[T1, T3]` |
| 11 | **Fused orthography** (`हमनीके, ओकराके, उहाँके, जेके, हमके, सबके, तोहके` + *false-positive `-ए` emphatics `मुल्के, मालिके` & verb `लउके`!*) | `22` / `311` / `3,774` | `हमनीके` (`BHTB f2-56`), `ओकराके` (`BHTB f2-34`), `जेके` (`BHTB f2-7`), *vs.* emphatic **`मालिके` / `मुल्के`** (`BHTB f1-45, f1-72`) | **`[T1]` — orthography + tokenizer gap** |

> **Critical methodological note on `के` counts:** Because `extract_evidence.py` uses POS/surface heuristics, raw bucket counts in `evidence_stats.md` are **upper/lower diagnostic estimates, not gold annotations** — e.g., `dom_or_obj_candidate = 541` in IIT-BHU contains `के:WQ` (*"who"*, `EV-IIT-0075`), `CP` (`पलथी मार के`), and `infinitival` (`बदले के पड़ल`). Stage Four / manual triage is required before quoting exact percentages.

---

## 3. Allomorphy & Other Postpositions (`का`, `क`, `से`, `में`, `पर`/`प`/`पै`, `खातिर`/`बदे`/`ला`) `[T1]`

- **`का` false-positive trap:** `BHLTR` has **`965`** `का`-rows whose aligned English contains `"what"` (`ka_interrogative_what_note`) — confirming `का` cannot be blindly counted as Hindi genitive.
- **Short genitive `क`:** Robust in both `IIT-BHU` (`483` sents) and `BHLTR` (`2,736` sents), rare in news `BHTB` (`9` sents) — likely register/author/orthography conditioned `[T5]`.
- **Benefactive trio (`खातिर` / `बदे` / `ला`):** `IIT-BHU`: `308` / `20` / `17`; `BHTB`: `9` / `0` / `2`; `BHLTR`: `741` / `54` / `59`. `खातिर` dominates written corpora by >10× `[T1]`; dialect preference for `ला`/`बदे`/`खातिर` needs Stage Four validation `[T5]`.
- **Locative `में` & `पर`/`प`/`पै`:** `प` (`64` IIT-BHU, `8` BHTB) and `पै` (`17` IIT-BHU, Varanasi/Western flavor?) coexist with `पर` (`622` IIT-BHU, `37` BHTB) `[T1, T5]`.
- **Comitative/ablative/instrumental `से`:** Massive frequency (`76` BHTB, `1,237` IIT-BHU, `2,920` BHLTR) — covers instrument, source, addressee (`सरिता से`), and comparative `[T1]`.

---

## 4. Testing `v2`'s Key Linguistic Assumptions Against Evidence

1. **Is binary `anim` a good predictor for `DOM` (`के`) and agent slots?** **`[T2/T5 — No, too rigid]`**
   - Inanimate/abstract objects *do* appear with `के` in corpus prose: `कर्जा के निपटावल गइल` (`BHO-034`), `मन के मोह लेता` (`BHO-039`), `भाड़ा के लेके` (`EV-IIT-0769`), `तुरंते जोकर के बदले के पड़ल` (`EV-IIT-0804`).
   - Inanimate/abstract **subjects/agents** also appear: `बेटा के इयाद सबितरी के सजग कइलस` (`BHO-044`), `प्रकृति के अप्रतिम सौदर्य मन के मोह लेता` (`BHO-039`), `टायफायड में हमरा के लकवा मार देहलस` (`BHO-060`).
   - Therefore, hard binary `anim` gates in `bho_poly_ke+anim` and `check_selectional_gen` should become **soft preference weights / semantic-feature tiers** (`human > animate > abstract/specific > inanimate`) rather than syntactic rejection rules `[T2]`.
2. **Does `PL_before_ke` hold against the `67` `ke_before_PL` heuristic hits?** **`[T1 — YES, preliminary!]`**
   - All 12 inspected `ke_before_PL` hits in `IIT-BHU` are **`[N1 के_GEN] + [लोग/लोगन]`** (*"people of the village/department/zodiac"*), where `लोग`/`लोगन` is the lexical head noun *"people"* of NP2 — **NOT** a plural clitic attached after `के`!
   - One interesting outlier (`EV-IIT-1826`: `चमरटोली के लोग बहाना पा गइल सभे`) places `सभे` **postverbally** — likely verbal/subject-plural cliticization echoing `सन`/`सऽ`/`लो` (`BHO-041`, `BHO-121`, `BHO-125`, `BHO-139`) `[T5]`.
3. **Subject-marking `-के` in Bhojpuri dialects `[T1, T3, T5]`:**
   - In `UD_Bhojpuri-BHTB` (`22` `nsubj`-linked `के`/`का`/`क` sentences), **zero** are transitive ergative agents. All genuine non-nominative `के`-subjects are **(a) dative-experiencer / psych predicates** (`भावल`, `मालूम बा`, `विश्वास हो गइल`) or **(b) modal/obligation infinitivals** (`खोलेके चाहीं`, `रहे के पड़त रहुवे`). The rest are UD treebank attachment errors attaching a genitive modifier to `nsubj` (`समारोह के आयोजन`, `इटली के नागरिकता`).
   - **Open literature check `[T3/T5]`:** Bhatt (2003, MIT handout) remarks that Bhojpuri (and a dialect of Magahi) distinguishes experiencer-subject case from ditransitive-goal case — verify the exact example and dialect directly in the full PDF before modeling it!
4. **Word order `[T1, T5]`:**
   - Written news/literary Bhojpuri is overwhelmingly verb-final (`BHTB`: only `1/8` raw non-SOV is a clear experiencer inversion `f2-59`; `IIT-BHU`: postverbal `non_sov_or_front` bucket was mostly adverbs/vocatives/plural clitics, leaving `~6/20` genuine extrapositions such as `BHO-124/128/132/135/137/138`).
   - **However**, `v2`'s assumption that *all 6* preverbal ditransitive permutations are equally grammatical (and `E1`'s licensing of `12/24` orders incl. `SIVO`/`SVOI`/`OVSI`) has **zero** corpus frequency proof yet `[T5]`.
