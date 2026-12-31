# Author-Only Linguistic Validation Protocol (`AUTHOR_ONLY_VALIDATION_PROTOCOL_V1`)

> **Repository:** `bhojpuri-karaka-pregroup` | **Branch:** `evidence-v3` | **Baseline Commit:** `bcae1379e5e42af8516928cf05e686b3c40d61d7`
>
> **Explicit Methodological Scope Statement (Author-Only Review):**
> This project will **not** recruit external native speakers or perform independent inter-annotator validation. All interpretive judgements, constructed contrasts, and acceptability annotations are reviewed solely by the **single project researcher (author-only review)**.
> - **Never** describe author review as *"native-speaker validation"*, *"independent validation"*, or *"annotator agreement"*.
> - **Never** compute or report Cohen's κ, weighted κ, Fleiss' κ, or `IAA` as validation evidence for this study.
> - **Independent external validation (`[T4-EXT]`) is `0` items and stays explicitly labeled `0`.**

---

## 1. Status of Legacy External-Annotator & IAA Artifacts

Previously authored multi-annotator artifacts remain **archived and unmodified** solely for provenance (and in case external collaborators join in a *future* study):

| Artifact | Status Under Author-Only Protocol |
| --- | --- |
| `data/annotator_{1,2}_sheet.csv` (v1) | **Deprecated / Do NOT use** (leaky prompts, unshuffled Part 2) |
| `data/v2_blinded/*` (v2) | **Archived baseline** (frozen `66bea83`) |
| `data/v3_pilot_blinded/` & `scripts/build_v3_pilot_sheets.py` | **Archived / Optional future protocol** (no external recruitment planned) |
| `scripts/compute_iaa.py`, `compute_iaa_v2.py`, `compute_iaa_v3.py` | **Archived utilities** — **NOT executed** and **NOT cited** as validation in Stage 6+ |

---

## 2. Revised Epistemic Taxonomy (Strict Separation of Evidence Types)

Every sentence, claim, and rule in Papers 1–2 MUST carry **separate tags** distinguishing attested corpus evidence, published analysis, single-author interpretation, and uncertainty:

| Tier Tag | Definition | Verification Requirement | Can Support Formal Rule Alone? |
| --- | --- | --- | :---: |
| **`[T1 — Attested]`** | Raw sentence/phrase + exact upstream annotation observed directly in `UD_Bhojpuri-BHTB`, `IIT-BHU v1.3`, or `BHLTR`. | `evidence_id` + `source_ref` + `license` | Positive existence only (*never* proves `*` ungrammaticality!) |
| **`[T1-heur]`** | Automated surface/POS bucket from `extract_evidence.py`. | Script output label | **NO** — must be triaged manually before counting! |
| **`[T2 — Proposed]`** | Analytical hypothesis, typing assignment, or constructed probe authored by the project. | Explicit falsifiable statement | No — hypothesis only |
| **`[T3 — Literature]`** | Claim verified in a published grammar or peer-reviewed source. | Cite primary PDF vs. abstract/snippet explicitly | Yes for documented varieties (cite dialect!) |
| **`[T4-AUTH]`** | **Single-researcher (author-only) interpretation or acceptability judgement.** | Completed researcher profile + counter-reading check + confidence | **Provisional only** — disclose single-idiolect limitation! |
| **`[T4-EXT]`** | Independent external native-speaker judgement. | ≥2 non-author speakers across dialects | **`0` items (NOT performed in this project)** |
| **`[T5 — Uncertain / Disputed]`** | Conflicting analyses, Hindi/MT contamination, tagger error, Mojibake, dialect divergence, or low author confidence. | Explicit description of competing readings/blocker | **No — grammar must abstain or parameterize!** |

---

## 3. Researcher Profile & Bias Disclosure (Fill Once Before Reviewing)

Record this transparently in the appendix/methods section of any preprint or paper:

| Field | Value *(To Be Completed by Author)* |
| --- | --- |
| Home district / state | `PENDING_AUTHOR_ENTRY` |
| Primary Bhojpuri dialect area (e.g., Saran, Bhojpur, Varanasi/Purvanchal, Gorakhpur, Bara–Parsa) | `PENDING_AUTHOR_ENTRY` |
| Native / heritage speaker since age | `PENDING_AUTHOR_ENTRY` |
| Daily spoken languages (ranked) | `PENDING_AUTHOR_ENTRY` |
| Years of formal Hindi schooling | `PENDING_AUTHOR_ENTRY` |
| Contact / exposure to other Bhojpuri dialects | `PENDING_AUTHOR_ENTRY` |
| Dual-role disclosure | *"The sole reviewer is also the grammar designer; theoretical confirmation bias cannot be excluded."* |

