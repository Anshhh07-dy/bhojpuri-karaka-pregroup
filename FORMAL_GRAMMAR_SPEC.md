# Formal Grammar Specification — Bhojpuri Pregroup Grammar (`v2`)

> **Baseline freeze:** Audited commit `f0e8ea454ba2f96481ac01df0de2f7b04736fa80` (`main`) remains immutable. All `v2` code lives on branch `formal-grammar-v2` under [`grammar_v2/`](grammar_v2/).
>
> **Important epistemic label:** This specification formalizes a **proposed, falsifiable** Bhojpuri pregroup grammar grounded in audited corpus distributions (`UD_Bhojpuri-BHTB`, `IIT-BHU v1.3`, `BHLTR`) and prior literature. Several verb-agreement and dialectal acceptability judgments remain **hypothetical** until native speakers from $\ge 2$ dialect areas complete the blinded `v2` pilot and full annotation packets.

---

## 1. Purpose & Comparison Grammars

Three explicit grammars are defined in [`grammar_v2/lexicon_v2.py`](grammar_v2/lexicon_v2.py) and executed by the same prover ([`grammar_v2/pregroup_v2.py`](grammar_v2/pregroup_v2.py)):

1. **`hindi_karaka` (Hindi baseline):** Debnath & Shrivastava (2019) $\kappa_i$-typed split-ergative Hindi (`ने` = ERG, `को` = DAT/DOM, `का/के/की` = GEN).
2. **`bho_mono_ke` (Naive Bhojpuri ablation):** Drops `ने`, maps Hindi `को` directly onto a single-role Bhojpuri `के` (`DOM`/`DAT` only; lacks `GEN`, `EXP`, `CP`).
3. **`bho_poly_ke` (Proposed Bhojpuri-adapted grammar):** Nominative–accusative alignment (no `ने`), verbal $\phi$-agreement, bounded 5-way polymorphic `के` (`GEN`, `DOM`, `DAT`, `EXP`, `CP`), pre-postposition plural clitics (`लोग`/`सभ`/`सन`), benefactives (`खातिर`/`बदे`/`ला`), comitative/instrumental (`से`), partial-order bare-object coercion ($n_\phi \le o$), and separately toggled postverbal extraposition (`E1`) and selectional filters (`require_animate_agent`, `check_selectional_gen`).

---

## 2. Atomic Type Signature & Partial Order

### Basic Types ($B$)

| Type | Role / Category | Notes |
| --- | --- | --- |
| $s$ | Finite declarative clause | Sentence root; carries optional wrap-owner stack $s^{2m}[\omega]$ during Stage 2 (`PRECYCLIC_RULES.md`) |
| $n$ | Unindexed / Hindi nominal | Used inside Stage-1 NP/PP/GEN reductions ($n \cdot n^r \cdot \tau \to \tau$) |
| $n_{\text{1sg}}, n_{\text{2fam}}, n_{\text{2hon}}, n_{\text{3nh}}, n_{\text{3h}}, n_{\text{1pl}}$ | Agreement-indexed nominative subject | Encodes $\phi$-features (person/number/honorificity) replacing Hindi ergative `ने` |
| $n_{\text{nom}}$ | Unmarked theme/stimulus in experiencer clauses | E.g., `भूख` in `हमरा के भूख लागल बा` |
| $o$ | Direct object / theme (bare or DOM `के`) | Distinct from `o_dom` if a verb requires overt DOM |
| $p$ | Recipient / indirect object (`के:DAT`, Hindi `को:κ4`) | Ditransitive goal/recipient |
| $\text{exp}$ | Dative experiencer (`के:EXP`) | Oblique experiencer subject (`हमरा के`, `हमनी के`, `अपना के`) |
| $\text{ben}$ | Benefactive (`खातिर`, `बदे`, `ला`) | Distinct from `के:DAT` when verb selects benefactive frame |
| $\text{com}$ | Comitative / instrumental / addressee (`से`) | E.g., `सरिता से बात कइलस` |
| $v_{\text{stem}}$ | Non-finite stem entering conjunctive participle | Reduces with `के:CP` to $\text{cp}$ |
| $\text{cp}$ | Conjunctive participle clause modifier | Locked Stage-1 adjunct (`लूटि के`, `बनठन के`, `भेज के`) |

*(Note: `hindi_karaka` uses unindexed `n`, `n_unm`, `o`, `p`, `com`, `ben` with `ने:κ1` producing `n` for ERG2/DAT transitive/ditransitive frames. Note that Debnath & Shrivastava 2019 type nouns as $n\kappa_i^l$ and markers as $\kappa_i$; here Stage-1 locking uses the algebraically isomorphic $(n) \cdot (n^r \tau) \to \tau$ pattern uniformly across postpositions.)*

