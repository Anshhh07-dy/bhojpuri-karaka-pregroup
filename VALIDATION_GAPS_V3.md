# Targeted Native-Speaker Validation Gaps (`Stage Four`)

> **Goal:** Instead of asking native speakers to annotate thousands of corpus sentences, recruit **4–6 speakers across ≥2 dialect regions** (e.g., Southern/Saran [Bhojpur/Saran/Siwan/Ballia], Western/Purvanchal [Varanasi/Ghazipur/Azamgarh], Northern [Gorakhpur/Champaran], and/or Nepal Terai [Bara/Parsa — cf. Thakur Lohar 2020]) for a **focused, blinded diagnostic study** that resolves the exact empirical questions public corpora cannot settle.
>
> **Reporting rule:** Record every speaker's dialect metadata and individual judgments separately; **never** average away dialect disagreements into a single "universal Bhojpuri" score.

---

## Priority Validation Targets (Corpus Cannot Settle These)

| Priority | Specific Question | Seed / Probe Items to Test | Why Corpora Alone Fail |
| :---: | --- | --- | --- |
| **P1** | **Non-nominative / dialectal `-के` subjects vs. ditransitive goal** | Experiencer (`हमरा के भूख लागल बा`, `हमनी के भावल`) vs. modal (`रहे के पड़त रहुवे`, `खोलेके चाहीं`) vs. goal (`सीता के किताब देलस`) vs. transitive agent (`*राम के किताब पढ़लस`?) | Verify whether any dialect assigns distinct cases to experiencer vs. ditransitive goal (Bhatt 2003 note), and whether `के` is ever grammatical on active transitive agents. |
| **P2** | **Inanimate / abstract `DOM` `के` & specificity** | Compare `राम किताब पढ़लस` vs. `राम किताब के पढ़लस` vs. `कर्जा के निपटावल गइल` (`BHO-034`) vs. `भाड़ा के लेके` (`EV-IIT-0769`) vs. `मन के मोह लेता` (`BHO-039`) | Corpora show inanimate `के` mostly in passives/idioms/light verbs (`लेके`), leaving open whether specificity/definiteness or verb class drives acceptability. |
| **P3** | **All 6 preverbal ditransitive permutations & `E1` postverbal orders** | `SIOV`, `SOIV`, `ISOV`, `IOSV`, `OSIV`, `OISV` + single postverbal (`SIVO`, `SOVI`, `SVO`, `MP-08d/09d/11d`) + poetic VOS (`BHO-138`) | Written corpora are heavily `SOV`-biased; cannot tell which rare orders are grammatical-with-focus vs. degraded vs. ungrammatical. |
| **P4** | **Plural clitics (`लोग`/`सभ`/`सन`/`लो`/`सऽ`) & postverbal position** | `लड़का लोग के देखनी` vs. `*लड़का के लोग देखनी`, plus postverbal `पा गइल सभे` (`EV-IIT-1826`), `दिहलन सऽ` (`BHO-041`), `देखलस लो` (`BHO-125`) | Verify whether Saran's strict `N + PL + ke` rule holds across Western/Northern/Nepal Terai varieties, and how postverbal `सऽ`/`सन`/`लो`/`सभे` interact with verb agreement. |
| **P5** | **Dual-`के` bracketing ambiguity & prosody** | `राम के भाई सोहन के किताब देलस` (read aloud vs. written), `जोखन का माई के आँख एगो आन्हर नौजवान के लागलि` (`BHO-033`) | Tests whether both parses (`GEN+DAT` vs. `DAT+GEN`) are genuinely live or disambiguated by default phrasing/pause. |
| **P6** | **Verbal $\phi$-agreement & honorificity across dialects** | `डंटनी` (`MP-01a`, `doc4:L29275`), `देखनीं` (`MP-12c`), `देखलस` vs. `देखल` vs. `देखले` vs. `देखलक`, `हम` (`1sg` vs. `1pl`) | Published paradigms vary sharply (Saran vs. Varanasi vs. Bara–Parsa `-ak/-akh`); cannot validate `lexicon_v2.py` features from one author's intuition. |
| **P7** | **Spoken status of `ने`, `को`, `का`, `क`, `खातिर`/`बदे`/`ला`, `पर`/`प`/`पै`** | Contrasts (`राम ने किताब पढ़लस`, `मोहन को`, `क`/`का`/`के` genitive, `बच्चा खातिर/बदे/ला दूध`) | Written corpora show `ने`/`को` ≈ Hindi switching, but cannot rule out contact-grammaticalized acceptance in urban Varanasi/Purvanchal speech. |
| **P8** | **Conjunctive participle (`CP`) ordering & subject control** | `लूटि के राम किताब पढ़लस` vs. `राम लूटि के किताब पढ़लस` vs. `*राम किताब पढ़लस लूटि के` vs. switch-reference `CP`s | Directly informs Stage Five formalization of `CP` attachment (fixing `pregroup_v2.py` Bug #2). |
| **P9** | **Orthographic fusion & emphatic `-ए`** | `हमनीके`, `ओकराके`, `खोलेके`, `मालिके`, `मुल्के` (verify boundary vs. fused morphology) | Ensures Stage Five morphological tokenizer does not conflate emphatic `-ए` with postposition `के`. |

---

## Minimal Recommended Design for Stage Four

- **Sample:** ~`40–60` blinded, shuffled items (reusing the `28`-item pilot packet in `data/v2_blinded/` plus ~`15–30` targeted items covering **P1–P9**, *no* twin minimal pairs in Pass 1!).
- **Participants:** `4–6` native speakers spanning `≥2` dialect groups (ideally `2` Southern/Saran, `2` Western/Varanasi–Purvanchal, `1–2` Northern/Gorakhpur or Nepal Terai).
- **Metrics:** Run `scripts/compute_iaa_v2.py` (ordinal `QWK`+`LWK`+`MAE`, closed categorical `κ`+CI, span exact/F1/head match, `ke_roles_list` Jaccard/F1), **stratified strictly by dialect pair** (within-dialect vs. cross-dialect agreement!).
- **Gate to Stage Five:** Only after P1–P9 are adjudicated (preserving dialect splits as explicit feature parameters!) should the revised formal grammar (`grammar_v3`) be implemented.