---

## 4. Six-Step Single-Researcher Review Procedure (Anti-Confirmation-Bias)

To make single-author analysis **auditable and falsifiable** even without external speakers:

1. **Provenance First (`[T1]`):** Load the exact sentence, `source_id`, `source_ref`, `license`, and raw upstream annotation (`UD` CoNLL-U or `IIT-BHU` SSF chunks). **Do not edit source typos/nukta** — log them separately.
2. **Formalism-Blind First Pass (`[T4-AUTH]`):** Before checking whether `MMCCG`, `D`, or `pregroup_v2` derives the sentence, write down:
   - Naturalness rating (`1` = clearly unacceptable in author's Bhojpuri, `2` = degraded/unnatural, `3` = marginal/marked focus/register, `4` = natural regional/literary, `5` = fully natural everyday Bhojpuri, or `UNSURE`).
   - Hindi-influence flag (`yes` / `no` / `UNSURE`).
   - Plain-language *"who did what to whom"* paraphrase and every plausible `के` function (`possessive`, `DOM`, `recipient`, `experiencer`, `dative_possessive`, `CP`, `infinitival_modal`, `wh_who`, `copular_pred`, `relational_pp`, `fused_unclear`, `other`).
3. **Forced Alternative-Reading Pass:** Explicitly generate **at least one competing reading or objection** (e.g., *"could `हमरा` be genitive modifying the next noun instead of a bare-oblique experiencer?"*, *"could `के` be `CP` rather than `DOM`?"*, *"could `लोग` be a head noun rather than a plural clitic?"*). Never stop at the first reading that fits a rule.
4. **Literature Cross-Check (`[T3]`):** Check against published descriptions (Shukla 1981; Verma 1990 via Bhatt 2003; Verma 2003; Das 2006; Thakur Lohar 2020/2021; Prakash 2026; Ojha et al. 2021). Flag *primary PDF read* vs. *abstract/snippet only* vs. *no literature found*.
5. **Confidence & Abstention Gate (`[T5]`):** Assign `high` / `med` / `low` confidence. **Mandatory abstention rules — mark `[T5]` instead of forcing a label when:**
   - The sentence contains obvious Hindi code-switching (`ने`, `को`, Hindi auxiliaries) unless testing contact grammar (`P7`).
   - Source OCR/Mojibake obscures morphology (e.g., `EV-IIT-0696`).
   - Acceptability depends on prosodic pause/context not present in written text (e.g., dual-`के` bracketing).
   - Author's judgement clashes with `[T1]` attested corpus prose or `[T3]` published dialect description (e.g., Saran vs. author's variety) — **record the clash explicitly; never overwrite corpus or literature evidence!**
6. **Negative-Evidence Safeguard:** Mark every constructed `*` ungrammatical example explicitly as `author_rejected_idiolect [T4-AUTH]`, **never** as *"ungrammatical in Bhojpuri"*. Clearly separate `corpus_unattested` from `author_rejected`.

*(Optional future check — **intra-rater self-consistency**, NOT `IAA`: If the author re-reviews the shuffled benchmark 4+ weeks later without viewing Pass-1 notes, report raw `%` drift to diagnose unstable judgements. Label explicitly as **intra-rater stability**, never as inter-annotator agreement!)*

---

## 5. Structured Evidence Review Table Schema

All Stage 6+ linguistic analyses and benchmark items MUST be logged using the exact **9-column schema** below (CSV/Markdown compatible; **keep `CC BY-SA 4.0`, `CC BY-NC-SA 4.0`, and project-authored constructed rows separable by `Source & Licence`!**):