### Partial-Order Postulates (Kislak-Malinowska 2008 Analog)

Inspired by Kislak-Malinowska's (2008) Polish syncretism postulate ($n \le o$):

1. **Direct-object coercion:** $n_\phi \le o$ for direct-stem bare nouns (unconditional for inanimate nouns; controlled by `allow_bare_animate_obj=True` for animate nouns, yielding honest 2-way ambiguity on bare animate clauses like `मोहन सोहन देखलस`).
2. **Experiencer stimulus coercion:** $n_\phi \le n_{\text{nom}}$ for unmarked themes/stimuli in experiencer predicates (`भूख लागल बा`).
3. **Strict non-coercion across $\phi$-features:** $n_\phi \not\le n_\psi$ for $\phi \ne \psi$ (blocks agreement mismatch `*हम रउआ के देखलस`).
4. **Oblique stem restriction:** Oblique pronouns (`हमरा`, `हमनी`, `ओकरा`, `उनकरा`, `मुझको`) carry `obl=True` and have **no** bare nominative subtype — they *must* be closed by a postposition (`*हमरा किताब पढ़लस` blocked).

---

## 3. Formalization of Bhojpuri `के` (5-Way Bounded Polymorphism)

| Label | Pregroup Type | Stage-1 Reduction | Example | Corpus Grounding |
| --- | --- | --- | --- | --- |
| `ke:DOM(κ2)` | $n^r \cdot o$ | `NP(anim) · ke` $\to o$ | `सरिता के डंटनी`, `अबरा के चंपलस` | `11/32` Part-1 `ke_obj_trans` + `BHO-087` |
| `ke:DAT(κ4)` | $n^r \cdot p$ | `NP · ke` $\to p$ | `राम सीता के किताब देलस`, `हमरा के सुनवनी` | `BHO-007`, `BHO-017`, `BHO-038`; BHTB `iobj:4` |
| `ke:GEN(κ6)` | $n^r \cdot n \cdot n^l$ | `NP1 · ke · NP2` $\to n$ *(+ optional outer POST)* | `पान के बीड़ा`, `कुशल के बाबूजी` | `24/30` clean `ke_poss`; BHTB `nmod:274` |
| `ke:EXP` | $n^r \cdot \text{exp}$ | `NP · ke` $\to \text{exp}$ | `हमरा के भूख लागल बा`, `हमनी के सभ मालूम बा` | `BHTB f2-59`; `BHO-013/016/026/027/030/033` |
| `ke:CP` | $v_{\text{stem}}^r \cdot \text{cp}$ | `V_stem · ke` $\to \text{cp}$ | `लूटि के`, `बनठन के`, `भेज के` | `BHO-031`, `BHO-034`, `BHO-036`, `BHO-074` |

### Key Structural Interactions

- **Animacy guard on DOM:** `ke:DOM` is blocked on inanimate NPs (`*राम किताब के पढ़लस` fails Stage 1), reflecting cross-linguistic Indo-Aryan DOM (de Hoop & Narasimhan 2005). *(Note: abstract/metaphorical inanimate DOM like `मन के मोह लेता` [`BHO-039`] or `कर्जा के निपटावल गइल` [`BHO-034`] appears in the corpus — logged as an unresolved question below!)*
- **Dual-`के` bracketing:** `राम के भाई सोहन के किताब देलस` legitimately derives **two** human-agent readings under `bho_poly_ke+anim`:
  1. `के₁=GEN, के₂=DAT`: `[राम के भाई]_S [सोहन के]_I [किताब]_O देलस` (*"Ram's brother gave Sohan a book"*, `SIOV`).
  2. `के₁=DAT, के₂=GEN`: `[राम के]_I [भाई]_S [सोहन के किताब]_O देलस` (*"The brother gave Sohan's book to Ram"*, `ISOV`).
  Pure syntax without `require_animate_agent` returns **4** readings (additionally admitting inanimate `किताब` / `सोहन के किताब` as giver).
- **CP vs. Noun separation:** `ke:CP` expects $v_{\text{stem}}^r$, never $n^r$, blocking noun attachment.
- **No `ने` (Why past-transitive subjects require no ergative marker):** Audited corpus counts (`BHTB` deduped `27/0`, `IIT-BHU` `439/1`, `BHLTR` train `960/7` past-transitive without vs. with `ने`) show `ने` is absent from native Bhojpuri past-transitive syntax. Instead, subject tracking is encoded via nominative agreement $\phi$ on finite verbs (`पढ़लस`, `देलस` $\to n_{\text{3nh}}^r$; `देलन`, `थम्हवलन` $\to n_{\text{3h}}^r$; `देनी`, `देखनी` $\to n_{\text{1sg}}^r$; `देखनीं` $\to n_{\text{2hon}}^r$) — matching the non-ergative Eastern Indo-Aryan alignment (Ojha et al. 2021).

