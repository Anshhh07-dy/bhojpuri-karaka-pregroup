# Adversarial Formalism Review — Challenging `MMCCG` + `MILL1` (`FORMALISM_ADVERSARIAL_REVIEW_V1`)

> **Stage 5B Deliverable — Working Branch:** `evidence-v3` (baseline commit `ac43c10240a19f58125499614c2a47a55d5a979c`)
>
> **Strict Audit Boundaries:**
> - Read-only adversarial audit of [`FORMALISM_COMPARISON_V1.md`](FORMALISM_COMPARISON_V1.md).
> - **No** existing file (`FORMALISM_COMPARISON_V1.md`, `grammar_v2/`, `scripts/`, `data/`, `qnlp/`) was modified.
> - **No** grammar engine or quantum circuit was implemented.
> - **Nothing** was committed or pushed.
> - **Speaker-confirmed validation (`[T4]`) remains `0` items.**
> - **Zero quantum advantage claimed.**
>
> **Verification note:** All combinatory counterexamples below (ditransitive `24` perms, 4-arg causative `24` perms, `E1` variants, `CP_subj` / `CP_obj`, `EV-IIT-0075`, `EV-BHTB-0117`, scrambled modal `EV-BHTB-0173`, spurious derivation counts) were checked directly via an **in-memory** Python CKY verifier over the exact rule set written in `FORMALISM_COMPARISON_V1.md` §4C (zero repository files written or altered).

---

## Executive Verdict

[`FORMALISM_COMPARISON_V1.md`](FORMALISM_COMPARISON_V1.md) made a **premature and overly charitable** case for `MMCCG` as Paper 1's leading formalism (with `MILL1` as verification lens). Adversarial proof-checking uncovered **seven concrete weaknesses and errors** in that recommendation:

1. **The `MMCCG` rule set stated in `FORMALISM_COMPARISON_V1.md` §4C does *not* derive all 6 V-final ditransitives.** With forward type-raising restricted to `T = {S}` and degree-2 `>B²_×`, **`SOIV` and `OSIV` both fail** (`4/6` V-final accepted). Fixing this requires a **growing family of polymorphic `T` targets** — for a 4-argument causative, `T` must expand to an **8-element subset powerset** (`2^{k-1}` targets) plus degree-3 `>B³_×`, creating **`5.0` spurious derivations on average (`16` on canonical `SCIOV`!)**.
2. **`MMCCG`'s `ke:CP` fails on canonical sentence-initial `CP S O V` (`लूटि के राम किताब पढ़लस`).** It only accepts `CP` *after* the subject (`S CP O V`, `S O CP V`, `O S CP V`), and on `EV-IIT-0028` (`हमरा के लूटि के कंगाल बना दिहलन सऽ`) it only succeeds because `हमरा के` happens to sit immediately left of `लूटि के` (`CP O Pred V` fails).
3. **`MMCCG` fails on attested non-V-final questions and long-distance modal scrambling.** `EV-IIT-0075` (`के करी बिआह ?`) fails without `E1`; `E1` creates a **severe under/overgeneration cliff** (`8/24` outer-slash → `10/24` any-slash → **`15/24` post-combinatory**, worse than `pregroup_v2`'s `12/24`!); and scrambling an infinitival object past a modal experiencer (`O EXP V_inf Modal`, cf. `EV-BHTB-0173`) fails.
4. **The `Hindi CCGbank` precedent is far weaker than implied.** Ambati, Deoskar & Steedman (2018, `PMC6954025`) report **only `~0.5%` crossed-composition combinators** in Hindi CCGbank (not heavy `>B_×`/`>B²_×` scrambling) and achieve coverage via dependency-to-CCG conversion, indexed categories, and tree-rewriting extraposition — not pure Baldridge modal scrambling over raw Bhojpuri text.
5. **Yeung & Kartsaklis (2021, `arXiv:2105.07720v3`) is *not* a Baldridge `MMCCG` functor** — it maps *standard* CCG (a biclosed category plus special crossed-composition boxes) to symmetric compact closed diagrams, explicitly warning that permutation-inducing rules become redundant in English and that unrestricted `Swap` overgenerates. Using `>B_×`/`>B²_×` as Bhojpuri's *primary* scrambling mechanism maps directly to `Swap` gates, **recreating the same built-in scrambling-invariance tautology** criticized in `pregroup_v2`!
6. **Novelty boundary:** Connecting CCG to `DisCoCat` is **already published** (Yeung & Kartsaklis 2021; implemented in `lambeq`, Kartsaklis et al. 2021). Applying CCG to an SOV language is **already published** (Hindi: Ambati et al. 2018; Telugu: Kumari & Rao 2015; Turkish: Bozsahin 2002, Çakıcı 2008, CoNLL 2026). **None** of the mathematical plumbing is novel by itself.
7. **Equitable self-critique (`D` is *not* a free lunch either):** While Displacement Calculus (`D`) outperforms `MMCCG` on discontinuity, infixation, and proof theory, **`D` also fails** on pure-linear object-sharing (`EV-IIT-0028`) and subject-controlled `CP S O V` without limited contraction / anaphoric binding (Morrill & Valentín 2014), *and* it lacks both an off-the-shelf Bhojpuri parser and any `D → lambeq` compiler.

**Revised verdict:** **Downgrade `FORMALISM_COMPARISON_V1.md`'s provisional `MMCCG` selection to an *open, falsifiable tie* between `MMCCG` and `D` (with `MILL1` strictly as a cross-framework proof-theoretic check)** until Stage Four (`P1–P9`) speaker validation and a head-to-head 30–50-sentence formal pilot are completed.

---

## 1. Reconstructing the `MMCCG` Recommendation from First Principles

`FORMALISM_COMPARISON_V1.md` §9 implicitly rests on **six premises**. Auditing each premise exposes where the argument leans on assumption rather than proof:

| Premise in `FORMALISM_COMPARISON_V1.md` | Status Under Audit |
| --- | --- |
| **P1:** Baldridge's (2002) `⋆`/`◇`/`×`/`·` modalities + `>T` + `>B_×`/`>B²_×` derive all preverbal Bhojpuri orders while strictly blocking `SVO*`. | **Partially FALSE as stated.** Verified `4/6` V-final ditransitives under `T = {S}`; needs `T = {S, VP}` for `6/6`, and **`2^{k-1}` powerset `T` targets + `>B^{k-1}_×`** for `k`-arg verbs (`4-arg`: `22/24` without `S\×C`, `24/24` only with 8 targets!). |
| **P2:** Locked `⋆` slashes solve `N+PL+के`, nested `GEN`, `के:INF`, and `के:CP` cleanly without `Stage-1` hacks. | **Mostly TRUE for noun/marker locking, FALSE for `CP` flexibility.** `के:CP` locked as `(S\×NP_s)/×(S\×NP_s)` fails `CP S O V`, `O CP S V`, `CP O S V`, and `CP O Pred V`. |
| **P3:** Hindi CCGbank (Ambati et al. 2018) validates `MMCCG` for Indo-Aryan SOV scrambling. | **Overstated.** Hindi CCGbank is a *standard* (not Baldridge-modal) dependency-converted CCGbank with **`~0.5%` crossed composition** and `96%` conversion coverage (`20%` of trees have non-projective arcs, many handled by tree-rewriting extraposition — e.g. `ki`-clauses — rather than `>B²_×` scrambling). |
| **P4:** Fixed-degree CCG parsing is polynomial (Schiffer, Kuhlmann & Satta 2022) and avoids `pregroup_v2`'s `max_states=15000` truncation. | **TRUE asymptotically, *caveat* omitted.** Complexity is **exponential in maximum composition degree `d`** when grammar size counts (`doi:10.1162/coli_a_00441`). Adding `2^{k-1}` `T`-targets for `k`-arg Bhojpuri causatives inflates grammar size and spurious derivations (`avg=5.0`, `max=16` on `SCIOV` before Eisner NF!). |
| **P5:** `MMCCG` plugs directly into `lambeq` via Yeung & Kartsaklis (2021). | **Overstated.** Yeung & Kartsaklis (2021) formalize **non-modal CCG** (biclosed category + crossed-composition boxes), NOT Baldridge's modal lattice. `lambeq`'s `BobcatParser` is English-only; `MMCCG` slashes disappear when compiled to symmetric `FHilb`. |
| **P6:** `MILL1` proof nets verify `MMCCG` soundness cleanly without NP-complete parsing. | **TRUE as a small-core audit lens — *caveat* omitted.** Pure `MILL1` encodes **neither** Baldridge's non-associative `⋆` **nor** verb-finality inequality `r_i ≤ l_v`. Thus a `MILL1` proof net checks *argument bijection*, NOT that `MMCCG`'s word-order restrictions are sound! |

*Important fairness check on `FORMALISM_COMPARISON_V1.md` itself:* One flaw in `§5 Diagnostic 1` actually **under**-sold `MMCCG` rather than over-selling it: `EV-IIT-0896` (`केकरा के ; के पूछेला`) **does** derive `Q` using an **ordinary declarative verb** `(S\×NP_s)\×NP_o` plus `के:WQ : Q/×(S\×NP_s)` (`>B_×` then `<` — verified `True` in our audit!), so `MMCCG` does **not** actually need a doubled `(Q\×NP_{wh,s})\×NP_o` verb lexicon for `EV-IIT-0896`. We note this explicitly to avoid straw-manning `MMCCG`.

---

## 2. Adversarial Stress-Test of `MMCCG` Across All 10 Diagnostics (with `D` and `pregroup_v2` Side-by-Side)

### Verified In-Memory `MMCCG` Combinatory Audit Results

| Test Case | Exact Rule Configuration | Verified Result | Takeaway |
| --- | --- | :---: | --- |
| Ditransitive `24` perms | `T = {S}`, `deg = 2` (or `deg = 3`) | **`4/24`** (`SIOV, ISOV, IOSV, OISV`) | **FAILS `SOIV` and `OSIV`!** (`V-final = 4/6`) |
| Ditransitive `24` perms | `T = {S, S\×NP_s}`, `deg = 2` | **`6/24`** (`6/6` V-final, `0/18` non-V-final) | Needs `VP` target `T` (not just `S`). Spurious counts (no NF): `SIOV=4, SOIV=4, ISOV/IOSV/OSIV/OISV=2`. |
| Ditransitive `24` perms + `E1` | `E1_outer`: `X\×Y ⇒ X/×Y` (or `/◇Y`) on outermost verb slash | **`8/24`** (`+ SIVO, ISVO`) | **Misses `SOVI`, `SVOI`, `OVSI`, `OIVS`, `IOVS`!** |
| Ditransitive `24` perms + `E1` | `E1_any`: flip any single verb `\×` to `/×` | **`10/24`** (`+ SIVO, SOVI, ISVO, IOVS`) | Still misses `SVOI, OSVI, OIVS, VOS`. |
| Ditransitive `24` perms + `E1` | `E1_post`: flip any derived `\×` to `/×` | **`15/24`** (`9/18` non-V-final!) | **Severe overgeneration** — *worse* than `pregroup_v2` (`12/24`)! |
| 4-arg causative `24` V-final perms | `deg = 2, T = {S, VP}` | **`12/24`** | Half of all V-final orders fail! |
| 4-arg causative `24` V-final perms | `deg = 3, T = {S, VP}` | **`16/24`** | Still fails 8 orders (`SCOI, SOCI, CSOI, COSI, COIS, ...`) |
| 4-arg causative `24` V-final perms | `deg = 3, T = {S, VP, VP\×C, VP\×I}` | **`22/24`** (`COISV, OCISV` **FAIL**!) | Even `depth=8` fails `COISV` & `OCISV`! |
| 4-arg causative `24` V-final perms | `deg = 3, T = 8`-element subset powerset | **`24/24`** | Requires `2^{k-1}` `T`-targets! **Avg `5.00` spurious parses (max `16` on `SCIOV`).** |
| `CP_subj` = `(S\×NP_s)/×(S\×NP_s)` | `T = {S, VP}`, incl. `<B_×` & `<T` | `S CP O V`, `S O CP V`, `O S CP V`: **PASS**<br>**`CP S O V`, `O CP S V`, `CP O S V`, `S O V CP`: FAIL** | **Breaks canonical sentence-initial `लूटि के राम किताब पढ़लस`!** |
| `CP_pre` = `(S/×(S\×NP_s))/×NP_s` | Alternate second `के:CP` entry | `CP S O V`: **PASS**<br>`CP O S V`, `S CP O V`: **FAIL** | Forces **multiple `के:CP` lexical entries** (and still misses `CP O S V`). |
| `EV-IIT-0028` (`CP_obj`) | `(S\×NP_o)/×(S\×NP_o)` | `O CP Pred V`, `Pred O CP V`: **PASS**<br>**`CP O Pred V`, `CP Pred O V`, `O Pred V CP`: FAIL** | Only worked because `हमरा के` stood immediately left of `लूटि के`. |
| `EV-IIT-0896` (`केकरा के ; के पूछेला`) | `के:WQ: Q/×(S\×NP_s)` + **ordinary** `Vdecl` | **`True`** (`NP_o ke:WQ Vdecl` & `ke:WQ NP_o Vdecl`) | Corrects `FORMALISM_COMPARISON_V1.md` §5: *no* doubled `Q`-verb needed — **but** only yields **1** `wh`-scope order! |
| `EV-IIT-0075` (`के करी बिआह ?`) | `Q/×(S\×NP_s) + Vdecl + NP_o` (no `E1`) | **`False`** (`True` only with `E1=/×`) | Fails attested 3-word verb-medial question without `E1`! |
| `EV-BHTB-0117` (`NP_1 V_cop NP_2`) | Backward-only `\×` copula (no `E1`) | **`False`** | Fails attested copular `VSO`/verb-medial order without `E1` (which also leaks `SVO`!). |
| `EV-BHTB-0173` (scrambled modal) | `NP_o + NP_exp + V_inf + Modal` | `EXP O V_inf Modal`: **PASS**<br>**`O EXP V_inf Modal`: FAIL** | Blocks long-distance scrambling across infinitival `के:INF` complement! |
| Locks (`*NP ke_GEN`, `*N ke PL`) | Locked `⋆` slashes | Both **`False`** | Modal lock works cleanly on noun-internal boundaries. |

*Note on `Baldridge (2002)` modality check:* Per Baldridge & Kruijff (2003) / `Y07-1035.pdf` (`aclanthology.org/Y07-1035.pdf`), `×` is **non-associative, permutative** (allows `>B_×`, `<B_×`, NOT harmonic `>B`, `<B`); `◇` is **associative, non-permutative**; `⋆` is locked; `·` is unrestricted. Type-raising output slashes **must share a single mode variable `i`**. Crucially, **we verified `E1_outer=/d` also leaks `SIVO, ISVO` only via `>` (not `>B_×`)**, and **cannot** interact with `/×` verbs for `O`/`I` scrambling past a postverbal argument!

---

### Construction-by-Construction Comparison (All 10 Diagnostics)

| # | Diagnostic (Verified Evidence ID) | `MMCCG` (Audited Reality) | Displacement Calculus (`D`) | `pregroup_v2` (`66bea83`) | Which Handles It Best & Why |
| :---: | --- | --- | --- | --- | --- |
| **1** | **Multifunctional `के` & `के:WQ` / `के:COP`** (`EV-IIT-0896`, `EV-IIT-0075`, `0055/0843/0733/0294`) | Derives `EV-IIT-0896` with ordinary `Vdecl` (`Q/×(S\×NP_s)` + `>B_×`), **but** yields only 1 `wh`-scope order; **fails** attested verb-medial `EV-IIT-0075` (`के करी बिआह ?`) without `E1`. Copular `के` needs separate `Pred_{के}` type. | Derives `EV-IIT-0896` **with both `wh`-scope orders** via `(S↑_1 NP_s)↓_1 Q` & `(Q↑_1 NP_o)↓_1 Q`. **Still fails** verb-medial `EV-IIT-0075` unless verb has forward `/` or `↓` wraps postverbally! | **Fails** (`के:WQ`, `के:COP` missing entirely). | **`D` (marginally)** for `wh`-scope representation; **all 3** need extra lexical/extraposition machinery for `EV-IIT-0075`. |
| **2** | **Identical-type args (`o, o`) & shared object** (`EV-IIT-0028` `हमरा के लूटि के कंगाल बना दिहलन सऽ`) | Distinct `λ`-variables prevent overwrite. **Object sharing** (`लूटि के` + `बना दिहलन सऽ`) only works for `O CP Pred V` / `Pred O CP V`; **fails `CP O Pred V` and `CP Pred O V`**. | Distinct `λ`-variables prevent overwrite. **Same limitation** on linear object-sharing without higher-order `(NP_o\S)/(NP_o\S)` or relevant `!` modality / `DLA` contraction. | **Bug:** `pregroup_v2.py:551` deletes `कंगाल` (`roles={'o':'हमरा के'}`). | **Tie `MMCCG` ≈ `D`** (both fix `v2` bug; **neither** solves discontinuous object-sharing cleanly in its pure linear fragment!). |
| **3** | **Inanimate/abstract `DOM` & agents** (`EV-IIT-0769`, `0047`, `3732`, `3867`, `5271`) | Syntactically accepts all; **cannot** encode graded `human > animate > abstract > inanimate` preference natively. | Same — syntactic acceptance only; gradient preferences require an external probabilistic/feature tier. | Over-rejects under `bho_poly_ke+anim` and `check_selectional_gen=True` (`EV-IIT-0047`). | **Tie `MMCCG` ≈ `D`** (both avoid `v2`'s false rejections; neither models gradience natively). |
| **4** | **`CP` + subject control** (`EV-IIT-0910`; `P8` `लूटि के राम किताब पढ़लस`) | **Breaks on `CP S O V`, `O CP S V`, `CP O S V`!** Fixing `CP S O V` demands a second `CP_pre` entry `(S/×(S\×NP_s))/×NP_s` (which *still* fails `CP O S V`!) or control-destroying `S/×S`. Causative `बोलवइनी` unanalyzed. | Pure `D` **also** struggles with subject-controlled `CP S O V` (since `राम` is *not* extracted!), needing either `S/S` or anaphoric contraction (Morrill & Valentín 2014 *DLA*). Better than `MMCCG` for **medial `CP` infixation** (`S [CP] O V` and splitting `O` from `V`!). | **Critical bug:** `pregroup_v2.py:473` deletes `CP` entirely (`*S O V CP` falsely passes). | **`D` (for discontinuous/medial `CP`s)**; **neither** derives controlled `CP S O V` cleanly without contraction/duplicate entries! |
| **5** | **Infinitival / modal complements** (`EV-IIT-0804`, `EV-BHTB-0173`, `0233`) | Handles contiguous `EXP [O V_inf] Modal`, **but fails** scrambled **`O EXP V_inf Modal`**! Requires upstream segmentation of fused `खोलेके`. | **Better on clause-union / scrambling!** Extracting `t_o` out of `VP_inf` inside `EXP + [t_o + V_inf] + Modal` lifts `O` to `S/((S↑_1 NP_o)⊙_1 I)` — deriving **`O EXP V_inf Modal` natively without flattening `VP_inf`!** | **Fails** (`के:INF`, `चाहीं`, `पड़ल`, segmentation missing). | **`D` clearly stronger** if long-distance infinitival scrambling is attested in Bhojpuri (`P1/P8`). |
| **6** | **Nested genitive** (`EV-IIT-0696`, `0276`, `EV-BHTB-0117`, `0062`) | Clean left/right recursion via locked `(NP\⋆NP)/⋆NP`. No overgeneration out of `GEN` (`False` verified). | Clean recursion via `(NP\NP)/NP` + `□⁻¹` island bracket if locking needed. | **Fails** true recursive `[[N1 के N2] के N3]` (Probe 9b was spurious). | **Slight edge `MMCCG`** (no extra `□⁻¹` needed; `⋆` is native). |
| **7** | **Word-order variation** (`OISV`, `SOIV`, `OSIV`, `IOSV`, `4-arg`, `E1`, `EV-BHTB-0117`) | **Fragile:** `T={S}` fails `SOIV/OSIV`; `4-arg` needs **8 `T`-targets + `>B³_×`** (`5.0` avg, `16` max spurious parses!); `E1` swings from `8/24` to `15/24`; fails `EV-BHTB-0117` copular `VSO` without `E1`. | **Uniform abstraction** via `S/((S↑NP)⊙I)` + `VP` lift, **yet** `SOIV` *also* needed `VP`-level lift, and `4-arg` `COISV/OCISV` likewise require polymorphic lifting (or overgenerating `(S↑NP)↓S`). No `E1` magic bullet for `VSO` either. | `0/30` distinct-type V-final via ad-hoc `s^{2m}[ω]` + `UNIT-LL` (unproven soundness); `E1` leaks `12/24`. | **No clean winner** — `MMCCG` pays in powerset `T` + spurious ambiguity; `D` pays in polymorphism + complex proof search; `v2` pays in unproven `ω`/`UNIT-LL`. |
| **8** | **Dialect-conditioned constructions** (`Saran`, `EV-IIT-1826`, `EV-BHTB-0265`, `0045/0072/0136/0026`) | Locks `N+PL+के` (`False` on `*N के PL`). Still needs external dialect flag `d ∈ D`, upstream segmenter (`ओकराके`, `मालिके`), and pragmatic tier for postverbal allocutives (`सऽ`/`सन`/`सभे`). | Same external needs (`□⁻¹` for `PL` lock, dialect `d ∈ D`, segmenter, allocutive tier). | Locks `N+PL+के` via `Stage-1`; single static dialect; fused `बना_दिहलन_सऽ`. | **Three-way tie on limitations** (morphology, dialect parameterization, and allocutivity lie outside all three pure calculi). |
| **9** | **Dative-experiencer & dative-possessive** (`EV-BHTB-0161/0211/0257`, `EV-IIT-5573`, `MP-10a`) | Handles `पढाई हमनी के अतना भावल` using `>T + >B_×` + verb-adjacent locked `अतना`. Dative-possessive `बाड़ी` needs separate agreement-typed frame. | Handles cleanly via `S/((S↑_1 NP_{nom})⊙_1 I)` + `अतना`. Same need for separate `NP_{exp}` vs `NP_p` vs `NP_{poss}` types if Bhatt (2003) holds. | Only `लागल_बा` coded; misses `भावल`, `मालूम बा`, `विश्वास हो गइल`, `बाड़ी`. | **Tie `MMCCG` ≈ `D`** (pending `P1` Bhatt 2003 verification!). |
| **10** | **Ambiguous interpretations** (dual-`के`, `मोहन सोहन देखलस`, `EV-IIT-0896`, `EV-IIT-1635`) | Dual-`के` & bare-animate yield distinct `λ`-terms, **but** Eisner NF is mandatory to suppress `2–16` *spurious* parses per valid reading! Fails `EV-IIT-1635` idiom `आँख लागलि` + `का` without lexicalization. | Distinct proofs with exact scope ambiguity (`EV-IIT-0896`), **stronger** proof-theoretic separation via Moot (2016) proof nets. Still needs lexicalized `आँख लागलि` + `का`. | `2`/`4` dual-`के` parses; fails `EV-IIT-0896` & `EV-IIT-1635`; corrupts repeated `o,o`. | **`D` (with proof nets) / `MILL1`** separates genuine vs. spurious ambiguity far more cleanly than raw `MMCCG`. |

---

## 3. Strongest Arguments **Against `MMCCG`**

1. **Polymorphic type-raising explosion (`2^{k-1}` `T`-targets):** Free word order in `MMCCG` is *not* a single uniform combinator — every additional verbal argument forces adding more target categories (`S`, `S\×NP_s`, `S\×NP_com`, `S\×NP_p`, `(S\×NP_s)\×NP_com`, …) AND increasing composition degree `d = k - 1`. Our audit proved `4-arg` causatives miss `COISV` and `OCISV` until all 8 subset targets are active — at which point **even canonical `SCIOV` explodes to `16` spurious derivations** (before NF filtering).
2. **Spurious ambiguity vs. `MMCCG` normal-form fragility:** Eisner normal-form parsing is proven for standard CCG, **not** trivially guaranteed without re-proving correctness under mixed Baldridge modalities (`⋆`/`◇`/`×`) + `E1` unary extraposition + `>B³_×`!
3. **Brittle `CP` locality & lexical category proliferation:** A single `के:CP` entry cannot derive both `राम लूटि के किताब पढ़लस` (`S CP O V`) and `लूटि के राम किताब पढ़लस` (`CP S O V`) — or `EV-IIT-0028` (`O CP Pred V`) vs. `CP O Pred V`. Every extra surface position spawns another ad-hoc `के:CP` type, exploding ambiguity across sentences with 2+ `के` tokens (`EV-IIT-0910`, `EV-BHTB-0173`).
4. **Long-distance scrambling failure across `के:INF`:** `O EXP V_inf Modal` fails in our audited `MMCCG` setup, because locked `VP_inf` acts as a barrier unless verbs/modals are flattened or raised with extra composition/argument-cluster machinery.
5. **The `E1` cliff (`8/24` vs. `10/24` vs. `15/24`):** `MMCCG` has **no** principled boundary between *attested* non-V-final constructions (`EV-IIT-0075` verb-medial `wh`, `EV-BHTB-0117` copular `VSO`, poetic `BHO-138`) and ungrammatical `*SVOI`/`*OVIS`/`*SVO`. Allowing `E1` post-combinatorily accepts **`15/24` ditransitive orders** — strictly *worse* than `pregroup_v2`!
6. **Weak transfer from `Hindi CCGbank`:** Hindi CCGbank (Ambati et al. 2018) does **not** demonstrate broad-coverage Baldridge `MMCCG` parsing with `>B²_×`/`>B³_×` scrambling — it reports **`~0.5%` crossed composition** on news treebank prose and relies on indexed categories + extraposition rewriting. Bhojpuri has **no** statistical CCGbank (`UD_Bhojpuri-BHTB` has only `267` unique sentences, vs. tens of thousands in Hindi DT!).
7. **Generative-capacity caveat (Kuhlmann, Koller & Satta 2015; Schiffer et al. 2022):** CCG's famed equivalence to TAG/LIG (`Vijay-Shanker & Weir 1994`) relies on **specific combinatory restrictions** (`aclanthology.org/J15-2002/`), and parsing complexity is **exponential in maximum composition degree `d`** (`doi:10.1162/coli_a_00441`). Adding `>B³_×` for Bhojpuri causatives pushes directly against that boundary! Also, `E09-1053` notes CCG can produce unbounded block-degree trees outside TAG — warning that combinator freedom cuts both ways.

---

## 4. Strongest Arguments **For Displacement Calculus (`D`)** — *Plus Honest Counter-Arguments*

### Strongest Arguments FOR `D`
1. **Native discontinuity & extraction (`↑_k`, `↓_k`, `⊙_k`):** Rather than faking reordering via `2^{k-1}` type-raised verb-spine tricks, `D` models discontinuous gaps (`1`-placeholders) as **first-class logical objects** with residuated introduction/elimination rules (Morrill, Valentín & Fadda 2011, `doi:10.1007/s10849-010-9129-2`).
2. **Handles long-distance scrambling across `के:INF` natively:** Unlike `MMCCG`'s `O EXP V_inf Modal` failure, `D` withdraws `t_o` directly from inside `VP_inf` (`(S ↑_1 NP_o) ⊙_1 I`), preserving the `VP_inf` constituent without ad-hoc verb flattening!
3. **Genuine quantifier & multiple-`wh` scope ambiguity (`EV-IIT-0896`):** `((S ↑_1 NP) ↓_1 Q)` derives **both** `WH x. WH y. ask(x, y)` and `WH y. WH x. ask(x, y)` from a single lexical `के:WQ` category — whereas `MMCCG`'s `Q/×(S\×NP_s)` yielded only one scope!
4. **Superior proof theory:** Full **cut-elimination, subformula property, decidability, residuated-algebra completeness**, **proof nets** (Moot 2016, `arXiv:1606.01720`), **focalization** eliminating spurious ambiguity (Morrill & Valentín 2018), and an existing Prolog prover (`CatLog2` / `CatLog`) that has been tested on the full Montague fragment — far more mathematically airtight than `s^{2m}[ω]` + `UNIT-LL` *or* ad-hoc `MMCCG`+`E1`!
5. **Extends cleanly to anaphora/contraction:** Morrill & Valentín (2014, *JCSS* `80:390-409`) already formalize limited-contraction anaphoric logic on top of `D`, giving a principled path if `P8` confirms object-sharing (`EV-IIT-0028`) or controlled `CP S O V`!

### Honest Counter-Arguments AGAINST `D` (Do NOT Cheerlead `D`!)
1. **Still fails linear object-sharing & controlled `CP S O V` without extensions:** Pure `D` is strictly linear; neither `EV-IIT-0028` sharing nor `CP S O V` comes "for free" without contraction/higher-order types.
2. **Overgeneration risk of `(S ↑ NP) ↓ S`:** Giving *every* scrambled NP the in-situ quantifier type `(S ↑ NP) ↓ S` risks leaking postverbal/ungrammatical orders unless restricted carefully to `S / ((S ↑ NP) ⊙ I)` (which then reintroduces `VP`-lifting polymorphism for `SOIV` and `COISV`!).
3. **Computational & usability cost:** Hypersequent / proof-net search in `D` is much heavier to build, debug, and explain to Indo-Aryan field linguists than CCG trees.
4. **Non-conservativity & zero QNLP tooling:** Moot (2015, `arXiv:1506.05561`) proved `D → MILL1` is **non-conservative** (extra sequents hold in `MILL1` that fail in `D`!), **and** no `D → FHilb/lambeq` functor or compiler exists anywhere in the literature.
5. **Zero Indo-Aryan precedent found in our searches:** We found extensive CCGbank precedent (Hindi, Telugu, Turkish) and zero published `D` grammars of Bhojpuri or Hindi. (Absence ≠ impossibility — just higher risk and mentorship need!)

---

## 5. Complete Inventory of Stipulations, Lexical Exceptions & Special Rules (`MMCCG`)

Even if `MMCCG` were adopted, **all 13** of the following non-basic stipulations would be required:

1. **Non-atomic `T`-target set** (`S`, `VP`, `S\×C`, … — `2^{k-1}` targets for `k`-arg verbs to cover `k!` preverbal orders).
2. **Composition degree cap `d = 2` (ditransitive) / `d = 3` (causative)** — affecting exponential parsing bound (Schiffer et al. 2022).
3. **Separate `E1` unary extraposition rule** (`X\×Y ⇒ X/×Y` or `X/◇Y`), with unresolved choice between `E1_outer` (`8/24`, too tight) vs. `E1_any` (`10/24`) vs. `E1_post` (`15/24`, overgenerates!).
4. **Multiple `के:CP` lexical entries** (`VP_stem\⋆((S\×NP_s)/×(S\×NP_s))` for `S CP O V`/`S O CP V`/`O S CP V`; `CP_pre` for `CP S O V`; `CP_obj` for `EV-IIT-0028`; still missing `CP O S V` and switch-reference `CP`!).
5. **At least `8+` distinct syntactic `के` types** (`DOM`, `DAT`, `GEN`, `EXP`, `DAT_poss`, `CP` [×2–3], `INF`, `COP`, `PP_rel`, `WQ`) plus `का`/`क` allomorph entries.
6. **External animacy/specificity ranking layer** (replacing hard binary `anim` rejection on `EV-IIT-0769`, `EV-IIT-3867`, `EV-IIT-0047`).
7. **Idiomatic / MWE lexical entries** (`आँख_लागलि` in `EV-IIT-1635`, LVCs `बात कइलस`, `सजग कइलस`, `मार देहलस`).
8. **Upstream morphological segmenter** (splitting fused `ओकराके`, `हमनीके`, `खोलेके`; rejecting emphatic `-ए` `मालिके`/`मुल्के` and verb `लउके`; normalizing nukta `ड़`/`ड़`).
9. **Dialect parameter `d ∈ D`** over lexical paradigms (`-लस` vs. `-लक`, `खातिर`/`बदे`/`ला`, `पर`/`प`/`पै`, spoken `ने`/`को`).
10. **Theme-agreement copular/possessive frames** (`बाड़ी` in `EV-IIT-5573`; `NP_{nom}` vs. `NP_{exp}`/`NP_p` if Bhatt 2003 holds).
11. **Pro-drop lexical duplicates** (e.g., `बना_दिहलन_सऽ` without overt subject; `बोलवइनी` without overt `1sg` subject in `EV-IIT-0910`).
12. **Pragmatic/allocutive tier** for postverbal clitics (`सऽ`, `सन`, `लो`, `सभे`; `EV-IIT-1826`, `EV-BHTB-0265`).
13. **Unproven Eisner-style normal-form filter** extended to mixed Baldridge `⋆`/`◇`/`×` modalities + `>B³_×` + `E1` (to eliminate `2–16` spurious parses per sentence).

---

## 6. Adversarial Audit of the Proposed `MMCCG → DisCoCat → lambeq` Pipeline

**Key literature fact:** Yeung & Kartsaklis (2021, `arXiv:2105.07720v3`) encode **standard CCG** as a biclosed category `B` plus special boxes for crossed composition, then map `B` via a closed monoidal functor into a symmetric compact closed category (`FdVect`/`FHilb`). They explicitly note:
- Unrestricted `Swap` collapses the category (their critique of Grefenstette 2013) — grammatical restrictions must live *outside* `DisCoCat`.
- Permutation-inducing rules become redundant *"in a proper use of English"*.
- They do **not** define a functor for **Baldridge's `MMCCG` modal lattice (`⋆`/`◇`/`×`/`·`)**!

| Required Property | Preserved by `MMCCG → DisCoCat → lambeq`? | Exact Failure Mode / Loss Mechanism |
| --- | :---: | --- |
| **1. Argument identity** | **Partially (fragile)** | Distinct `λ`-variables become distinct wire connections in the diagram. **However:** (a) identical-type slots (`o, o`) contract into a multi-leg verb tensor where index permutation is unvalidated unless trained; (b) live `lambeq 0.5.0` audit (`VALIDATION_REPORT.md` §4) proved random `IQPAnsatz` tensors collapse role-reversal separability (`2/6` seeds unresolved at 4,096 shots; seed 45 `F(R, C) = 0.999998`, `0/20` reps!). |
| **2. Multiple uses of `के`** | **NO (trade-off trap)** | Baldridge's `⋆` modal locks **vanish** in `FHilb`. Either: (a) **one shared `के` tensor** collapses `DOM`/`DAT`/`GEN`/`EXP`/`CP`/`WQ` (impossible type mismatch across `N→NP`, `V→VP`, `NP\NP/NP`, `Q/(S\NP)`!), **or** (b) **`11+` separate `के` tensors** — losing the shared morphological identity of `के` and multiplying sparse low-resource parameters! |
| **3. Dative experiencers** | **Weakly / only via extra wire types** | Preserved *only* if `NP_{exp}`, `NP_p`, `NP_o`, and `NP_{poss}` are mapped to **distinct Hilbert spaces** (quadrupling noun-adjunction parameter dimensions!). Bhatt (2003)'s putative experiencer-vs-goal case contrast and theme-agreement (`बाड़ी`) are erased unless encoded in tensor indices. |
| **4. Ambiguity** | **NO (in standard `lambeq`)** | `lambeq` compiles **one diagram per sentence**. Ambiguous dual-`के` / bare-animate / `EV-IIT-0896` sentences yield `k ≥ 2` circuits. Density matrices (`CPM(FHilb)`, Piedeleu et al. 2015, referenced in `arXiv:2505.13208v1`) require **learned** parse weights `p_j` (not uniform guesses!) and square simulation cost (`2^q → 2^{2q}`). |
| **5. Discontinuous constituents** | **NO** | `MMCCG` fails `CP S O V`, `CP O Pred V`, and scrambled `O EXP V_inf Modal` **before** `DisCoCat` even runs. `DisCoCat` itself has no `1`-hole string-tuple objects (unlike `D`) — higher-order types (`ke:CP`, `>T`) produce wide, high-rank tensors/circuits expensive on NISQ simulators. |
| **6. Bhojpuri word-order variation** | **TAUTOLOGICALLY (exact same flaw as `v2`!)** | In Yeung & Kartsaklis (2021), every `>B_×` / `>B²_×` becomes a **symmetric `Swap` wire crossing** in `FHilb`. Therefore `F(R, V_i) = 1.0` holds **algebraically by symmetry of `FHilb`**, *not* because a quantum circuit discovered Bhojpuri scrambling invariance! Meanwhile `Swap` symmetry **erases** pragmatically marked word-order focus (`OISV` vs. `SIOV`, `E1`). |

*Additional engineering gap:* `lambeq` ships `BobcatParser` for **English** CCG, not Bhojpuri, and has **no** built-in Baldridge modal-slash reader. Claiming `MMCCG` gives a "plug-and-play `lambeq` pipeline" overlooks building a complete Bhojpuri segmenter + supertagger + parser + custom `TreeReader` converter from scratch.

---

## 7. Novelty Audit Against Existing CCG-DisCoCat & SOV-CCG Literature

| Potential Claim | Already Published? | Verdict |
| --- | :---: | --- |
| Mapping CCG derivations into `DisCoCat` diagrams / `lambeq` | **YES** — Yeung & Kartsaklis (2021, `arXiv:2105.07720v3`); Kartsaklis et al. (2021, `arXiv:2110.04236`); Grefenstette (2013); Maillard et al. (2014); Coecke et al. (2013, `arXiv:1302.0393`). | **NOT novel.** Must cite as foundation. |
| Building a CCG analysis/treebank for an Indic or verb-final SOV language | **YES** — Hindi CCGbank (Ambati, Deoskar & Steedman 2018, `doi:10.1007/s10579-017-9379-6`); Telugu (Kumari & Rao 2015, cited in `PMC6954025`); Turkish (Bozsahin 2002; Çakıcı 2008; CoNLL 2026 `aclanthology.org/2026.conll-main.36.pdf`). | **NOT novel as a method alone.** |
| Pregroup QNLP for a verb-final Indic language (Hindi) | **YES** — Naik et al. (2026, `arXiv:2612.30698v1/v2`, `arXiv:2607.16765`); Srivastava et al. (2023). | **NOT novel as a template.** |
| **Genuinely defensible novelty space (if validated!)** | **NO prior Bhojpuri formal grammar / CCG / `D` / `DisCoCat` paper found** in our literature search. | **Possible genuine contributions:** (1) Evidence-grounded, dialect-stratified formalization of Bhojpuri `के` (11+ uses, non-ergative alignment, `N+PL+के`, allocutives); (2) Controlled comparison showing *where* Hindi `κ_i` assumptions & `Bag-bind` break (`0/6` on `BHO-DUAL-KE` / `BHO-BARE-ANIM`); (3) Head-to-head `MMCCG` vs. `D` (+ `MILL1` audit) empirical bake-off on speaker-validated data; (4) Honest non-oracle ambiguity/shot-noise evaluation for Paper 2. |

---

## 8. Mathematical Feasibility vs. Actual Empirical Evidence

| Claim / Property | Mathematically Proven? | Tested in Our Code? | Attested in Bhojpuri Corpora? | Speaker-Confirmed (`[T4]`)? |
| --- | :---: | :---: | :---: | :---: |
| `MMCCG` (`T={S,VP}`, `deg=2`) derives `6/6` V-final ditransitives, `0/18` non-V-final | **YES** (in-memory CKY audit) | Audit snippet only (no repo parser) | Only `SOV`-dominant; `6/6` unverified | **NO (`0`)** |
| `MMCCG` (`T={S}`) derives `6/6` V-final ditransitives | **NO — DISPROVEN (`4/6`)** | Verified `SOIV`, `OSIV` fail | — | **NO (`0`)** |
| `MMCCG` `4-arg` needs `8` `T`-targets & `>B³_×` (`avg=5`, `max=16` spurious) | **YES** (in-memory CKY audit) | Audit snippet only | Rare / uncounted | **NO (`0`)** |
| `MMCCG` `ke:CP` derives `CP S O V` with subject control | **NO — DISPROVEN** | Verified `False` | `EV-IIT-0910` has pro-drop `S` | **NO (`0`)** |
| `MMCCG` derives `O EXP V_inf Modal` scrambling | **NO — DISPROVEN** | Verified `False` | Needs corpus check | **NO (`0`)** |
| `D` enjoys cut-elimination, decidability & proof nets | **YES** (Morrill et al. 2011; Moot 2016) | **NO** | — | — |
| `D → MILL1` is conservative | **NO — DISPROVEN** (Moot 2015) | — | — | — |
| `pregroup_v2` `s^{2m}[ω]` + `UNIT-LL` is sound | **NO (unproven)** | `0/30` distinct-type only | — | **NO (`0`)** |
| `Bag-bind` collapses on `BHO-DUAL-KE` & `BHO-BARE-ANIM` | **YES** (algebraic tie) | **YES** (`0/6`, `qnlp/sim_results.md`) | Constructed probes | **NO (`0`)** |
| Bhojpuri has ≥11 attested `के` uses/forms & `0` ergative `ने` in BHTB | N/A (empirical) | **YES** (`extract_evidence.py`) | **YES** (`[T1]`) | **NO (`0`)** |
| `MMCCG → DisCoCat` yields non-tautological scrambling invariance | **NO** (`Swap` makes `F=1.0` algebraic) | `lambeq 0.5.0` tested on `BHO-DAT` only | — | **NO (`0`)** |

---

## 9. How `P1–P9` Speaker Validation Could Reverse or Settle the Choice

| Validation Item (`VALIDATION_GAPS_V3.md`) | Empirical Outcome A → Favors **`MMCCG`** | Empirical Outcome B → **Reverses to `D` (or `LG` / Extensions)** |
| --- | --- | --- |
| **`P1` (`-के` subjects vs. goal; Bhatt 2003)** | Experiencer, modal & goal share one syncretic `के` pattern; zero ergative `के` agents. | Dialects split experiencer vs. goal morphosyntactically, OR modals require non-local control/raising → favors richer typed **`D`** / feature-based CTL. |
| **`P2` (Inanimate/abstract `DOM`)** | Driven by clean lexical verb class or binary `[+animate/+specific]`. | Graded pragmatic scale (`human > animate > abstract > inanimate`) → favors **probabilistic/weighted ranking layer** outside *both* `MMCCG` and `D`. |
| **`P3` (All `6` preverbal + `18` postverbal orders)** | Only `SIOV`, `ISOV`, `IOSV`, `OISV` (or `6/6` V-final) natural; postverbal `E1` degraded/rare afterthought. | Attested productive **postverbal** orders (`SOVI`, `SIVO`, `VOS`, `EV-BHTB-0117`) OR **strict subset** (e.g. `SOIV`/`OSIV` rejected too!) → if postverbal is productive, **`MMCCG`+`E1` fails** (`15/24` leak!); consider **`D`/Lambek–Grishin** or explicit linear-order constraints! |
| **`P4` (`N+PL+के` & postverbal `सऽ`/`सन`/`लो`/`सभे`)** | `N+PL+के` universal across dialects; postverbal clitics are optional pragmatic particles. | Postverbal `सभे`/`सन`/`लो` obligatorily agree with *non-adjacent* `NP_s` across intervening material → discontinuous dependency favors **`D` / morphemic CCG**! |
| **`P5` (Dual-`के` & bare-animate ambiguity)** | Disambiguated cleanly by prosody/default `SOV`; speakers pick 1 live reading. | **Both** readings genuinely live silently → strengthens **proof-net / `MILL1`** ambiguity accounting + `CPM(FHilb)` necessity in Paper 2! |
| **`P6` (`φ`-agreement dialects)** | Small, consistent dialectal paradigm splits (`-लस` vs `-लक`). | Pervasive honorific/number syncretism across dialects → morphological analyzer matters *more* than choosing `MMCCG` vs. `D`! |
| **`P7` (`ने`/`को`/`का`/`क`/`खातिर`/`बदे`/`ला`)** | `ने`/`को` strictly rejected as Hindi code-switching across dialects. | Urban contact varieties accept `ने`/`को` alongside `के` → requires **bilingual/contact-parameterized lexicon** (`d ∈ D`). |
| **`P8` (`CP` order, `CP S O V`, switch-ref & `EV-IIT-0028` sharing)** | **Decisive killer test!** If speakers reject `CP S O V` & discontinuous `O EXP V_inf Modal`, `MMCCG` survives. | **If speakers accept `CP S O V`, `O CP S V`, discontinuous `CP` object-sharing (`EV-IIT-0028`), AND `O EXP V_inf Modal`:** **`MMCCG` breaks severely — REVERSES recommendation to `D` (with `DLA` contraction if sharing is confirmed)!** |
| **`P9` (Fused `ओकराके`/`खोलेके` vs. emphatic `मालिके`/`मुल्के`)** | Clear orthographic-only fusion (space-optional). | True bound suffixation (`-के` cliticizing differently than postposition `के`) → favors **morphemic categorial grammar** (cf. Bozsahin 2002) ahead of *either* word-level `MMCCG` or `D`! |

---

## 10. Revised Recommendation

### What Changes vs. [`FORMALISM_COMPARISON_V1.md`](FORMALISM_COMPARISON_V1.md)

| Dimension | `FORMALISM_COMPARISON_V1.md` Claim | **Revised Stage 5B Position** |
| --- | --- | --- |
| **Paper 1 Primary Formalism** | "`MMCCG` is the leading provisional candidate" | **NO leading winner yet — formal tie held open between `MMCCG` and `D`.** Both fail `EV-IIT-0028` sharing & `CP S O V` in pure linear form; `MMCCG` fails `O EXP V_inf Modal` and suffers `2^{k-1}` `T`-explosion (`avg=5`, `max=16` spurious on `4-arg`), while `D` lacks Indo-Aryan precedent and QNLP tooling. |
| **`MILL1` Proof Nets** | "Reference verification lens" | **Retain** — *with explicit caveat* that `MILL1` verifies **argument bijection and true-vs-spurious ambiguity only** (not `⋆` locks or verb-finality `r_i ≤ l_v`!). |
| **`pregroup_v2` (`s^{2m}[ω]`)** | "Archive `66bea83`; retire `s^{2m}[ω]` as primary" | **Agree / reinforce.** Do not build Paper 1 on unproven `ω` + `UNIT-LL`. Keep `66bea83` immutable as baseline ablation. |
| **Paper 2 (`lambeq` / QNLP)** | "`MMCCG → DisCoCat → lambeq` is strongest bridge" | **Qualify sharply:** Only valid **if** we explicitly separate (a) **novel Bhojpuri grammar/data** from **already-published `CCG → DisCoCat`** (Yeung & Kartsaklis 2021), (b) build a **non-modal CCG** projection honestly documenting lost `⋆`/`×`/`के`/`exp`/ambiguity info, and (c) **never** present `Swap`-induced `F(R, V_i) = 1.0` as learned invariance! |
| **Immediate Next Step** | Move toward `MMCCG` design | **Do NOT design the grammar engine yet.** Execute **Stage Four `P1–P9` elicitation** (especially **`P3`, `P5`, `P8`, `P9`** — the decisive discriminator tests!), then run a tiny **30–50-sentence formal pilot** implementing minimal prototypes of `MMCCG` vs. `D` (plus `CatLog`/proof-net check) side by side. |

### Decisions That **Cannot** Yet Be Made
1. **Choosing `MMCCG` vs. `D` (vs. `Lambek–Grishin` / morphemic CCG)** — blocked until `P3`, `P4`, `P8`, and `P9` produce native-speaker judgments from `≥2` dialect regions.
2. **Word-level vs. morpheme-level tokenization** — blocked on `P9` (`-के` fusion vs. cliticization vs. emphatic `-ए`).
3. **Splitting `NP_{exp}` vs. `NP_p` vs. `NP_{poss}`** — blocked on `P1` and primary PDF verification of Bhatt (2003).
4. **Hard vs. soft `DOM` constraints** — blocked on `P2`.
5. **Exact `E1` extraposition rule** — blocked on `P3` (which non-V-final orders are grammatical vs. poetic vs. ungrammatical?).
6. **Whether `s^{2m}[ω]` is formally reducible to a standard fragment** — blocked on formal-grammar mentor review.
7. **Whether Paper 2 uses `lambeq` density matrices (`CPM(FHilb)`) vs. top-1/abstention** — blocked on `P5` (are ambiguous readings genuinely live?) and Paper 1's formalism lock.

---

## 11. Verified Primary Sources Cited in This Review

- **Ambati, B. R., Deoskar, T., & Steedman, M. (2018).** *Hindi CCGbank: A CCG treebank from the Hindi dependency treebank.* *LRE* 52(1):67–100. `https://doi.org/10.1007/s10579-017-9379-6` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC6954025/`
- **Approaches for Flexible Word Order in Turkish (2026).** *CoNLL 2026*. `https://aclanthology.org/2026.conll-main.36.pdf` *(documents Bozsahin 2000/2002, Çakıcı 2008, Kuzgun et al. 2023, and Turkish extraposition rule)*
- **Baldridge, J. (2002).** *Lexically Specified Derivational Control in Combinatory Categorial Grammar.* PhD thesis, Univ. of Edinburgh.
- **Baldridge, J., & Kruijff, G.-J. M. (2003).** *Multi-Modal Combinatory Categorial Grammar.* *EACL 2003*. `https://aclanthology.org/E03-1036/`
- **Dependency Trees and the Strong Generative Capacity of CCG (2009).** *EACL 2009*. `https://aclanthology.org/E09-1053.pdf` *(unbounded block-degree in PF-CCG)*
- **Kartsaklis, D., et al. (2021).** *lambeq: An Efficient High-Level Python Library for Quantum NLP.* `https://arxiv.org/abs/2110.04236`
- **Kuhlmann, M., Koller, A., & Satta, G. (2015).** *Lexicalization and Generative Power in CCG.* *Computational Linguistics* 41(2):187–219. `https://doi.org/10.1162/COLI_a_00219` | `https://aclanthology.org/J15-2002/`
- **Moot, R. (2015).** *Comparing and evaluating extended Lambek calculi.* `https://arxiv.org/html/1506.05561v1`
- **Moot, R. (2016).** *Proof nets for the Displacement calculus.* `https://arxiv.org/html/1606.01720v1`
- **Morrill, G., & Valentín, O. (2010).** *Displacement Calculus.* `https://arxiv.org/pdf/1004.4181`
- **Morrill, G., Valentín, O., & Fadda, M. (2011).** *The Displacement Calculus.* *JoLLI* 20(1):1–48. `https://doi.org/10.1007/s10849-010-9129-2`
- **Morrill, G., & Valentín, O. (2014).** *Displacement Logic for Anaphora.* *JCSS* 80:390–409. *(cited via `covTLGmtest151010.pdf`)*
- **Morrill, G., & Valentín, O. (2018).** *Spurious Ambiguity and Focalization.* *Computational Linguistics* 44(2):285–338. `https://direct.mit.edu/coli/article/44/2/285/1604/Spurious-Ambiguity-and-Focalization`
- **Naik et al. (2026a/b).** `https://arxiv.org/abs/2612.30698` | `https://arxiv.org/html/2612.30698v2` | `https://arxiv.org/pdf/2607.16765`
- **Non-local scrambling: the equivalence of TAG and CCG revisited (2008).** *TAG+9*. `https://aclanthology.org/W08-2306.pdf`
- **Schiffer, L. K., Kuhlmann, M., & Satta, G. (2022).** *Tractable Parsing for CCGs of Bounded Degree.* *Computational Linguistics* 48(3):593–633. `https://doi.org/10.1162/coli_a_00441` | `https://aclanthology.org/2022.cl-3.4/`
- **Slavnov, S. (2023).** *Making first order linear logic a generating grammar.* *LMCS* 19(4). `https://lmcs.episciences.org/12566`
- **Two Types of Complex Predicate Formation: Japanese Passive and Potential (2007).** *PACLIC 21*. `https://aclanthology.org/Y07-1035.pdf` *(Baldridge modal lattice `⋆/◇/×/·` & type-raising mode restriction)*
- **Yeung, R., & Kartsaklis, D. (2021).** *A CCG-Based Version of the DisCoCat Framework.* `https://arxiv.org/abs/2105.07720` | `https://arxiv.org/html/2105.07720v3` *(plus `Piedeleu et al. 2015` density-matrix ambiguity cited via `https://arxiv.org/html/2505.13208v1` and `2105.07720`)*