| Column | Required Content |
| --- | --- |
| **`Sentence ID`** | Exact `evidence_id` (`EV-BHTB-*`, `EV-IIT-*`, `EV-BHLTR-*`) or project probe ID (`BENCH-CON-*`). |
| **`Source & Licence`** | Corpus file + `sent_id` / `doc_seq` / `lines` + license (`CC BY-SA 4.0`, `CC BY-NC-SA 4.0`, or `Project-authored`). *(Do not dump verbatim `CC BY-NC-SA 4.0` text into public redistributable tables.)* |
| **`Construction`** | Target phenomenon & `P1–P9` tag (e.g., `P1: bare-obl vs. ke-obl psych`). |
| **`Existing Annotation`** | Exact upstream `UD`/SSF/POS annotation (**label tagger errors explicitly**; never pass `[T1-heur]` as gold). |
| **`Literature Reference`** | Verified citation + exact verification level (`primary PDF`, `abstract/snippet`, or `none found`). |
| **`Author Interpretation`** | `[T4-AUTH]`: naturalness (`1–5`/`UNSURE`), Hindi flag, role paraphrase, primary `के` label, **or `PENDING_AUTHOR_REVIEW`**. |
| **`Alternative Readings`** | Mandatory competing parse(s), dialect variation possibilities, or attachment ambiguities. |
| **`Confidence`** | `high` / `med` / `low` (or `N/A` while `PENDING_AUTHOR_REVIEW`). |
| **`Unresolved Issues`** | Explicit `[T5]` blockers (e.g., prosody, missing grammar PDF, tagger noise, negative-evidence limit, dialect scope). |

### Illustrative Schema Rows *(No Author Judgements Fabricated — All `PENDING_AUTHOR_REVIEW`)*

| Sentence ID | Source & Licence | Construction | Existing Annotation | Literature Reference | Author Interpretation | Alternative Readings | Confidence | Unresolved Issues |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`EV-BHTB-0199`** | `UD_Bhojpuri-BHTB` (`bho_bhtb-ud-test.conllu sent_id=f2-98`, **`CC BY-SA 4.0`**) | `P1`: Intra-sentence contrast of `केहूँ के` vs. bare `हमरा` w/ psych `लागे`/`लागी` (`फुहरकम केहूँ के नीक ना लागे , ... त हमरा काहें लागी`) | `UD`: `फुहरकम/nsubj`, `केहूँ/obl + के/case`, `नीक/obj`, `लागे/root` (`f3-97` repeats clause 2 w/ `हमरा/nsubj`) | Verma (1990) via Bhatt (2003, p. 1, **primary PDF**): bare `hamraa` experiencer vs. `ke`-goal | `PENDING_AUTHOR_REVIEW` | (1) Pronominal-morphology split (`हमरा` bare vs. `केहूँ के` indefinite); (2) Discourse ellipsis / rhythmic parallel | `N/A` | `[T5]` Does author accept `*हमरा के नीक ना लागे` or `हमरा के ... लागी` equally? Verify whether `केहूँ` ever drops `के`. |
| **`EV-BHTB-0161`** | `UD_Bhojpuri-BHTB` (`sent_id=f2-59`, **`CC BY-SA 4.0`**) | `P1/P3`: `OSV` dative-experiencer `पढाई हमनी के अतना भावल` | `UD`: `पढाई/obj`, `हमनी/nsubj + के/case`, `अतना/det`, `भावल/root` (`hi_cue=रहे`) | Bhatt (2003, p. 1, **primary PDF**): Class III psych; contrasts w/ bare `hamraa` | `PENDING_AUTHOR_REVIEW` | Plural pronoun `हमनी` requires `के` (vs. sg `हमरा`), *or* `भावल` differs from `मिलल`/`लागल` | `N/A` | `[T5]` Why does `UD` tag `पढाई` as `obj` rather than agreeing nom theme? Check `हमनी` bare vs. `हमनी के`. |
| **`EV-IIT-0878`** | `IIT-BHU v1.3` (`doc_seq=4 lines=29326-29349`, **`CC BY-NC-SA 4.0`** — *text omitted; load locally*) | `P1/P6`: Active ditransitive with `1SG` `के`-marked recipient + `सुनवनी` | SSF/BIS chunks only (**no dep/role tags**); `[T1-heur]`: `ditrans_or_recipient_or_gen_ambig` | Verma (1990) via Bhatt (2003, p. 1, **primary PDF**): ditransitive goal carries `के` (`hamraa ke`) | `PENDING_AUTHOR_REVIEW` | Verify subject agreement & whether goal NP precedes/follows indirect theme | `N/A` | `[T5]` Contrast author acceptability of bare `हमरा` vs. `हमरा के` specifically in ditransitive goal position. |
| **`EV-IIT-0075`** | `IIT-BHU v1.3` (`doc_seq=1 lines=2374-2385`, **`CC BY-NC-SA 4.0`** — *text omitted; load locally*) | `P3/P5`: Verb-medial 3-word `wh`-question (`के` = *"who"*) | SSF chunks; **`[T1-heur]` wrongly buckets into `dom_or_obj_candidate`!** | Shukla (1981) Type-II interrogative (*metadata verified; text unread*) | `PENDING_AUTHOR_REVIEW` | `के:WQ` subject + verb + postverbal object (`SVO` interrogative) vs. poetic/rhetorical focus | `N/A` | `[T5]` Breaks `MMCCG` without `E1` and `D` without forward `/` — test whether verb-medial `के:WQ` is productive! |
| **`EV-BHTB-0265`** | `UD_Bhojpuri-BHTB` (`sent_id=f3-99`, **`CC BY-SA 4.0`**) | `P4`: Postverbal plural clitic `सुनतारे सन` | `UD`: `लइका-लइकी/obj`, `सुनतारे/root`, **`सन/NUM/nummod`** *(tagger artifact!)* | Thakur Lohar (2020/2021, *Glottolog ref*); ICLC-11 #505 (*allocutivity abstract*) | `PENDING_AUTHOR_REVIEW` | Subject-plural clitic `सन` vs. addressee/allocutive marker; check `लइका-लइकी` UD `obj`→`nsubj` error | `N/A` | `[T5]` Can `सन`/`सभे` appear separated from the verb or scope over a distant `NP_s`? |
| **`BENCH-CON-01`** | Project-authored contrast (no external corpus; **`CC BY-NC-SA 4.0` compatible** / original) | `P1`: Negative active-agent `-के` probe (`महेश के चिट्ठी पढ़लस ।`) | None (constructed) | Ojha et al. (2021, `arXiv:2004.13945v2`); Shukla (1981) — non-ergative alignment | `PENDING_AUTHOR_REVIEW` | (1) Ungrammatical `*AGT-के`; (2) Coerced reading (*"read Mahesh's letter"* with pro-drop subject!) | `N/A` | `[T5]` **Watch coercion!** `महेश के चिट्ठी` parses cleanly as `GEN` (`[Mahesh's letter] read-3nh`) — test unambiguous pronoun/animate case! |