---

## 4. Plural Clitics, Benefactives, Comitatives, and Verbal Frames

- **Plural / honorific clitics (`लोग`, `सभ`, `सन`):** Following 2026 Saran dialect evidence (`Noun + PL + Postposition`), Stage 1 enforces `N · PL(n^r · n) · POST -> ARG` and strictly **rejects** `*N + POST + PL` (`*हम लड़का के लोग देखनी` and `*राम बच्चा के सभ दूध देलस` fail Stage 1).
- **Benefactives (`खातिर`, `बदे`, `ला`):** All typed $n^r \cdot \text{ben}$; accepted only by benefactive-frame verbs (e.g., `लेलस`: $o^r \cdot \text{ben}^r \cdot n_{\text{3nh}}^r \cdot s$), rejecting unlicensed `*बच्चा खातिर सुकन्या दूध पढ़लस`.
- **Comitative/instrumental (`से`):** Typed $n^r \cdot \text{com}$; accepted by e.g. `बात_कइलस`: $\text{com}^r \cdot n_{\text{3nh}}^r \cdot s$.
- **Adverbs (`कल`, `काल्हि`, `आज`, `आजु`, `अब`):** Typed $s \cdot s^l$; recorded as clause modifiers outside core argument swapping. *(Caveat: right-edge sentence adverbs like `अब` / `एहीजा` / `थोरे` still require a separate $s^r \cdot s$ lexical entry.)*

---

## 5. Unresolved Theoretical Questions (Transparent List)

1. **Dialectal $\phi$-agreement verification:** Are `डंटनी` (`phi=3h` in `MP-01a`, `doc4:L29275`) and `देखनीं` (`phi=2hon` in `MP-12c`) uniformly accepted across Southern/Saran, Northern/Gorakhpur, Western/Varanasi, and Nepal Terai Bhojpuri? (See Ojha et al. 2021 and 2026 Saran honorific study for loss of number agreement.)
2. **Inanimate/abstract DOM in corpus:** `BHO-034` (`कर्जा के निपटावल गइल`) and `BHO-039` (`मन के मोह लेता`) show `के` on non-human definite/affected objects. Should `ke:DOM` be gated by `[+animate]`, `[+specific/+definite]`, or pragmatics instead of hard binary `anim`?
3. **Ditransitive vs. possessive `के` vs. oblique `का`/`क`:** When do speakers use short `क` or oblique `का` (`जोखन का माई के आँख`, `BHO-033`) vs. `के`, and are `का`/`क` strictly `GEN` (or also `DAT`/`EXP` in some dialects, cf. `BHO-096` `जोखन का ई नीक ना लागे`)?
4. **Copular, passive, and compound/light verbs:** Current `lexicon_v2.py` treats compound/light verbs (`बात_कइलस`, `लागल_बा`, `बना_दिहलन_सऽ`) as pre-joined lexical units. A compositional analysis needs auxiliary/aspect types ($\alpha, \tau$), passive voice (`दिहल गइल बा`, `मानल जाला`), and light-verb composition rules (`N + कर/हो/दे/ले`).
5. **Postverbal `E1` scope & prosody:** Is postverbal extraposition (`बाप थम्हवलन पान के बीड़ा`, `BHTB f2-15`, `BHO-124/132/137/138`) uniformly right-dislocated information structure (afterthought/topic), and can *two* elements follow the verb (e.g., poetic VOS `BHO-138`)?
6. **Non-verbal / zero-copula / pro-drop clauses:** How should Stage 2 handle missing subjects (`PRO_DROP`, e.g. `BHO-050`, `BHO-110`, `MP-11a`) without over-generating fragmentary strings? Currently only `बना_दिहलन_सऽ` hard-codes a pro-drop frame.
7. **Is owner-scoped `s^{2m}[\omega]` reducible to a pure type-theoretic calculus?** (See `PRECYCLIC_RULES.md` §5 — open mentor question.)
8. **Morphological analyzer / supertagger gap:** Authentic unseen corpus sentences fail on lexical OOV (reported transparently in `grammar_v2/eval_results_v2.md`), NOT because the grammar rules rejected them. Open-domain coverage requires coupling this formal calculus with a Bhojpuri morphological analyzer / CCG-or-pregroup supertagger.
9. **Are `के`-dual bracketing ambiguities actually ambiguous in spoken Bhojpuri?** Native speakers may disambiguate `राम के भाई सोहन के किताब देलस` via prosody, pausing, or default word order rather than treating both readings as equally live.
10. **Fused pronominal/emphatic/classifier morphology:** Forms like `हमरो`, `ओह`, `गो`/`ठो`, `तवनो`, `हमनियो` and fused oblique pronouns (`ओके`, `हमरा`) remain unanalyzed outside hardcoded stems.