*(Full 48-row benchmark review table template maps one-to-one onto [`FORMALISM_BENCHMARK_DATASET_SPEC_V1.md`](FORMALISM_BENCHMARK_DATASET_SPEC_V1.md).)*

---

## 6. Transparent Peer-Review Limitations & Reporting Rules

When drafting Paper 1 / Paper 2 (or any preprint), include a dedicated **Methodological Limitations** paragraph stating verbatim facts:

1. **No external native-speaker validation (`[T4-EXT] = 0`):** Acceptability and ambiguity judgements reflect a **single author-researcher's idiolect**, not a multi-speaker or multi-dialect sample. **No inter-annotator agreement (`IAA`) is reported.**
2. **Mitigation via public triangulation:** Every positive grammatical claim is anchored whenever possible to **independently collected public corpora (`[T1]`: `UD-BHTB`, `IIT-BHU`, `BHLTR`)** and **published linguistic descriptions (`[T3]`: Verma 1990/Bhatt 2003, Shukla 1981, Das 2006, Thakur Lohar 2020/2021, Prakash 2026, Ojha et al. 2021)** — explicitly distinguishing corpus attestation from author judgements.
3. **Asymmetry of negative evidence:** Public corpora cannot prove ungrammaticality (`*`). All `*`-marked rejections in the formalism benchmark carry `[T4-AUTH]` scope limits and should be read as *"unattested in `23,543` extracted public rows and rejected by the author's variety"*, not as universal prohibitions across all Bhojpuri dialects.
4. **Confirmation-bias disclosure:** Because the author both judges the diagnostic contrasts and designs/evaluates the formal grammars (`MMCCG` vs. `D`), **all benchmark polarity labels (`expected_polarity`) must be frozen in Git *before* writing or tuning either parser** (`FORMALISM_BENCHMARK_DATASET_SPEC_V1.md` §4).
5. **No quantum advantage or NLP-SOTA claim:** Paper 1's contribution is a reproducible, evidence-traceable formal computational comparison of Bhojpuri syntax; any future Paper 2 QNLP work inherits Paper 1's author-only linguistic caveat verbatim.
