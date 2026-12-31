# Mathematical Framework Comparison for Bhojpuri Computational Grammar (`FORMALISM_COMPARISON_V1`)

> **Stage Five Deliverable — Working Branch:** `evidence-v3` (baseline evidence commit `ac43c10240a19f58125499614c2a47a55d5a979c`)
>
> **Strict Status & Non-Modification Statement:**
> - **No** files in `grammar_v2/`, `scripts/`, `data/`, or `qnlp/` were modified.
> - **No** new grammar engine or quantum circuit has been implemented.
> - `main` (`f0e8ea4`) and `formal-grammar-v2` (`66bea83`) remain frozen and untouched.
> - This document is **not** committed or pushed yet; it stops here for formal review.
> - **Speaker-confirmed native-speaker validation (`[T4]`) remains `0` items.** Do not read any attested corpus sentence or proposed analysis below as speaker-confirmed grammaticality.
> - **No quantum advantage is claimed.**

---

## Epistemic Legend (Consistent with [`EVIDENCE_ANALYSIS_V3.md`](EVIDENCE_ANALYSIS_V3.md))

| Tag | Meaning |
| --- | --- |
| **`[T1 — Attested]`** | Observed verbatim in `UD_Bhojpuri-BHTB` (`CC BY-SA 4.0`), `IIT-BHU v1.3` (`CC BY-NC-SA 4.0`), or `BHLTR` (`CC BY-NC-SA 4.0`) via [`evidence_v3/extract_evidence.py`](evidence_v3/extract_evidence.py). **Attestation ≠ proof of grammaticality** (corpora contain Hindi interference, MT artifacts, typos, and UD/chunker errors). |
| **`[T2 — Proposed]`** | Analytical hypothesis proposed by this project (unvalidated). |
| **`[T3 — Literature]`** | Reported in cited published grammar or peer-reviewed paper / verified preprint. |
| **`[T4 — Speaker-confirmed]`** | Validated by independent native Bhojpuri speakers (**currently `0` items — Stage Four not yet run**). |
| **`[T5 — Uncertain/Disputed]`** | Ambiguous, rare, heuristic-noisy, or dialect-conditioned pending Stage Four elicitation. |

---

## 1. Executive Summary

We are choosing the mathematical foundation for **two linked research contributions**:
- **Paper 1:** A formally sound, computationally executable, evidence-grounded grammar of Bhojpuri (capturing case syncretism of `के`, argument structure, word-order flexibility, agreement, non-nominative subjects, conjunctive participles, and dialect variation).
- **Paper 2:** Controlled compositional Quantum NLP (QNLP) built on top of Paper 1's grammar, evaluated against matched classical baselines on non-oracle parsed inputs (zero premature quantum-advantage claims).

Before writing any new grammar code, we compare four mathematical approaches against **ten Bhojpuri diagnostic phenomena** drawn from `evidence_v3` and existing audited baselines:

1. **Pregroup Grammar** (free pregroup calculus, cyclic/precyclic extensions, and our scope-indexed `grammar_v2/pregroup_v2.py` prototype).
2. **Displacement Calculus (`D`)** (Morrill, Valentín & Fadda 2011).
3. **Multimodal Combinatory Categorial Grammar (`MMCCG`)** (Baldridge 2002; Baldridge & Kruijff 2003; Hindi precedent in Ambati, Deoskar & Steedman 2018).
4. **First-Order Multiplicative Intuitionistic Linear Logic (`MILL1`) & Proof Nets** — **crucial theoretical distinction:** `MILL1` is *principally a proof-theoretic foundation and potential common meta-representation* into which other categorial systems translate (Lambek `L` conservatively; `D` non-conservatively — Moot 2015; Slavnov 2023). It is **not** automatically a directly equivalent parsing grammar architecture to `MMCCG` or Pregroup Grammar, and unrestricted string `MILL1` grammars are NP-complete and closed under intersection (Moot 2014; ICALP 2025 `arXiv:2502.05816`).

### Bottom-Line Assessment
- **There is NO *proven* winner yet**, because Stage Four native-speaker validation (`[T4] = 0`) and formal-grammar mentor review have not occurred.
- **Leading candidate (pending Stage Four + mentor review):** **`MMCCG` as the primary executable formalism for Paper 1**, cross-verified on a small core subset by **`MILL1` proof nets** as a reference verification lens — with **`Displacement Calculus (D)`** retained as the explicit fallback if Stage Four reveals pervasive discontinuous `CP`s or non-local extraction beyond bounded `MMCCG` composition.
- **Disposition of `grammar_v2`'s scope-indexed `s^{2m}[ω]` pregroup:** **Archive as an immutable diagnostic baseline** (`formal-grammar-v2`, commit `66bea83`), **retire `s^{2m}[ω]` as the primary Paper 1 calculus** (due to unproven soundness of `ω` and `UNIT-LL`, plus 5 audited implementation bugs in [`ADVERSARIAL_AUDIT_V2.md`](ADVERSARIAL_AUDIT_V2.md)).
- **Strongest bridge to Paper 2:** `MMCCG` has an established, published categorical semantics in `FHilb` via **`CCG → DisCoCat`** (Yeung & Kartsaklis 2021, `arXiv:2105.07720`) implemented directly inside **`lambeq`** (Kartsaklis et al. 2021, `arXiv:2110.04236`), though **important information loss** and **ambiguity-to-circuit** challenges remain (Section 7).

---

## 2. Grounding in Existing Project Artifacts (Stage Five, Task 1)

This comparison synthesizes the audited state of branch `evidence-v3` (`ac43c10`) without altering any source artifact:

| Source Document | Verified Finding / Baseline Fact Used Here |
| --- | --- |
| [`ADVERSARIAL_AUDIT_V2.md`](ADVERSARIAL_AUDIT_V2.md) + [`grammar_v2/pregroup_v2.py`](grammar_v2/pregroup_v2.py) | `pregroup_v2.py` eliminated v1's `itertools.permutations` shortcut (`0/30` mismatches on distinct-type permutations), **but** has 5 structural bugs/limitations verified directly in code: **(1)** silent dict overwrite on repeated slot types (`roles = {slot_role: block_by_id[bid].surface ...}` at **`pregroup_v2.py:551`** [cited as `541` in the earlier audit]); **(2)** silent dropping of `CP` and `ADV` (`if b.role_kind in ("ADV", "CP"): continue` at **`pregroup_v2.py:473`** [cited as `470`]); **(3)** `owners` stack stores `a.base` string rather than `(a.base, a.ref_id)` (**`pregroup_v2.py:637`**); **(4)** over-strict binary `anim` / `check_selectional_gen` (rejects corpus seed `EV-IIT-0047` `बाप पान के बीड़ा थम्हवलन ।`); **(5)** BFS caps (`len(nxt) > 10`, `max_states=15000`), last-branch `failure_reason` masking, and non-recursive `Stage-1` `GEN`. |
| [`grammar_v2/lexicon_v2.py`](grammar_v2/lexicon_v2.py) | Static single-dialect lexicon (~30 nouns, ~15 verbs) with only 5 `के` types (`DOM`, `DAT`, `GEN`, `EXP`, `CP`). `heldout_constructed` (`n=26`) reuses this closed lexicon (`16/16` cov, `0/10` FA for `bho_poly_ke+anim`; `1/10` FA without `+anim`; `2/10` FA with `E1=True`; `0/16` `hindi_karaka`). Unseen authentic corpus (`n=20`) yields **`0/20` (`83.5%` token OOV)**. |
| [`FORMAL_GRAMMAR_SPEC.md`](FORMAL_GRAMMAR_SPEC.md), [`PRECYCLIC_RULES.md`](PRECYCLIC_RULES.md), [`MATHEMATICAL_DERIVATIONS.md`](MATHEMATICAL_DERIVATIONS.md) | Documents `R1–R4`, `E1`, `s^{2m}[ω]` counterexamples (unrestricted D&S Eqs. 7–8 leak `SVO*`/`SOVI*`; unscoped `s^{2m}` leaks `6/24` ditransitives), and machine-verified proof traces (`OISV`, `SOIV`, `OSIV`, `IOSV`, dual-`के`, Saran `N+PL+के`, scrambled `EXP`). |
| [`RESOURCE_INVENTORY.md`](RESOURCE_INVENTORY.md) & [`evidence_v3/LICENSE_EVIDENCE_V3.md`](evidence_v3/LICENSE_EVIDENCE_V3.md) | Deduped corpora: `UD_Bhojpuri-BHTB` (`357 → 267` unique, `CC BY-SA 4.0`, committed CSV), `IIT-BHU v1.3` (`7,804 → 6,332` unique excl. `doc_seq=18`, `5,588` extracted, `CC BY-NC-SA 4.0`, local-only), `BHLTR` (`29,749 → 28,606` unique, `17,688` extracted, `CC BY-NC-SA 4.0`, local-only). `LDC-IL` 2026 Bhojpuri parallel corpus (`5,332` sents / `159` categories, CIIL Mysore) is restricted/copyright and **not** downloaded. `13` exact overlaps exist between `IIT-BHU` and `BHLTR` (mostly short tokens). |
| [`EVIDENCE_ANALYSIS_V3.md`](EVIDENCE_ANALYSIS_V3.md) | Documents **≥11 distinct attested uses/forms of `के`** (incl. missing `के:WQ` *"who"*, `के:INF`, `के:COP`, relational PP, dative-possessive, fused orthography, and emphatic `-ए` false positives), `0` ergative `ने`-agents in BHTB (only `EV-BHTB-0026` verbatim Hindi), `965` `BHLTR` `का` = `"what"` false positives, `PL_before_ke` supported on inspected hits (`ke_before_PL` were `[N1 के] + लोग`), and inanimate/abstract DOM & agents. |
| [`VALIDATION_GAPS_V3.md`](VALIDATION_GAPS_V3.md) | Defines 9 targeted Stage Four native-speaker validation priorities (`P1–P9`) for `4–6` speakers across `≥2` dialects (`Saran`, `Western/Purvanchal`, `Northern`, `Bara–Parsa`). |
| [`qnlp/sim_results.md`](qnlp/sim_results.md) & [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md) | Separates **tautological toy simulator** (`oracle roles` + `SWAP · SWAP⁻¹ = I` + `CZ`/verb cancellation making `HI-DAT == BHO-DAT == 0.5697`), **classical `Bag-bind`** (`6/6` on `HI-DAT`/`BHO-DAT` vs. **`0/6` on `BHO-DUAL-KE` and `BHO-BARE-ANIM`**), and **live `lambeq 0.5.0` execution** (`BHO-DAT` compiles to `cod = s`, `F(R, V3) = 1.0` via symmetric `Swap`, yet **`2/6` seeds remain unresolved even at 4,096 shots**, e.g. seed 45 `F(R, C) = 0.999998`, `0/20` reps). |

---

## 3. Theoretical Literature Context & Verified Primary Sources

- **Pregroup Grammars & Precyclicity:** Introduced by Lambek (1999) as partially ordered monoids with left/right adjoints; extended with cyclic/precyclic rules for freer word order by Casadio & Sadrzadeh (2011, 2014 [Sanskrit]) and adapted to Pāṇinian kāraka-typed Hindi by Debnath & Shrivastava (2019, *NAACL-HLT SRW*, pp. 125–135; 2023, *JoLLI* `doi:10.1007/s10849-023-09404-2`). Recent Hindi QNLP pregroup work (Naik et al. 2026, `arXiv:2612.30698v1/v2`) notes both that plain pregroups yield nested planar reductions on verb-final Hindi and that Yeung & Kartsaklis (2021) flag pregroup permutation rules as awkward relative to CCG.
- **Displacement Calculus (`D`):** Morrill, Valentín & Fadda (2011, *JoLLI* `doi:10.1007/s10849-010-9129-2`; earlier `arXiv:1004.4181`) generalize the associative Lambek calculus `L` with sorted discontinuous tuples punctuated by separator `1` and residuated wrapping connectives `{↑_k, ⊙_k, ↓_k, J}`, preserving cut-elimination, decidability, and Curry–Howard `λ`-semantics. Proof nets are developed in Moot (2016, `arXiv:1606.01720`); focalized theorem proving appears in Morrill & Valentín (2018, *CL* 44(2):285–338).
- **Multimodal Combinatory Categorial Grammar (`MMCCG`):** Steedman (2000), Baldridge (2002), and Baldridge & Kruijff (2003, *EACL*, `aclanthology.org/E03-1036`) replace ad-hoc rule constraints with lexically specified slash modalities (`⋆`, `◇`, `×`, `·`). Polynomial parsing for bounded composition degree `d` is proven by Schiffer, Kuhlmann & Satta (2022, *CL* `doi:10.1162/coli_a_00441`). Crucially for Indo-Aryan SOV languages, **Hindi CCGbank** (Ambati, Deoskar & Steedman 2018, *LRE* `doi:10.1007/s10579-017-9379-6`) establishes a peer-reviewed precedent for CCG categories over postpositional SOV syntax.
- **First-Order Linear Logic (`MILL1`) & Proof Nets:** Moot & Piazza (2001, *JoLLI* 10(2):211–232) embed `L` conservatively into `MILL1` via binary string-boundary predicates `p(l, r)`. Moot (2014a/b; 2015, `arXiv:1506.05561`) extends the lens to `ACG`, `HTLCG`, and `D` — **crucially proving the embedding of `D` into `MILL1` is *non-conservative***. Slavnov (2023, *LMCS* 19(4), `lmcs.episciences.org/12566`, `arXiv:2206.08955v5`) isolates the linguistically well-formed fragment as the Extended Tensor Type Calculus (`ETTC`). Complexity-wise, string `MILL1` grammars are **much stronger than `L`**, generating non-semilinear and NP-complete languages closed under intersection (ICALP 2025, `arXiv:2502.05816`).
- **Categorical & Quantum Compositional Semantics:** Coecke, Sadrzadeh & Clark (2010, `arXiv:1003.4394`) and Coecke, Grefenstette & Sadrzadeh (2013, `arXiv:1302.0393`) map pregroups and Lambek calculi into compact closed categories (`FHilb`). Yeung & Kartsaklis (2021, `arXiv:2105.07720`) formalize the **`CCG → DisCoCat`** functor used inside **`lambeq`** (Kartsaklis et al. 2021, `arXiv:2110.04236`), while Lorenz et al. (2023, *JAIR* 76:1305–1342, `arXiv:2102.12846`) document NISQ-scale QNLP execution. Wijnholds & Sadrzadeh (2022/2023, *Compositionality*) treat a **relevant** modality `!L*` (parasitic gaps / controlled duplication) in vector spaces — relevant to object sharing, though *not* full `D`.
- **Bhojpuri Descriptive & Computational Anchors:** Shukla (1981), Ojha (2019, `arXiv:1905.02239`), Ojha & Zeman (2020, `aclanthology.org/2020.wildre-1.7/`), Ojha et al. (2021, `arXiv:2004.13945v2`), Thakur Lohar (2020/2021 Bara–Parsa Bhojpuri), *MRR Journal* (2026 Saran plural/honorific study), Bhatt (2003, MIT 24.956 handout — *exact Bhojpuri/Magahi case claim still flagged for primary PDF verification!*), and ACL 2024 MWE Workshop (`2024.mwe-1.21`, South Asian LVCs).

---

## 4. Deep Framework Analyses (Stage Five, Task 2)

### A. Framework 1 — Pregroup Grammar & Scope-Indexed `grammar_v2`

- **Foundations:** A free pregroup $(P, \cdot, 1, \le, (-)^l, (-)^r)$ generated by a poset $(B, \le)$ enforces $x^l x \le 1 \le x x^l$ and $x x^r \le 1 \le x^r x$, yielding confluent adjacent contraction $x^{(k)} x^{(k+1)} \le 1$ (decidable in polynomial time for pure free pregroups; Lambek 1999).
- **Cyclic/precyclic extensions:** Because pure pregroups are context-free and cannot derive scrambled `OSV` without extra rules, Casadio & Sadrzadeh (2011, 2014) and Debnath & Shrivastava (2019 Eqs. 7–8) add double-adjoint moves:
  - `(;ll)`: $a\,b \mapsto b\,a^{ll}$ (special case $p^r q \le q p^l$)
  - `(;rr)`: $a\,b \mapsto b^{rr}\,a$ (special case $q p^l \le p^r q$)
- **Scope-indexed `pregroup_v2.py`:** Unrestricted Eqs. (7)–(8) overgenerate `SVO*`/`SOVI*` and unscoped $s^{2m}$ leaks `6/24` ditransitives (`PRECYCLIC_RULES.md` §2). Therefore `pregroup_v2.py` adds four non-Lambek stipulations: `R1` (Stage-1 constituent lock), `R2a/R2b` (verb-spine vs. bare-argument purity), `R3a/R3b` (dynamic **wrap-owner stack** $s^{2m}[\omega]$), and `R4` (`UNIT-LL`: $s^{2m}[\,] \mapsto s^{2m-2}[\,]$), plus optional `E1` extraposition (`12/24` ditransitive orders).
- **Unresolved soundness questions:** (i) No proof exists that $s^{2m}[\omega]$ reduces to a standard Lambek/rigid calculus without dynamic stacks; (ii) `UNIT-LL` ($s^{rr} \to s$) is invalid in pure free pregroups ($s^{rr} \neq s$); (iii) completeness of `max_adjoint_level = 4` is unproven for arity $\ge 4$; (iv) **5 concrete code bugs** (`pregroup_v2.py:473, 551, 637`, etc.) violate unique argument identity and drop `CP`/`ADV`.
- **Compact closed / DisCoCat compatibility:** *Pure* free pregroups are literally rigid (non-symmetric compact closed) categories and compile directly to `FHilb`/`DisCoCat`. `grammar_v2`'s `ω` stack and `UNIT-LL` **break** that direct functor unless collapsed into symmetric `Swap` gates.

### B. Framework 2 — Displacement Calculus (`D`)

- **Foundations:** Extends the associative Lambek calculus `L` over strings containing a distinguished placeholder **`1`** (separator). The **sort** $i \in \mathbb{N}$ of a type is its number of `1`-holes (punctuating a tuple into $i+1$ continuous segments). Following Morrill & Valentín (`arXiv:1004.4181`, Eq. 2) and Morrill, Valentín & Fadda (2011):
  - Continuous connectives: $F_j := F_i \backslash F_{i+j}$ (under), $F_i := F_{i+j} / F_j$ (over), $F_{i+j} := F_i \bullet F_j$ (product), $F_0 := I$ (empty continuous unit).
  - Discontinuous connectives ($1 \le k \le i+1$): $F_j := F_{i+1} \downarrow_k F_{i+j}$ (infix), $F_{i+1} := F_{i+j} \uparrow_k F_j$ (extract/circumfix), $F_{i+j} := F_{i+1} \odot_k F_j$ (intercalation/discontinuous product), $F_1 := J$ (discontinuous unit).
  - *Sort-hygiene check (crucial!):* Because `S ↑_1 NP` has **sort `1`** while `S` has **sort `0`**, a continuous filler taking a gapped clause on its right **must** close the gap with `⊙_1 I` (plugging the empty string `Λ : I` into `1`), giving **`S / ((S ↑_1 NP) ⊙_1 I)`** (`F_0 / F_0 = F_0`) — mirroring Morrill's relative pronoun `that : (CN\CN)/((S↑N)⊙I)`. Writing `S / (S ↑_1 NP)` would be **ill-sorted**!
- **Argument identity & word order:** Intuitionistic sequent calculus enjoys **cut-elimination, subformula property, decidability**, and **direct Curry–Howard `λ`-semantics** — every withdrawn hypothesis $t_k$ maps to a distinct `λ`-variable (zero overwrite!). Both canonical `SIOV` and discontinuous/in-situ constructions (`someone : (S ↑ N) ↓ S`) derive cleanly, *but* care is required: allowing `(S ↑ NP) ↓ S` over a free-gap base risks overgeneration, whereas restricting to `S / ((S ↑ NP) ⊙ I)` handles left-peripheral fronting (and `VP`-level lifting handles medial `SOIV`!) while keeping `SVO` blocked if verbs take only `\`.
- **Postpositions & `CP`s:** Postpositions are continuous `NP \ NP_role` (`⋆`/bracket modality `□⁻¹` prevents internal splitting of `N + PL` — Morrill 2014/2015). Discontinuous `CP`s (`राम [लूटि के] ...`) use `↓_1` infixation naturally without dropping the `CP`. *Limit:* **sharing one overt NP between `CP` and main verb** (as in `EV-IIT-0028`) still requires lexicalized sharing or a contraction/relevant modality, because `D` is strictly linear.
- **Categorical / QNLP translation:** `D` is a residuated displacement algebra / multicategorical logic — **not** a compact closed category. No `D → lambeq` compiler exists, and `D`'s embedding into `MILL1` is *non-conservative* (Moot 2015).

### C. Framework 3 — Multimodal Combinatory Categorial Grammar (`MMCCG`)

- **Foundations:** Lexicalized grammar pushing language-specific word order into the lexicon, governed by **Baldridge's (2002) resource-sensitive slash modalities** (Baldridge & Kruijff 2003):
  - `⋆` (**non-associative, locked**): application (`>`, `<`) **only** — prevents splitting postpositional phrases, `N+PL`, `GEN`, `के:INF`, and `V_stem+के:CP`.
  - `◇` (**associative, harmonic**): enables harmonic composition (`>B`, `<B`).
  - `×` (**permutative, crossed**): enables crossed composition (`>B_×`: `X /× Y   Y \× Z ⇒ X \× Z`; degree-2 `>B²_×`: `X /× Y   (Y \× Z₁) \× Z₂ ⇒ (X \× Z₁) \× Z₂`).
  - `·` (**unrestricted**).
- **Key Bhojpuri design principle (mirroring Hindi CCGbank, Ambati et al. 2018):** Finite verbs take **backward-only** permutative slashes (`\×`), e.g. `देलस : ((S\×NP_3nh)\×NP_p)\×NP_o`, and postpositions carry locked `\⋆` slashes. Forward type-raising (`>T: X ⇒ T /× (T \× X)`) + `>B_×` / `>B²_×` derive preverbal scrambled orders while **strictly blocking postverbal `SVO`/`VSO`/`VOS`** unless an explicit marked unary extraposition rule (`E1: X \× Y ⇒ X /◇ Y`) is enabled.
- **Argument identity & semantics:** Every rule carries a synchronous `λ`-calculus term (`>`, `<`, `>T`, `>B_×`, `>B²_×`), guaranteeing **unique argument identity** with zero overwrite.
- **Parsing & supertagging:** With composition degree fixed (`d = 2` covers ditransitives; `d = 3` covers 4-argument causatives), parsing is **polynomial time** (Schiffer, Kuhlmann & Satta 2022, *CL* 48(3):593–633, `doi:10.1162/coli_a_00441`), using CKY chart parsing + Eisner normal form to eliminate spurious ambiguity — directly compatible with modern constructive CCG supertaggers (e.g., `aclanthology.org/2023.clasp-1.13`) once Bhojpuri training data exists.
- **Categorical / QNLP compatibility:** **Direct.** Yeung & Kartsaklis (2021, `arXiv:2105.07720`) map CCG trees to `DisCoCat` diagrams (`>`/`<` → cups, `>B_×` → `Swap` in symmetric compact closed `FHilb`), forming the basis of **`lambeq`** (Kartsaklis et al. 2021).

### D. Framework 4 — `MILL1` Linear Logic & Proof Nets *(Proof-Theoretic Foundation, Not Peer Parser)*

- **Crucial methodological role:** **`MILL1` is a *meta-logic / proof-theoretic foundation*, NOT a drop-in peer equivalent to `MMCCG` or Pregroup Grammar.** As Moot & Piazza (2001), Moot (2014a/b, 2015), and Slavnov (2023) establish, `L` embeds conservatively into `MILL1`, while `ACG`, `HTLCG`, and (non-conservatively) `D` all receive surface translations into `MILL1` — making `MILL1` ideal as a **common reference representation and soundness/ambiguity audit lens** across candidate grammars.
- **Foundations:** Replaces directional slashes with **commutative linear implication (`⊸`) and tensor (`⊗`)** over binary string-boundary predicates `p(l, r)` bound by first-order quantifiers `∀, ∃`:
  - `A / B ↦ ∀x. B(r, x) ⊸ A(l, x)` | `B \ A ↦ ∀x. B(x, l) ⊸ A(x, r)`.
  - A **proof net** pairs positive/negative atomic formulas via **axiom links** (exact 1-to-1 bijection between every argument occurrence and consuming slot!), verified by the **Danos–Regnier (`DR`)** acyclicity + connectedness criterion. **Spurious ambiguity disappears entirely**: equivalent rule orderings collapse to the same graph.
- **Critical caveat (why NOT use raw `MILL1` as the Paper 1 parser):**
  1. Pure `MILL1` checks **boundary equality** (`x = x`), **not linear inequality** (`r_i ≤ l_v`). Encoding Bhojpuri verb-finality without `SVO` leaks requires an **external order-constraint store** ($r_{\text{arg}} \le l_v$) or moving to Slavnov's (2023) geometric `ETTC`.
  2. Standard `MILL1` proof search is **NP-complete**, and string `MILL1` grammars generate an over-expressive class (closed under intersection, containing non-semilinear and NP-complete languages; ICALP 2025 `arXiv:2502.05816`).
  3. **Resource-sensitivity limit:** Just like `D` and `MMCCG`, pure `MILL1` forbids consuming a single overt NP twice without adding the exponential `!` (or a relevant contraction modality).
- **QNLP relation:** Propositional proof-net axiom links mirror `FHilb` cups closely, **but** no `MILL1 → lambeq` compiler exists, and first-order boundary variables / inequality stores do not natively compile to qubits.

---

## 5. Worked Bhojpuri Diagnostics — 10 Phenomena (Stage Five, Task 3)

Every diagnostic below uses verified `evidence_v3` IDs (or explicitly marked constructed probes from `grammar_v2`/`VALIDATION_GAPS_V3.md`). **Speaker-confirmed status (`[T4]`) is `0` for all 10.**

### Diagnostic 1 — Multifunctional `के` (Including `के:WQ` *"who"* & Copular `के`)
- **Evidence & source:**
  - `EV-IIT-0896` (`IIT-BHU v1.3`, `doc_seq=4 lines=29853-29873`): `जीत गइला पर केकरा के ; के पूछेला ।` (*"After winning, who asks after whom?"*) **`[T1]`**
  - `EV-IIT-0075` (`doc_seq=1 lines=2374-2385`): `के करी बिआह ?` (*"Who will marry?"*) **`[T1]`**
  - `EV-IIT-0055` (`doc_seq=1 lines=1808-1818`): `”ई राधा के हऽ ?` (*"Whose is this / is this Radha's?"*) **`[T1]`**
  - `EV-IIT-0843` (`doc_seq=4 lines=28459-28473`): `मैनेजर साहेब त मेरठ के हउंए ।` (*"Manager saheb is from Meerut."*) **`[T1]`**
  - `EV-IIT-0733` (`doc_seq=3 lines=25699-25713`): `खाली हरमुनियवे टोटल साढ़े पाँच हजार के हवे ।` (*"The harmonium alone is worth 5,500."*) **`[T1]`**
  - `EV-IIT-0294` (`doc_seq=1 lines=9310-9348`): `बचऊ महराज लँगोट के पक्का रहलन …` (*"quality/attribute of"*) **`[T1]`**
- **Focus derivation (`केकरा के ; के पूछेला` — core clause):**
  - **Pregroup (`v2`):** **Cannot derive.** `के:WQ` and `के:COP` do not exist in `lexicon_v2.py` (only 5 `के` types).
  - **Displacement Calculus (`D`):**
    - `केकरा के : NP_o` (`whom`), `पूछेला : NP_o \ (NP_s \ S)` (`λo.λs. ask(s,o)`), and in-situ `के:WQ : (S ↑_1 NP_s) ↓_1 Q` (`F_1 ↓_1 F_0 = F_0`, `λP. WH x. P(x)`):
      1. `केकरा के:NP_o`, `t_s:NP_s`, `पूछेला:NP_o\(NP_s\S)` — note `केकरा के` must precede `t_s`, so lift `केकरा के` to `S/((S↑_1 NP_o)⊙_1 I)`:
         - `t_s + t_o + पूछेला : S` $\xrightarrow{\uparrow_1 t_o,\, \odot_1 I}$ `t_s + पूछेला : (S↑_1 NP_o)⊙_1 I` $\xrightarrow{/E}$ `केकरा के + t_s + पूछेला : S`.
      2. Abstract `t_s : NP_s` (`↑_1`): `केकरा के + 1 + पूछेला : S ↑_1 NP_s` (`λt_s. ask(t_s, whom)`).
      3. Plug `के:WQ : (S ↑_1 NP_s) ↓_1 Q` via `↓_1 E`: **`केकरा के + के + पूछेला : Q`** (`WH x. WH y. ask(x, y)`). *(If `केकरा के` also takes wide scope via `(S↑NP_o)↓Q` vs. `(Q↑NP_o)↓Q`, **both** `WH` scope orders derive!)*
  - **`MMCCG`:**
    - `केकरा के : NP_o`, `के:WQ : NP_{wh,s}`, `पूछेला : (Q \× NP_{wh,s}) \× NP_o` *(alternate lexicalization: `के:WQ` directly introduces `Q` via `>T` with `T = Q`!)*:
      ```text
      केकरा के     के                              पूछेला
      NP_o         NP_{wh,s}                       (Q\×NP_{wh,s})\×NP_o
                   ------------------>T (T=Q)      --------------------
                   Q/×(Q\×NP_{wh,s})
                   ---------------------------------------------------->B×
                   Q\×NP_o   [λo. WH x. ask(x, o)]
      -----------------------------------------------------------------<
      Q   [WH y. WH x. ask(x, y)]
      ```
    - Copular `के` (`EV-IIT-0055/0843/0733`): `के:COP : NP \⋆ Pred_{के}` + `हऽ/हउंए/हवे : (S \× NP_s) \× Pred_{के}`. *(Semantic sub-sense — origin/price/possession/quality — stays in the lexical vector/gloss, not bloated into 4 separate syntactic types unless syntax demands it.)*
  - **`MILL1` proof net (core span `[0,4]` = `केकरा के[0,2]`, `के[2,3]`, `पूछेला[3,4]`):**
    - `केकरा के`: `o(0,2)` (with `WH` semantic variable `y`).
    - `के_WQ` at `[2,3]`: `∀l_s, r_s. (n_s(2,3) ⊸ s(l_s, r_s)) ⊸ q(l_s, r_s)`.
    - `पूछेला` at `[3,4]`: `∀u,v,x,y. (n_s(u,v) ⊗ o(x,y)) ⊸ s(span)` *(note: span bookkeeping requires explicit interval `min/max` constraint outside pure equality unification!)*.
    - Axiom links pair `o(0,2) ↔ o(x,y)` and hypothetical `n_s(2,3) ↔ n_s(u,v)` → `q(0,4)`.
- **Argument identity:** Preserved in `D`, `MMCCG`, `MILL1` (separate `x` = asker, `y` = asked). Fails in `v2`.
- **Ambiguity:** `के` in `EV-IIT-0896` is homographic between case-marker `के` (postposition on `केकरा`) and bare pronoun `के` (*"who"*); `;` punctuation signals prosodic pause in the raw literary text.
- **Speaker validation needed:** `[T5]` Confirm whether `केकरा के` + `के` requires a pause, whether `के` interrogative can scramble postverbally (`EV-IIT-0075` `के करी बिआह ?` is verb-medial!), and distinguish syntactic vs. semantic sub-types of copular `के` (`P1/P5` in `VALIDATION_GAPS_V3.md`).

### Diagnostic 2 — Multiple Arguments with Identical Grammatical Types (`o, o`)
- **Evidence & source:** `EV-IIT-0028` (`IIT-BHU v1.3`, `doc_seq=1 lines=998-1016`): `हमरा के लूटि के कंगाल बना दिहलन सऽ ।` (*"[They] looted me and made me bankrupt."*) **`[T1]`**. *(Also constructed probe `A_obj B_obj V_oo` from `ADVERSARIAL_AUDIT_V2.md` Probe 2.)*
- **Derivations (showing both distinct-role typing AND object-sharing limitation):**
  - **Pregroup (`v2`):** **PASS — BUT SILENTLY CORRUPTS OUTPUT.** Stage 1 drops `लूटि के` (`cp`), Stage 2 reduces `o · o · o^r · o^r · s → s` with `stage2_wire_count = 2`, yet **`pregroup_v2.py:551`** outputs `roles = {'o': 'हमरा के'}`, **deleting `कंगाल`!**
  - **Displacement Calculus (`D`):** Assigning `बना दिहलन सऽ : NP_{pred} \ (NP_o \ S)` (or even two identical-name types `NP_o \ (NP_o \ S)` with `λo_2.λo_1. make(pro_{3pl}, o_1, o_2)`): `हमरा के` binds `o_1`, `कंगाल` binds `o_2` — **zero overwrite**. *Honest gap:* **sharing `हमरा के` with `लूटि के` (`loot(pro, me) ∧ make(pro, me, bankrupt)`)** violates linear single-use unless `लूटि के` takes a **higher-order object-sharing type** `(NP_o \ S) / (NP_o \ S)` (`λP.λx. loot(pro, x) ∧ P(x)`, combining to the right with `कंगाल बना दिहलन सऽ : NP_o \ S` and then to the left with `हमरा के : NP_o`) or a relevant modality `!`.
  - **`MMCCG`:** `कंगाल : NP_{pred}` + `बना दिहलन सऽ : (S \× NP_o) \× NP_{pred}` **`<`** ⇒ `S \× NP_o` (`λx. make(pro, x, bankrupt)`); `हमरा के : NP_o` + result **`<`** ⇒ `S` (`make(pro, me, bankrupt)`). Identical-type `o, o` still keeps distinct `λ`-variables (`λy.λx.`). Because `कंगाल` sits between `लूटि के` and `बना दिहलन सऽ`, sharing `हमरा के` across both predicates is derivable via a higher-order object-sharing entry `लूटि के : (S \× NP_o) /× (S \× NP_o)` (`λP.λx. loot(pro, x) ∧ P(x)`): `लूटि के` + `(कंगाल बना दिहलन सऽ) : S \× NP_o` **`>`** ⇒ `S \× NP_o`, then `हमरा के : NP_o` **`<`** ⇒ `S` (`loot(pro, me) ∧ make(pro, me, bankrupt)`). *(More distant/discontinuous sharing would still require higher-order lifting or a relevant modality `!`.)*
  - **`MILL1` proof net:** Span `हमरा के[0,2]`, `लूटि के[2,4]`, `कंगाल[4,5]`, `बना दिहलन सऽ[5,6]`. Two disjoint axiom links: `o(0,2) ↔ o_1(l_1,r_1)` and `o(4,5) ↔ o_2(l_2,r_2)`. **Literally cannot overwrite** because they are separate edges in the graph. *(Sharing `हमरा के[0,2]` with `लूटि के[2,4]` without higher-order `के_CP` violates linear resource counting — needs `!` bang / relevant contraction.)*
- **Argument identity:** **FAIL** in `v2`; **PASS** in `D`, `MMCCG`, `MILL1`.
- **Speaker validation needed:** `[T5]` Confirm whether `हमरा के` is obligatorily shared across `लूटि के` and `बना दिहलन सऽ` (vs. pro-dropped object on `लूटि के`), and confirm the exact role of postverbal `सऽ` (plural/allocutive clitic, `P4/P8`).

### Diagnostic 3 — Inanimate & Abstract Objects (`DOM`) and Inanimate Agents
- **Evidence & source (`IIT-BHU v1.3`, all `[T1]`):**
  - `EV-IIT-0769` (`doc_seq=3 lines=26527-26543`): `भाड़ा के लेके ढेर घींचउअल भइल ।` (*"There was much haggling over the fare."*) — inanimate `DOM` with `लेके`.
  - `EV-IIT-0047` (`doc_seq=1 lines=1619-1632`): `बाप पान के बीड़ा थम्हवलन ।` (*"Father handed over the betel quid."*) — inanimate possessor `पान`.
  - `EV-IIT-3732` (`doc_seq=13 lines=133727-133744`): `बेटा के इयाद सबितरी के सजग कइलस ।` (*"Memory of her son made Savitri alert."*) — abstract agent `इयाद`.
  - `EV-IIT-3867` (`doc_seq=13 lines=138412-138428`): `प्रकृति के अप्रतिम सौदर्य मन के मोह लेता ।` (*"Nature's unmatched beauty captivates the mind."*) — abstract agent `सौदर्य` + abstract `DOM` `मन के`!
  - `EV-IIT-5271` (`doc_seq=16 lines=186084-186101`): `टायफायड में हमरा के लकवा मार देहलस ।` (*"In typhoid, paralysis struck me."*) — inanimate/disease agent `लकवा`.
  - *(Also `BHO-034` `कर्जा के निपटावल गइल` cited in `EVIDENCE_ANALYSIS_V3.md` `[T1]`.)*
- **Framework behavior:**
  - **Pregroup (`v2`):** **Over-rejects.** `ke:DOM` hard-blocks inanimate nouns (`*भाड़ा के`, `*मन के`), `check_selectional_gen=True` rejects `EV-IIT-0047` (`पान के बीड़ा`, masked as `cp_marker_on_noun:पान_के`), and `require_animate_agent=True` rejects `EV-IIT-3732/3867/5271`.
  - **`D`, `MMCCG`, `MILL1`:** None of the three forces binary `anim` into the calculus itself. Syntactically, `के:DOM` derives `NP_o` for `मन के` / `भाड़ा के` / `सबितरी के`, and `बेटा के इयाद` derives `NP_{3nh}` cleanly (e.g., `MMCCG`: `मन:NP` + `के:DOM:NP\⋆NP_o` **`<`** ⇒ `NP_o`; `सौदर्य:NP_{3nh}` + `[मन के मोह लेता]:S\×NP_{3nh}` **`<`** ⇒ `S`).
  - **Honest shared limit:** **Gradient acceptability** (`human > animate > abstract/specific > inanimate`) is **not** native to *any* of the 4 Boolean/linear type logics — it requires a **soft feature / probabilistic ranking tier** above syntax!
- **Argument identity & ambiguity:** Preserved in `D`/`MMCCG`/`MILL1`. Note `भाड़ा के लेके` blurs `DOM + CP` into a quasi-adpositional phrase (*"regarding/about the fare"*).
- **Speaker validation needed:** `[T5]` **`P2`**: Contrast `*राम किताब के पढ़लस` vs. `कर्जा के निपटावल गइल` vs. `भाड़ा के लेके` vs. `मन के मोह लेता` (animacy vs. specificity/definiteness vs. verb class!).

### Diagnostic 4 — Conjunctive Participle (`CP`) Constructions & Subject Control
- **Evidence & source:** `EV-IIT-0910` (`IIT-BHU v1.3`, `doc_seq=4 lines=30186-30205`): `एगो लइका के भेज के चाची जी के बोलवइनी ।` (*"Having sent a boy, [I/we] called Auntie."*) **`[T1]`**.
- **Derivations:**
  - **Pregroup (`v2`):** **Critical failure.** `pregroup_v2.py:473` deletes `CP` before Stage 2 (`राम किताब पढ़लस लूटि के` and doubled `लूटि के लूटि के …` falsely pass with `extrap=0`, `ADVERSARIAL_AUDIT_V2.md` Probes 3–4).
  - **`D`:**
    - `एगो लइका के : NP_o` + `भेज : NP_o \ VP_{stem}` **`\E`** ⇒ `VP_{stem}` (`send(boy)`).
    - `+ के:CP : VP_{stem} \ ((NP_s \ S) / (NP_s \ S))` **`\E`** ⇒ `(NP_s \ S) / (NP_s \ S)` (`λP.λx. send(x, boy) ∧ P(x)`).
    - `+ [चाची जी के बोलवइनी] : NP_s \ S` *(with pro-dropped `1sg` subject lifted or typed as `NP_{1sg} \ S`)* **`/E`** ⇒ **`NP_{1sg} \ S`** (`λx. send(x, boy) ∧ call(x, auntie)`).
    - *Discontinuous bonus:* If `राम` intervenes (`राम [एगो लइका के भेज के] चाची जी के बोलवइनी`), `D`'s `↓_1` infixation attaches `CP` inside the clause cleanly — **zero deletion!**
  - **`MMCCG`:**
    - `एगो लइका के : NP_o` + `भेज : VP_{stem} \× NP_o` **`<`** ⇒ `VP_{stem}`.
    - `+ के:CP : VP_{stem} \⋆ ((S \× NP_s) /× (S \× NP_s))` **`<`** ⇒ `(S \× NP_s) /× (S \× NP_s)` (`λP.λx. send(x, boy) ∧ P(x)`). *(Note `\⋆` locks `V_stem + के`, while `/×` and `\×` match the finite verb spine!)*
    - `+ [चाची जी के बोलवइनी] : S \× NP_s` **`>`** ⇒ **`S \× NP_s`**, enforcing **exact subject control** (`x` = sender = caller!).
    - *Blocked:* Postverbal `*राम किताब पढ़लस लूटि के` fails because `के:CP` yields a **forward** modifier `/× (S \× NP_s)`, never `\× (S \× NP_s)`!
  - **`MILL1` proof net:** `एगो लइका के[0,3]` + `भेज[3,4]` ⇒ `vp_stem(0,4)`. With `के_CP[4,5] : ∀a,c,u,v. (vp_stem(a,4) ⊗ (n_s(u,v) ⊸ s(5,c))) ⊸ (n_s(u,v) ⊸ s(a,c))`, `चाची जी के बोलवइनी[5,9]` yields `n_s(u,v) ⊸ s(5,9)` and links into `n_s(u,v) ⊸ s(0,9)`, sharing semantic variable `x` (`send(x,boy) ∧ call(x,auntie)`) inside Curry–Howard semantics.
- **Argument identity:** `लइका` (sent) and `चाची जी` (called) stay strictly distinct; subject `x` is shared across both events. *Honest limit:* `बोलवइनी` is **causative** (*"caused to be called"*) — full causative morphology (causee `से`) is not decomposed in this minimal derivation, and overt pro-drop subject `[I/we]` remains uninstantiated without discourse licensing.
- **Speaker validation needed:** `[T5]` **`P8`**: Test `CP` placement (`लूटि के राम किताब पढ़लस` vs. `राम लूटि के किताब पढ़लस` vs. `*राम किताब पढ़लस लूटि के`), plus switch-reference `CP`s (different subjects!).

### Diagnostic 5 — Infinitival & Modal Complements
- **Evidence & source:**
  - `EV-IIT-0804` (`IIT-BHU v1.3`, `doc_seq=3 lines=27376-27392`): `तुरंते जोकर के बदले के पड़ल ।` (*"Immediately the joker had to be replaced / [someone] had to replace the joker."*) **`[T1]`**.
  - `EV-BHTB-0173` (`UD_Bhojpuri-BHTB`, `sent_id=f2-72`): `अतने बा त तथाकथित बुद्धिजीवी लोग के दुअरा - दुअरा जाके लोगन के ज्ञान चक्षु खोलेके चाहीं ।` (*"… the so-called intellectuals ought to open people's eyes of knowledge."*) **`[T1]`** *(fused `खोलेके`!)*.
  - `EV-BHTB-0233` (`UD_Bhojpuri-BHTB`, `sent_id=f2-132`): `… हमेशा चौकन्ना रहे के पड़त रहुवे …` (*"… always had to stay alert …"*) **`[T1]`**.
- **Derivations (`EV-IIT-0804` core `जोकर के बदले के पड़ल` & `EV-BHTB-0173` `बुद्धिजीवी लोग के … खोलेके चाहीं`):**
  - **Pregroup (`v2`):** **FAIL.** Neither `के:INF` nor modal verbs `चाहीं`/`पड़ल` exist in `lexicon_v2.py`, and fused `खोलेके` is unsegmented.
  - **`D`:**
    - `जोकर के : NP_o` + `बदले : NP_o \ VP_{stem}` **`\E`** ⇒ `VP_{stem}` + `के:INF : VP_{stem} \ VP_{inf}` **`\E`** ⇒ `VP_{inf}` + `पड़ल : VP_{inf} \ S` **`\E`** ⇒ `S` (`oblig(replace(joker))`).
    - With overt modal subject (`EV-BHTB-0173`, post-segmentation `खोले + के`): because `बुद्धिजीवी लोग के : NP_{exp}` precedes `[लोगन के ज्ञान चक्षु खोले के] : VP_{inf}`, `चाहीं` takes type `VP_{inf} \ (NP_{exp} \ S)` (consuming `VP_{inf}` on its left first, then `NP_{exp}`), yielding `S` (`should(open(intellectuals, eyes_of_people))`).
  - **`MMCCG`:**
    - `जोकर के : NP_o` + `बदले : VP_{stem} \× NP_o` **`<`** ⇒ `VP_{stem}` + `के:INF : VP_{stem} \⋆ VP_{inf}` **`<`** ⇒ `VP_{inf}` + `पड़ल : S \× VP_{inf}` **`<`** ⇒ `S`.
    - Overt modal subject (`बुद्धिजीवी लोग के` + `VP_{inf}` + `चाहीं`): `चाहीं : (S \× NP_{exp}) \× VP_{inf}` **`<`** takes `VP_{inf}` then `NP_{exp}` ⇒ **`S`**!
  - **`MILL1` proof net:** `जोकर के[0,2]` + `बदले[2,3]` ⇒ `vp_stem(0,3)` + `के_INF[3,4] : ∀a. vp_stem(a,3) ⊸ vp_inf(a,4)` ⇒ `vp_inf(0,4)` + `पड़ल[4,5] : ∀a. vp_inf(a,4) ⊸ s(a,5)` ⇒ `s(0,5)`. *(Exact linear adjacency enforced natively!)*
- **Argument identity & ambiguity:** Notice `EV-IIT-0804` (`जोकर के बदले के पड़ल`) is **actually ambiguous** between **(a) `जोकर के` = object (`DOM`)** (*"[someone] had to change the joker"*) and **(b) `जोकर के` = modal experiencer** (*"the joker had to change [something]"*) if `बदल` allows both transitive and intransitive frames! All three (`D`, `MMCCG`, `MILL1`) capture this cleanly as two distinct parses (unlike `v2`).
- **Speaker validation needed:** `[T5]` **`P1/P9`**: Verify whether `बदले` is ambiguous here, confirm fused `खोलेके` vs. `खोले के` boundary status, and check whether `चाहीं`/`पड़` take `NP_{exp}` with exact same `के` as `भावल`/`लागल बा`.

### Diagnostic 6 — Nested Genitive Constructions (`[[N1 के N2] के N3]`)
- **Evidence & source:**
  - `EV-IIT-0696` (`IIT-BHU v1.3`, `doc_seq=3 lines=24676-24696`): `बिदिया बाबू के बपसी के कपार ओही लठियाँव में पूâटल ।` (*"Bidiya Babu's father's head cracked in that very club-fight."*; raw source encoding `पूâटल` for `फूटल`) **`[T1]`**.
  - `EV-IIT-0276` (`doc_seq=1 lines=8735-8764`): `चम्पा बाई बल्ली बाबू के पट्ठन के घेरा में दालमंडी के रस्ता धइलिन ।` (*"… in the ring of Balli Babu's henchmen …"*) **`[T1]`**.
  - `EV-BHTB-0117` (`UD_Bhojpuri-BHTB`, `sent_id=f2-15`): `दोसर विशेषता बा लेखक के व्यंग्य - विनोद के प्रवृत्ति ।` (*"… the author's satire-humor's tendency."*) **`[T1]`**.
  - `EV-BHTB-0062` (`UD_Bhojpuri-BHTB`, `sent_id=f1-62`): `… अपना कुटुम्ब - परिवार के फलाना लड़िकी के बिअह …` **`[T1]`**.
- **Derivations (`बिदिया बाबू के बपसी के कपार`):**
  - **Pregroup (`v2`):** **FAIL** for true recursive `GEN` (`Stage-1` handles `N1 + के:GEN + N2` non-recursively; `ADVERSARIAL_AUDIT_V2.md` Probe 9b only succeeded via spurious `DOM+DAT+GEN`!).
  - **`D`:**
    ```text
    बिदिया बाबू : NP    के : (NP\NP)/NP    बपसी : NP    के : (NP\NP)/NP    कपार : NP
    -----------------------------\E
    बिदिया बाबू के : NP/NP
    ------------------------------------/E
    बिदिया बाबू के बपसी : NP   [poss(father, BB)]
    ---------------------------------------------------\E
    बिदिया बाबू के बपसी के : NP/NP
    -----------------------------------------------------------------/E
    बिदिया बाबू के बपसी के कपार : NP   [poss(head, poss(father, BB))]
    ```
  - **`MMCCG`:** Identical left-branching tree with locked `⋆` slashes: `के:GEN : (NP \⋆ NP) /⋆ NP` (`<`, `>`, `<`, `>` ⇒ `NP`), preventing `के` from detaching or crossing into the verb spine!
  - **`MILL1` proof net:** Span `बिदिया बाबू[0,2]`, `के₁[2,3]`, `बपसी[3,4]`, `के₂[4,5]`, `कपार[5,6]`. `के:GEN[l,r] = ∀a,b. (n(a,l) ⊗ n(r,b)) ⊸ n(a,b)`. `के₁` unifies `a=0, b=4 → n(0,4)`; `के₂` unifies `a=0, b=6 → n(0,6)` — **arbitrary nesting depth purely via unification!**
- **Argument identity & ambiguity:** Preserves exact nesting `[[N1 के N2] के N3]` *(note: if `N2` itself can take an optional complement, right-branching `[N1 के [N2 के N3]]` is also syntactically derivable where semantically licensed — e.g. `EV-BHTB-0117`)*!
- **Speaker validation needed:** `[T5]` **`P5`**: Verify nesting depth limits & semantic acceptability of `[N1 के [N2 के N3]]` vs. `[[N1 के N2] के N3]` (and `क`/`का` substitution in `EV-IIT-1635`).

### Diagnostic 7 — Word-Order Variation (`OISV`, `SOIV`, `OSIV`, `IOSV`, Postverbal `E1`)
- **Evidence & source:**
  - Constructed minimal probes (per `MATHEMATICAL_DERIVATIONS.md` §2 & `VALIDATION_GAPS_V3.md` `P3`): `किताब सीता के राम देलस` (`OISV`), `राम किताब सीता के देलस` (`SOIV`), `किताब राम सीता के देलस` (`OSIV`), `सीता के किताब राम देलस` (`IOSV`) **`[T2/T5]`** *(not corpus-attested in this exact minimal form)*.
  - Marked postverbal `E1` candidate: `बाप थम्हवलन पान के बीड़ा` (permuted from `EV-IIT-0047`, `[T2/T5]`); `EV-BHTB-0117` (`f2-15`, `VSO` copular: `दोसर विशेषता बा लेखक के व्यंग्य - विनोद के प्रवृत्ति`, `[T1]`); `EV-BHTB-0161` (`f2-59`, `OSV` experiencer fronting: `पढाई हमनी के अतना भावल`, `[T1]`).
- **Complete derivation — `OISV` (`किताब सीता के राम देलस`):**
  - **Pregroup (`v2`):** **PASS** in 5 steps (`MATHEMATICAL_DERIVATIONS.md` §2.1: `LL-SLOT × 2 → RR-WRAP → LL-DISCH → UNIT-LL`), *but* `E1=True` blindly overgenerates `12/24` ditransitive orders (incl. `SIVO`, `SOVI`, `IOVS`, `OIVS`), and `UNIT-LL` / `ω` lack formal soundness proof.
  - **`D` (sort-correct!):** Using left-peripheral filler lift `NP_x ⇒ S / ((S ↑_1 NP_x) ⊙_1 I)` (`F_0 / F_0 = F_0`):
    1. `राम:NP_{3nh}`, `t_p:NP_p`, `t_o:NP_o`, `देलस:NP_o\(NP_p\(NP_{3nh}\S))` $\xrightarrow{\backslash\text{E}\times 3}$ `राम + t_p + t_o + देलस : S` (`give(ram, t_p, t_o)`).
    2. Withdraw `t_p` (`↑_1`): `राम + 1 + t_o + देलस : S ↑_1 NP_p`. Plug `Λ : I` (`⊙_1 I`): `राम + t_o + देलस : (S ↑_1 NP_p) ⊙_1 I`.
    3. Apply lifted `सीता के : S / ((S ↑_1 NP_p) ⊙_1 I)` **`/E`**: `सीता के + राम + t_o + देलस : S` (`give(ram, sita, t_o)`).
    4. Withdraw `t_o` (`↑_1`) + plug `Λ : I` (`⊙_1 I`): `सीता के + राम + देलस : (S ↑_1 NP_o) ⊙_1 I`.
    5. Apply lifted `किताब : S / ((S ↑_1 NP_o) ⊙_1 I)` **`/E`**: **`किताब + सीता के + राम + देलस : S`** (`give(ram, sita, kitab)`).
    - *Note on `SOIV` (`राम किताब सीता के देलस`):* Requires lifting **`VP`-internally**: `किताब : VP / ((VP ↑_1 NP_o) ⊙_1 I)` combines with `t_p + देलस`, then `सीता के : (VP ↑_1 NP_p) ↓_1 VP` infixes into `t_p`'s gap! Both `OISV` and `SOIV` block `SVO` since `देलस` carries only `\` slashes.
  - **`MMCCG` (`OISV`):**
    ```text
    किताब   सीता के                        राम                             देलस
    NP_o    NP_p                           NP_3nh                          ((S\×NP_3nh)\×NP_p)\×NP_o
            -------------->T               -------------->T
            S/×(S\×NP_p)                   S/×(S\×NP_3nh)
                                           -------------------------------------------------------->B²×
                                           (S\×NP_p)\×NP_o   [λo.λp. give(ram, p, o)]
            --------------------------------------------------------------------------------------->B×
            S\×NP_o   [λo. give(ram, sita, o)]
    ------------------------------------------------------------------------------------------------<
    S   [give(ram, sita, kitab)]
    ```
    *Note:* Backward-only `\×` slashes **natively block `SVO`, `VSO`, `VOS`, `SVOI`!** Marked `E1` extraposition requires an explicit unary rule `X \× Y ⇒ X /◇ Y`.
  - **`MILL1` proof net (`किताब[0,1] सीता[1,2] के[2,3] राम[3,4] देलस[4,5]`):**
    - `सीता: n(1,2)` links to `के_DAT: ∀a. n(a,2) ⊸ p(a,3)` → `p(1,3)`.
    - `देलस` at `[4,5]`: `∀l_s,r_s,l_p,r_p,l_o,r_o. (n_3nh(l_s,r_s) ⊗ p(l_p,r_p) ⊗ o(l_o,r_o)) ⊸ s(span)`.
    - Three disjoint axiom links unify `(l_o,r_o)=(0,1)`, `(l_p,r_p)=(1,3)`, `(l_s,r_s)=(3,4)` — valid **DR** net!
    - **Honest stipulation:** Blocking `SVO` (`किताब[2,3]`) requires an external **inequality constraint store** `r_s, r_p, r_o ≤ l_v` (`3 > 1` fails); pure `MILL1` without it overgenerates all `24/24` orders!
- **Argument identity:** Preserved cleanly in `D`, `MMCCG`, `MILL1` (and in `v2` *only* when slot base types are distinct).
- **Speaker validation needed:** `[T5]` **`P3`**: Which of the `6` preverbal ditransitive orders and `18` postverbal orders are actually natural vs. focus-marked vs. ungrammatical across dialects?

### Diagnostic 8 — Dialect-Conditioned Constructions
- **Evidence & source:**
  - **Saran `N + PL + ke`:** `हम लड़का लोग के देखनी` vs. `*लड़का के लोग देखनी` (*MRR Journal* 2026 **`[T3]`**; corpus `PL_before_ke`: `11/0` BHTB, `165/67` IIT-BHU where all 12 inspected `ke_before_PL` hits were `[N1 के] + लोग`, **`[T1]`**).
  - **Postverbal plural/allocutive clitics (`सभे`/`सन`/`सऽ`):** `EV-IIT-1826` (`doc_seq=7 lines=66622-66650`: `इनकरा नकरला पर चमरटोली के लोग बहाना पा गइल सभे नकर गइल ।`) and `EV-BHTB-0265` (`sent_id=f3-99`: `जवन घर - घर में लइका - लइकी सुनतारे सन ।`) **`[T1]`**.
  - **Bara–Parsa (Nepal Terai) paradigm (`-ak/-akh`, `स`/`सन`/`जा`):** Thakur Lohar (2020/2021) **`[T3]`**.
  - **Fused orthography vs. emphatic `-ए` trap:** `EV-BHTB-0136` (`f2-34`: `ओकराके तीन बोतल खूनो दिहले`), `EV-BHTB-0173` (`खोलेके`) vs. emphatic **`मुल्के`** (`EV-BHTB-0045`, `f1-45`) and **`मालिके`** (`EV-BHTB-0072`, `f1-72`) **`[T1]`**.
  - **Possible dialectal experiencer vs. goal case split:** Bhatt (2003, MIT 24.956 handout) **`[T3/T5]`** *(must verify exact example directly in primary PDF!)*.
  - **Lone `ने` contamination check:** `EV-BHTB-0026` (`f1-26`: `… जनार्दन राय ने काव्य पाठ किया ।`) is verbatim Hindi **`[T1]`**.
- **Framework behavior:**
  - **Pregroup (`v2`):** Hard-codes one static lexicon (`बना_दिहलन_सऽ` fused; `PL` lock works via Stage-1 `N · PL · POST`).
  - **`D`, `MMCCG`, `MILL1`:** All three enforce `N + PL + ke` natively (locked `लोग : NP \⋆ NP_{pl}` in `MMCCG`; bracket modality `□⁻¹` in `D`; adjacent equality `n(a,l) ⊸ n_{pl}(a,r)` in `MILL1`), and **all three** require an **explicit dialect parameter $d \in \mathcal{D}$** selecting lexical paradigms (`-लस` vs. `-लक`, `खातिर`/`बदे`/`ला`, `क`/`का`/`के`). None natively handles **orthographic fusion / emphatic `-ए`** (requires upstream segmenter) or **allocutivity** (`सऽ`/`सन`/`लो` addressee agreement, ICLC-11) without an extra pragmatic feature tier!
- **Speaker validation needed:** `[T5]` **`P1, P4, P6, P7, P9`**.

### Diagnostic 9 — Dative-Experiencer & Dative-Possessive Constructions *(Dedicated Section)*
- **Evidence & source:**
  - `EV-BHTB-0161` (`UD_Bhojpuri-BHTB`, `sent_id=f2-59`): `पढाई हमनी के अतना भावल कि …` (*"Studying appealed to us so much that …"*) **`[T1]`** *(also `OSV` experiencer-internal order!)*.
  - `EV-BHTB-0211` (`sent_id=f2-110`): `ओहु लोग के मालूम बा कि …` (*"Those people also know that …"*) **`[T1]`**.
  - `EV-BHTB-0257` (`sent_id=f3-59`): `हमनी के अतना विश्वास हो गइल रहे कि …` (*"We had come to believe so strongly that …"*) **`[T1]`**.
  - `EV-IIT-5573` (`IIT-BHU v1.3`, `doc_seq=17 lines=207911-207925`): `हमनियो के नु बेटी पतोह बाड़ी ।` (*"We too indeed have daughters and daughters-in-law."*) **`[T1]`** *(dative-possessive + emphatic `नु`!)*.
  - `MP-10a` / scrambled `भूख हमरा के लागल_बा` (`MATHEMATICAL_DERIVATIONS.md` §3.3, **`[T2/T5]`**).
  - *Crucial corpus check (`EVIDENCE_ANALYSIS_V3.md` §4.3):* All `22` `nsubj`-linked `के`/`का`/`क` hits in `UD_Bhojpuri-BHTB` yield **`0` transitive ergative agents**; genuine ones are **dative-experiencer** or **modal infinitival** subjects.
- **Derivations (`EV-BHTB-0161` core `पढाई हमनी के अतना भावल` & `MP-10a` `हमरा के भूख लागल बा`):**
  - **Pregroup (`v2`):** Derives `भूख हमरा के लागल_बा` in 4 steps (`MATHEMATICAL_DERIVATIONS.md` §3.3: `n_{nom} · exp · n_{nom}^r · exp^r · s → s`), **but fails** on `EV-BHTB-0161` (`भावल`), `EV-BHTB-0211` (`मालूम बा`), `EV-BHTB-0257` (`विश्वास हो गइल रहे`), and `EV-IIT-5573` (`बाड़ी` dative-possessive) — all missing from `lexicon_v2.py`!
  - **`D` (`पढाई हमनी के अतना भावल`):**
    - `पढाई : NP_{nom}`, `हमनी के : NP_{exp}` (`हमनी:NP` + `के:EXP: NP\NP_{exp}`), `भावल : NP_{nom} \ (NP_{exp} \ S)` (canonical order `exp · nom · V`), and verb-adjacent degree adverb `अतना : (NP_{nom} \ (NP_{exp} \ S)) / (NP_{nom} \ (NP_{exp} \ S))`.
    - To derive **`पढाई हमनी के अतना भावल`** (stimulus-fronted **`nom · exp · adv · V`**):
      1. `अतना` + `भावल` **`/E`** ⇒ `[अतना भावल] : NP_{nom} \ (NP_{exp} \ S)`.
      2. Combine `हमनी के + t_{nom} + [अतना भावल] : S` (`appeal(t_{nom}, us, so_much)`).
      3. Withdraw `t_{nom}` (`↑_1`) + plug `Λ : I` (`⊙_1 I`): `हमनी के + [अतना भावल] : (S ↑_1 NP_{nom}) ⊙_1 I`.
      4. Prepend lifted `पढाई : S / ((S ↑_1 NP_{nom}) ⊙_1 I)` **`/E`** ⇒ **`S`** (`appeal(studying, us, so_much)`).
  - **`MMCCG` (`पढाई हमनी के अतना भावल`):**
    - `पढाई : NP_{nom}`, `हमनी के : NP_{exp}`, `भावल : (S \× NP_{exp}) \× NP_{nom}`, and locked verb-adjacent degree adverb `अतना : ((S \× NP_{exp}) \× NP_{nom}) /⋆ ((S \× NP_{exp}) \× NP_{nom})`, combining via **`>`** to yield `[अतना भावल] : (S \× NP_{exp}) \× NP_{nom}`.
    - `>T(हमनी के) : S /× (S \× NP_{exp})` + `[अतना भावल]` **`>B_×`** ⇒ `S \× NP_{nom}` (`λx. appeal(x, us, so_much)`).
    - `पढाई : NP_{nom}` + `(हमनी के अतना भावल) : S \× NP_{nom}` **`<`** ⇒ **`S`**!
    - *(Dative-possessive `EV-IIT-5573`: `के:DAT_poss : NP \⋆ NP_{poss}`, `बाड़ी : (S \× NP_{poss}) \× NP_{nom,fem,sg/pl}` — encoding **theme-verb agreement** `बाड़ी`, NOT possessor agreement!)*
  - **`MILL1` proof net (`पढाई[0,1] हमनी के[1,3] अतना[3,4] भावल[4,5]`):**
    - `हमनी[1,2]` + `के:EXP[2,3]` → `exp(1,3)`.
    - `अतना[3,4]` wraps `भावल[4,5]` → `∀l_e,r_e,l_n,r_n. (exp(l_e,r_e) ⊗ n_{nom}(l_n,r_n)) ⊸ s(span)` (`so_much` modifies predicate).
    - Disjoint axiom links pair `exp(1,3)` and `n_{nom}(0,1)`; order store verifies `r_n=1 ≤ 4`, `r_e=3 ≤ 4` → valid DR net!
- **Argument identity & ambiguity:** Crucially, **all four frameworks** distinguish `NP_{exp}` from `NP_p` (recipient) and `NP_o` (DOM) syntactically *if* distinct atomic labels exist — **yet** whether Bhojpuri *actually* differentiates experiencer vs. goal morphosyntactically (Bhatt 2003 note) vs. sharing a single syncretic `के:DAT/EXP` type remains an **unsettled empirical question**.
- **Speaker validation needed:** `[T5]` **`P1`**: Test experiencer (`हमरा के भूख लागल बा`, `हमनी के भावल`, `ओहु लोग के मालूम बा`) vs. modal (`खोलेके चाहीं`) vs. goal (`सीता के किताब देलस`) vs. dative-possessive (`हमनियो के बेटी बाड़ी`) — including checking whether verbal agreement tracks the unmarked stimulus (`पढाई भावल`, `बेटी पतोह बाड़ी`)!

### Diagnostic 10 — Ambiguous Grammatical Interpretations *(Dedicated Section)*
- **Evidence & source:**
  1. **Dual-`के` structural bracketing** (`राम के भाई सोहन के किताब देलस`, `MATHEMATICAL_DERIVATIONS.md` §3.1, **`[T2/T5]`** — *constructed probe*).
  2. **Bare-animate role reversal ambiguity** (`मोहन सोहन देखलस`, `qnlp/sim_results.md`, **`[T2/T5]`** — *constructed probe*; note **`Bag-bind` collapses to `0/6`** here!).
  3. **Homographic `के` + multiple-`wh`** (`EV-IIT-0896` `जीत गइला पर केकरा के ; के पूछेला ।`, **`[T1]`**).
  4. **Attested multi-`के` / `का` clause** (`EV-IIT-1635`, `IIT-BHU v1.3`, `doc_seq=6 lines=60512-60532`: `जोखन का माई के आँख एगो आन्हर नौजवान के लागलि ।` — *"Jokhan's mother's eye fell upon a blind young man"*, **`[T1]`**, combining oblique `का` + `के:GEN` + idiom `आँख लागलि` + `के:DAT/GOAL`!).
- **How each framework represents ambiguity (complete check on Dual-`के` `राम के भाई सोहन के किताब देलस`):**
  - **Pregroup (`v2`):**
    - With `require_animate_agent=True`: returns **2** readings:
      - *R1 (`के₁=GEN, के₂=DAT`, `SIOV`, 0 steps):* `[राम के भाई]_{n_{3nh}} [सोहन के]_p [किताब]_o देलस` (*"Ram's brother gave Sohan a book"*).
      - *R2 (`के₁=DAT, के₂=GEN`, `ISOV`, 4 steps):* `[राम के]_p [भाई]_{n_{3nh}} [सोहन के किताब]_o देलस` (*"The brother gave Sohan's book to Ram"*).
    - Pure syntax (`anim=False`): returns **4** readings (additionally permitting inanimate `किताब` / `सोहन के किताब` as giver!).
    - *Fails* on `EV-IIT-0896` (`के:WQ` missing) and `EV-IIT-1635` (`का` oblique-genitive, idiom `आँख लागलि` missing).
  - **`D`:**
    - Distinct lexical choices for `के₁, के₂ ∈ {(NP\NP)/NP, NP\NP_p}` yield **2** distinct proof terms (in pure syntax without animacy, **4** if `NP_{3nh} ≤ NP_o` coercion is symmetric):
      - *R1:* `give(poss(brother, ram), sohan, kitab)`.
      - *R2:* `give(brother, ram, poss(book, sohan))`.
    - For `मोहन सोहन देखलस`: **2** distinct proofs (`see(mohan, sohan)` vs. `see(sohan, mohan)` — **never** collapsed).
    - For `EV-IIT-0896`: distinct `WH`-scope orders (`WH x. WH y. ask(x, y)` vs. `WH y. WH x. ask(x, y)`).
  - **`MMCCG`:**
    - Same **2** animate (4 pure-syntax) derivations with **explicitly distinct trees and `λ`-terms**:
      - *R1:* `[राम के भाई] + [सोहन के] + किताब + देलस` (direct `< × 3`).
      - *R2:* `[राम के] + भाई + [सोहन के किताब] + देलस` (`>T(राम के) + >T(भाई) + >B²_× + >B_× + <` — zero spurious ambiguity under Eisner normal form!).
    - *Note on `EV-IIT-1635`:* Requires `का : (NP \⋆ NP) /⋆ NP` (oblique genitive allomorph of `के`) + idiom entry `आँख_लागलि` (`(S\×NP_{goal})\×NP_{eye}`, or compositional LVC rule from `2024.mwe-1.21`).
  - **`MILL1` proof nets:**
    - **Best mathematical separation of true vs. spurious ambiguity:** R1 and R2 correspond to **two genuinely distinct axiom-link graphs** (pairing `के₁` as `∀a,b.(n(a,l)⊗n(r,b))⊸n(a,b)` vs. `∀a. n(a,l)⊸p(a,r)`), while every irrelevant permutation of sequent rules collapses onto the **exact same** proof net!
    - **Failure report (`EV-IIT-1635`):** Cannot be fully derived yet without lexicalizing `का` and the idiomatic frame `आँख लागलि` (*"take a liking to / fall in love with"* — non-compositional semantics across all 4 frameworks!).
- **Argument identity:** Preserved strictly across *all* readings in `D`, `MMCCG`, `MILL1` (and in `v2` for distinct-type dual-`के`, *not* for repeated-type `o,o`).
- **Speaker validation needed:** `[T5]` **`P5`**: Are *both* readings of dual-`के` live in silent reading vs. disambiguated by prosodic phrasing/pause? Are both readings of `मोहन सोहन देखलस` accepted, or is `SOV` strictly default when bare animate NPs collide?

---

## 6. Complete 14-Criterion Head-to-Head Comparison Matrix (Stage Five, Task 4)

Each cell explicitly separates **[Native]** framework properties from **[Extension / Stipulated]** add-ons, and flags **overgeneration** risk.

| # | Criterion | Scope-Indexed Pregroup (`v2`) | Displacement Calculus (`D`) | Multi-Modal CCG (`MMCCG`) | `MILL1` Proof Nets *(Meta-Logic)* |
| :---: | --- | --- | --- | --- | --- |
| **1** | **Linguistic adequacy (Ex 1–10)** | **Low–Med** (bugs on `o,o`, `CP`, nested `GEN`, missing `के:WQ/INF/COP/EXP-poss`) | **High** (covers Ex 1–10 syntactically; soft animacy/idioms external) | **High** (covers Ex 1–10 syntactically; Hindi CCGbank precedent) | **High** *(as reference spec)*; covers Ex 1–10 with explicit order store |
| **2** | **Mathematical foundations** | **[Ext]** `s^{2m}[ω]` & `UNIT-LL` **unproven** outside Lambek axioms; `max_states` truncation | **[Native]** Strong: cut-elimination, decidability, residuated DA completeness (Morrill et al. 2011) | **[Native]** Strong: Baldridge (2002) CTL soundness; bounded-degree tractability | **[Native]** Very strong: Girard linear logic, Danos–Regnier (`DR`) proof-net soundness |
| **3** | **Expressiveness** *(vs. overgeneration)* | Low–Med; **high overgeneration** w/ `E1` (`12/24` ditrans) or unscoped `s^{2m}` (`6/24` leaks) | **Very high** (infixes, circumfixes, extraction); **risk:** `(S↑NP)↓S` can overgenerate unless restricted | **Mildly context-sensitive** — well-calibrated! `[Ext]` `E1` risks overgeneration if toggled on globally | **Over-expressive** if used as a parser (NP-complete, non-semilinear, intersection-closed; ICALP 2025) |
| **4** | **Argument identity** | **Fail** (`pregroup_v2.py:551` overwrites repeated `roles`; `:637` drops `ref_id`) | **[Native] Strong** (distinct Curry–Howard `λ`-variables per hypothesis) | **[Native] Strong** (distinct `λ`-variables through `>`, `<`, `>T`, `>B_×`) | **[Native] Best** (bijective axiom-link edges per token occurrence) |
| **5** | **Handling of discontinuous structures** | **Poor** (`CP`/`ADV` deleted; only rigid ad-hoc `R3`/`E1`) | **[Native] Best** (invented for `1`-hole tuples, `↑`, `↓`, `⊙`, wrapping) | **Moderate** (crossed `>B_×` handles scrambling; medial/parasitic discontinuity needs higher-order cats) | **[Native] High** (handles `ACG`/`HTLCG`; approximates `D` **non-conservatively**, Moot 2015) |
| **6** | **Word-order flexibility** | `0/30` distinct-type V-final (`[Ext]` `R2/R3/ω`); `E1` leaks `12/24` | High (`[Native]` `↑/↓/⊙`); **[Ext]** must choose `S/((S↑NP)⊙I)` + `VP` lift to block `SVO` | High (`[Native]` `\×` + `>T` + `>B_×/B²_×` **strictly blocks `SVO`**); `[Ext]` `E1` unary rule for postverbal | Very high (**[Ext] requires external `r_i ≤ l_v` inequality store** to block `SVO`!) |
| **7** | **Treatment of multifunctional postpositions** | Partial (`[Ext]` `Stage-1` lock; 5 `के` types only; non-recursive `GEN`) | **[Native] High** (continuous `NP\NP_role`, recursive `GEN`, `[Ext]` `□⁻¹` island lock) | **[Native] High** (`⋆` locked `के`, recursive `GEN`, `के:WQ/INF/COP` all native lexical types) | **[Native] High** (boundary-equality locking `n(a,l) ⊸ p(a,r)`, recursive `GEN`) |
| **8** | **CP composition & control** | **Fail** (`CP` skipped at `pregroup_v2.py:473`; zero subject control) | **[Native] Strong** (subject control via `λ`-binding + discontinuous `↓_1` infixation; sharing needs `!`/HO) | **Good** (preverbal `VP_stem\⋆((S\×NP_s)/×(S\×NP_s))` enforces control; object-sharing needs HO type) | **Good** (exact subject-var sharing in Curry–Howard; object-sharing needs `!` bang) |
| **9** | **Ambiguity representation** | Partial (`2`/`4` dual-`के`; fails `के:WQ`, repeated `o,o`, `EV-IIT-1635`) | **[Native] Strong** (distinct proofs/`λ`-terms; quantifier/`WH` scope) | **[Native] Strong** (distinct parse trees & `λ`-terms; Eisner NF removes *spurious* ambiguity) | **[Native] Best** (distinct axiom linkings = *exact* semantic ambiguity; zero spurious ambiguity) |
| **10** | **Proof-theoretic properties** | Weak (`ω` stack & `UNIT-LL` lack cut-elimination / conservativity proofs) | Strong (cut-elimination, subformula property, proof nets — Moot 2016) | Moderate–Strong (CTL soundness for Baldridge modalities; combinator rules ≠ full sequent logic) | **Strongest** (canonical proof nets, DR criterion, common target for `L`, `ACG`, `HTLCG`, `ETTC`) |
| **11** | **Computational tractability** | Medium (BFS state cap `15000`; explodes >3 args) | Poor–Medium (complex hypersequent proof search; `CatLog` focusing helps) | **[Native] Best** (polynomial CKY for fixed degree `d`; Schiffer, Kuhlmann & Satta 2022) | **Poor** (general proof-net search is **NP-complete**; worst-case exponential) |
| **12** | **Interpretability (for linguists)** | Medium (`s^{rr}[ω]` unfamiliar to field linguists) | Low–Medium (heavy `↑_k`, `↓_k`, `⊙_k`, `I`, `J` notation) | **[Native] Best** (widely used; direct Hindi CCGbank alignment!) | Medium–High (graph links are visually intuitive *after* brief training) |
| **13** | **Classical semantic composition** | Fragile (wire dict bug; no direct `λ`-calculus) | **[Native] Strong** (standard Montague / Curry–Howard `λ`-terms) | **[Native] Strong** (synchronous `λ`-terms; feeds Boxer/DRT style pipelines) | **[Native] Strong** (Curry–Howard linear `λ`-terms on proof nets) |
| **14** | **Categorical QNLP compatibility (`lambeq`)** | Partial (`[Ext]` `UNIT-LL` breaks pure rigid functor; `Swap` tautology risk) | **Weak** (no `D → FHilb/lambeq` compiler; non-conservative in `MILL1`) | **[Native] Best** (`CCG → DisCoCat` functor — Yeung & Kartsaklis 2021; native `lambeq`!) | **Indirect** (proof-net links resemble cups, but **no compiler**; `l,r` store lost) |

---

## 7. Constructions NONE of the Four Frameworks Handles Adequately Alone

1. **Multi-predicate object sharing / parasitic gaps (`EV-IIT-0028` `हमरा के लूटि के कंगाल बना दिहलन सऽ`):** All four are *linear* resource logics. One overt `हमरा के` cannot saturate both `लूटि के` and `बना दिहलन सऽ` without either higher-order `CP` sharing or a controlled relevant/contraction modality (`!L*`, Wijnholds & Sadrzadeh 2022/2023).
2. **Gradient animacy / specificity / metaphorical agency (`EV-IIT-0769`, `EV-IIT-3732`, `EV-IIT-3867`, `EV-IIT-5271`):** Categorical/Boolean typing cannot express soft `human > animate > abstract/specific > inanimate` preferences — needs a **probabilistic / weighted ranking layer** over derivations.
3. **Orthographic fusion & emphatic `-ए` homography (`ओकराके`, `खोलेके` vs. `मुल्के` [`EV-BHTB-0045`], `मालिके` [`EV-BHTB-0072`], verb `लउके`, nukta `ड़`/`ड़`):** All four presuppose clean segmented morphemes — requires an **upstream Bhojpuri morphological analyzer/segmenter** (which is also required to attack the `83.5%` OOV gap!).
4. **Discourse pro-drop & allocutive / addressee clitics (`सऽ`, `सन`, `लो`, `सभे`; `EV-IIT-1826`, `EV-BHTB-0265`, ICLC-11):** Sentence-internal linear logics cannot resolve dropped subjects/objects across discourse without DRT/anaphora layers, nor do they natively encode addressee-honorific agreement outside core verbal valency.
5. **Idiomatic / light-verb non-compositionality (`EV-IIT-1635` `आँख लागलि`, `बात कइलस`, `सजग कइलस`, `मार देहलस`; ACL 2024 `2024.mwe-1.21`):** Multi-word predicates require either MWE lexicon entries or a dedicated compositional LVC tier.
6. **Continuous dialect variation & prosodic disambiguation (`Saran`, `Western/Purvanchal`, `Northern`, `Bara–Parsa`):** All four need explicit **dialect-parameterized lexicons** (`d ∈ D`) and **prosodic/information-structure annotations** (Stage Four) to resolve dual-`के` bracketing and postverbal `E1` focus.

---

## 8. Dedicated QNLP Compatibility Analysis (Stage Five, Task 5)

> **No quantum advantage is claimed.** Every consideration below evaluates mathematical faithfulness and engineering feasibility — not quantum speedup.

### 8.1 Categorical Target & Circuit Compilation by Framework

| Framework | Native Categorical Structure | Compact Closed (`FHilb`) Mapping? | Circuit Translation Path & Key Obstacles |
| --- | --- | --- | --- |
| **Pregroup (`v2`)** | Pure free pregroup = rigid (non-symmetric compact closed) category. **`v2`'s `ω` stack + `UNIT-LL` are NOT rigid-category morphisms.** | Pure: **YES** (Coecke, Sadrzadeh & Clark 2010). `v2`: **Only by erasing `ω`/`UNIT-LL`** into symmetric `Swap` gates. | Direct `lambeq.backend.grammar` cups + `Swap` (`IQPAnsatz`), **but** `Swap` in symmetric `FHilb` guarantees `F(R, V_i) = 1.0` automatically (not learned!), and our live `lambeq 0.5.0` audit showed **`2/6` unresolved seeds at 4,096 shots** on `BHO-DAT`. |
| **Displacement Calculus (`D`)** | Residuated displacement algebra / sorted multicategory (NOT compact closed). | **NO** direct functor `D → FHilb`. | **No compiler exists.** Translating sorted `1`-holes into quantum circuits would require non-planar quantum combs / higher-order process maps, or an intermediate translation into `!L*`/`MILL1` (blocked by Moot 2015's non-conservativity result!). |
| **`MMCCG`** | Modalized combinatory rules (`⋆`, `◇`, `×`, `·`); propositional core connects to `CTL` / `BCC`. | **YES — via `CCG → DisCoCat`** (Yeung & Kartsaklis 2021, `arXiv:2105.07720`), mapping `>`/`<` → cups and `>B_×` → `Swap` in symmetric `FHilb`. | **Best existing path (`lambeq`!).** *Caveats:* (i) `lambeq`'s built-in `BobcatParser` is English-only — we must plug in our **own** Bhojpuri `MMCCG` parser output as diagrams; (ii) higher-order types (`ke:CP`, `>T`) inflate qubit/tensor rank unless simplified via diagram rewriting (`NormalForm`/spider/snake removal); (iii) `Swap` symmetry still demands **trained** word tensors to test genuine learning vs. tautological invariance. |
| **`MILL1` Proof Nets** | Propositional `MLL` maps to `*`-autonomous categories; collapsing `⊗`/`⅋` yields compact closed `FHilb`. First-order `∀, ∃` over `(l, r)` goes beyond `FHilb`. | **Partial / Skeleton only** (axiom links ≈ cups/caps in `FHilb`; boundary unification & `r_i ≤ l_v` store have no `FHilb` image). | **No automated `MILL1 → lambeq` compiler.** Best used to **audit** that two distinct `MMCCG` derivations compile to distinct diagram topologies (and that spurious `MMCCG` derivations collapse to the same diagram!). |

### 8.2 How Grammatical Ambiguity Affects Circuit Construction

An ambiguous Bhojpuri sentence (e.g., dual-`के` `राम के भाई सोहन के किताब देलस`, bare-animate `मोहन सोहन देखलस`, or `EV-IIT-0896` `केकरा के ; के पूछेला`) produces **$k \ge 2$ distinct derivations**, hence **$k$ distinct wire topologies** $|\psi_1\rangle, \dots, |\psi_k\rangle$ — *not* a single circuit! Four candidate handling strategies exist:

1. **Separate circuit per reading (ensemble / reranking):** Run $k$ independent circuits and select/score downstream. Cleanest mathematically, **but** scales as $O(2^m)$ if $m$ ambiguous `के` tokens appear in one sentence.
2. **Classical probabilistic mixture (density matrix in `CPM(FHilb)`):** $\rho = \sum_{j=1}^k p_j |\psi_j\rangle\langle\psi_j|$ (standard categorical treatment of ambiguity/homonymy). Preserves uncertainty without inventing a single forced parse, **but** requires *learned* weights $p_j$ (not uniform guesses!) and squares classical statevector simulation cost ($2^q \to 2^{2q}$ unless evaluated sample-by-sample).
3. **Coherent quantum superposition over parses:** $\sum_j \alpha_j |\psi_j\rangle$ using ancilla-controlled routing over distinct circuit topologies. Theoretically interesting, **but** incurs severe controlled-gate depth overhead, extreme NISQ fragility, and **zero** demonstrated NLP advantage over classical mixtures.
4. **Upstream disambiguation or honest abstention:** Pick top-1 parse from a *non-oracle* supertagger (reporting accuracy separately!) or **abstain** when genuinely ambiguous. Recommended baseline protocol for Paper 2's first controlled experiments, paired with Strategy 1/2 as explicit ambiguity ablations!

### 8.3 Information Lost During Translation (`Grammar → FHilb / Quantum Circuits`)

1. **Non-commutativity & modal locks (`⋆`, `◇`, `×`):** Once mapped into symmetric `FHilb`, `⋆`/`◇`/`×` distinctions vanish — only the *resulting* contraction/crossing graph survives (and wire crossings are symmetric swaps!).
2. **First-order boundary variables & order constraints:** `p(l, r)`, `r_i ≤ l_v` verb-finality stores, and `s^{2m}[ω]` owner stacks are **completely discarded** in `FHilb`.
3. **Morphosyntactic & gradient features:** Soft animacy tiers (`human > animate > abstract > inanimate`), dialect flags `d ∈ D`, and honorific/$\phi$-feature hierarchies collapse unless explicitly represented as separate feature dimensions/qubits (rapidly inflating circuit width!).
4. **Pragmatics, prosody, and discourse:** Zero-copula/pro-drop antecedents, allocutive `सऽ`/`सन`/`लो`, pause-based dual-`के` disambiguation, and postverbal focus (`E1`) are absent from sentence-level `DisCoCat` diagrams (cf. `DisCoCirc` research referenced in `arXiv:2505.13208`, still immature for low-resource Indic languages).
5. **Random-parameter signal loss (NISQ shot noise):** Our live `lambeq 0.5.0` audit (`VALIDATION_REPORT.md` §4) proved `F(R, C)` varies wildly across random initializations (`seed 45: F = 0.999998`, `0/20` reps at 4,096 shots). Diagrams alone never guarantee role-reversal separability.

### 8.4 Theoretical & Engineering Work Required Before Paper 2

- **Theory:** Verify whether `MMCCG` `>B_×` / `ke:CP` higher-order types preserve semantic equivalence under `lambeq` diagram rewriting (and avoid exponential tensor contraction blowup); formalize how dialect-parameterized lexicons share or separate word embeddings; specify density-matrix (`CPM(FHilb)`) vs. top-1 evaluation metrics honestly.
- **Engineering:** Build a **non-oracle** Bhojpuri morphological segmenter + `MMCCG` parser → `lambeq.backend.grammar.Diagram` converter; train *matched* classical tensor/neural baselines (same word vectors, same parameter budget, same train/test split, NO oracle roles!); run both exact statevector and bitstring-sampled finite-shot evaluations (plus real `HI-DAT` and `BHO-DUAL-KE` `lambeq` diagrams missing from v1 Cell 6!).

---

## 9. Final Recommendation — All Six Decision Points (Stage Five, Task 6)

> **Stop-gate reminder:** These recommendations are **for review only**. Nothing below has been implemented, committed, or pushed.

1. **Best framework for Paper 1 (*Formal Computational Grammar of Bhojpuri*):**
   - **Honest verdict:** **There is NO empirically proven winner yet**, because Stage Four native-speaker validation (`[T4] = 0`) and formal-grammar mentor review are still incomplete.
   - **Leading candidate (provisional):** **`MMCCG` (Baldridge 2002)** as the **primary executable grammar**, paired with **`MILL1` proof nets strictly as a reference verification lens** on a small core subset (verifying unique argument bijections, DR soundness, and true vs. spurious ambiguity — *not* used as an NP-complete corpus parser).
   - **Why provisional & explicit fallback trigger:** `MMCCG` wins pragmatically on Indo-Aryan precedent (Hindi CCGbank), polynomial bounded-degree parsing, linguist readability, and QNLP compatibility. **Fallback trigger:** if Stage Four reveals pervasive *discontinuous* `CP`s, non-local medial extraction, or word-order patterns requiring infixation/wrapping that blow up `MMCCG` category count, pivot the core theoretical calculus of Paper 1 to **Displacement Calculus (`D`)**!
2. **Best architecture for future Paper 2 (*QNLP*):**
   - **`MMCCG → DisCoCat → lambeq`** (Yeung & Kartsaklis 2021, `arXiv:2105.07720`), built exclusively on **non-oracle parsed outputs** (strictly separating oracle-ceiling vs. predicted-parse tracks), trained end-to-end against **matched classical baselines** (`Bag-bind`, tensor network, neural encoder — exploiting Bhojpuri's unique `BHO-DUAL-KE` / `BHO-BARE-ANIM` diagnostic where `Bag-bind` collapses to `0/6`!), with explicit ambiguity reporting (top-1 / abstention vs. `CPM(FHilb)` mixture).
3. **Should we retain, revise, or abandon our current `s^{2m}[ω]` pregroup extension?**
   - **Retain `formal-grammar-v2` (`66bea83`) strictly as an archived, reproducible diagnostic baseline** (never delete or overwrite it), **and RETIRE `s^{2m}[ω]` as the primary Paper 1 theoretical calculus** unless a formal-grammar mentor proves it equivalent to a standard fragment without ad-hoc owner stacks or `UNIT-LL`. If you later want a small **pregroup ablation** inside Paper 1's evaluation table, patch the 5 audited bugs from `ADVERSARIAL_AUDIT_V2.md` in a *new* branch rather than building new features on top of `s^{2m}[ω]`.
4. **Minimum mathematical changes required (once Stage Four + review clear):**
   - Add an **upstream Bhojpuri morphological segmenter** (splitting fused `हमनीके`/`ओकराके`/`खोलेके`, separating emphatic `-ए` `मालिके`/`मुल्के` and verb `लउके`, normalizing nukta `ड़`/`ड़`).
   - Expand the `के` lexicon beyond 5 entries (`के:WQ`, `के:INF`, `के:COP`, `के:PP_rel`, `के:DAT_poss`, `का`/`क` allomorphs) with an explicit **dialect parameter $d \in \mathcal{D}$**.
   - Replace hard binary `anim` rejection with **soft ranked features** (`human > animate > abstract/specific > inanimate`) above syntax.
   - Implement **recursive `GEN`**, **indexed argument slots** (zero overwrite), **integrated `CP`/`ADV` with subject control** (`VP_stem \⋆ ((S\×NP_s)/×(S\×NP_s))`), and **bounded-degree `MMCCG` (`d = 2–3`) with Eisner normal-form CKY** (keeping `E1` extraposition as an explicitly toggled unary rule `X \× Y ⇒ X /◇ Y`).
   - Add a small **`MILL1` proof-net checker** over core benchmark sentences (explicitly stating the external `r_i ≤ l_v` order-constraint store!).
5. **Experiments required *before* selecting the framework conclusively:**
   - **Stage Four blinded speaker elicitation (`P1–P9`)** with `4–6` speakers across `≥2` dialects, reporting **dialect-stratified IAA** via `scripts/compute_iaa_v2.py` (never averaging away dialect splits!).
   - **Head-to-head prototype bake-off** on the *same* `30–50` Stage-Four-validated sentences (incl. all 10 diagnostic phenomena + ungrammatical controls): compare minimal `MMCCG` vs. `D` vs. bug-fixed pregroup on coverage, false acceptance, spurious ambiguity count, parse time, and unique role-assignment accuracy.
   - **Source-disjoint held-out evaluation** (e.g., dev on `IIT-BHU` + constructed probes; held-out test on `UD_Bhojpuri-BHTB` + cleaned `BHLTR`), reporting **gold-tag ceiling vs. auto-segmented/OOV end-to-end** separately so OOV (`83.5%` in `v2`) never masquerades as grammar failure.
   - **Formal-grammar mentor review** signing off on slash modalities, `>B²_×`, `ke:CP`, `ke:WQ`, and `E1` restrictions.
6. **Unresolved questions requiring a native speaker or formal linguist:**
   - **For native Bhojpuri speakers (`P1–P9` in [`VALIDATION_GAPS_V3.md`](VALIDATION_GAPS_V3.md)):**
     - Does any dialect mark active transitive agents with `के`, or distinguish experiencer vs. ditransitive-goal case (verifying Bhatt 2003)? (`P1`)
     - Is inanimate/abstract `DOM` (`भाड़ा के लेके`, `मन के मोह लेता`, `कर्जा के निपटावल गइल`) driven by specificity, animacy, or verb class? (`P2`)
     - Which of the `6` preverbal and `18` postverbal ditransitive orders are natural vs. focus-marked vs. ungrammatical? (`P3`)
     - Does Saran `N + PL + ke` generalize across Western/Northern/Nepal Terai varieties, and how do postverbal `सऽ`/`सन`/`लो`/`सभे` interact with verb agreement? (`P4`)
     - Are dual-`के` bracketing and bare-animate reversals truly ambiguous in silent reading vs. disambiguated by prosody/default order? (`P5`)
     - Exact dialectal $\phi$-agreement paradigms (`डंटनी`, `देखनीं`, `-लस`/`-ल`/`-ले`/`-लक`) and spoken status of `ने`/`को`/`खातिर`/`बदे`/`ला`/`क`/`का`? (`P6, P7`)
     - Acceptable `CP` positions, switch-reference `CP`s, object sharing in `EV-IIT-0028`, and fused `ओकराके`/`खोलेके` vs. emphatic `मालिके`/`मुल्के` boundaries? (`P8, P9`)
   - **For a formal linguist / categorial-grammar mentor:**
     - Can `s^{2m}[ω]` + `UNIT-LL` reduce cleanly to a known rigid/cyclic fragment, or should it be formally retired?
     - Is `MMCCG` bounded degree `d = 2–3` enough for Bhojpuri causatives, `CP`s, and `EV-IIT-0896`-style multiple-`wh` clauses, or do attested discontinuities trigger `D` / Lambek–Grishin (`LG`)?
     - Should multi-predicate object sharing (`EV-IIT-0028`) use higher-order lexical sharing or a relevant contraction modality (`!L*`)?
     - How should allocutive agreement (`सऽ`/`सन`/`लो`) and `MILL1`'s non-conservativity for `D` / external `r_i ≤ l_v` store be formalized cleanly in Paper 1?
     - For Paper 2, what semantic loss is acceptable when projecting `MMCCG` modal locks and `CPM(FHilb)` ambiguity mixtures into `lambeq`?

---

## 10. Verified References & Links

*(Every DOI, arXiv ID, and ACL URL below was verified during Stage Five; items without a verified DOI list venue/bibliographic details honestly without inventing links.)*

- **Ambati, B. R., Deoskar, T., & Steedman, M. (2018).** *Hindi CCGbank: A CCG treebank from the Hindi dependency treebank.* *Language Resources and Evaluation* 52(1):67–100. DOI: `https://doi.org/10.1007/s10579-017-9379-6` | PMC: `https://pmc.ncbi.nlm.nih.gov/articles/PMC6954025/`
- **Baldridge, J. (2002).** *Lexically Specified Derivational Control in Combinatory Categorial Grammar.* PhD thesis, University of Edinburgh.
- **Baldridge, J., & Kruijff, G.-J. M. (2003).** *Multi-Modal Combinatory Categorial Grammar.* *EACL 2003*. ACL: `https://aclanthology.org/E03-1036/`
- **Bhatt, R. (2003).** *Experiencer Subjects.* MIT 24.956 course handout. URL: `https://web.mit.edu/rbhatt/www/24.956/dative.pdf` *(exact Bhojpuri/Magahi case claim flagged pending primary PDF check)*
- **Casadio, C., & Sadrzadeh, M. (2011).** *Cyclic pregroups and natural language.* *CEUR Vol-810*.
- **Casadio, C., & Sadrzadeh, M. (2014).** *Word Order Alternation in Sanskrit via Precyclicity in Pregroup Grammars.* In van Breugel et al. (eds.), *LNCS 8464* (Panangaden Festschrift).
- **Coecke, B., Grefenstette, E., & Sadrzadeh, M. (2013).** *Lambek vs. Lambek: Functorial Vector Space Semantics and String Diagrams for Lambek Calculus.* `https://arxiv.org/abs/1302.0393`
- **Coecke, B., Sadrzadeh, M., & Clark, S. (2010).** *Mathematical Foundations for a Compositional Distributional Model of Meaning.* *Linguistic Analysis* 36 (Lambek Festschrift). `https://arxiv.org/abs/1003.4394`
- **Debnath, A., & Shrivastava, M. (2019).** *A pregroup representation of word order alternation using Hindi syntax.* *NAACL-HLT 2019 SRW*, pp. 125–135. ACL: `https://aclanthology.org/volumes/N19-3/`
- **Debnath, A., & Shrivastava, M. (2023).** *Journal of Logic, Language and Information* 32(5):759–776. DOI: `https://doi.org/10.1007/s10849-023-09404-2`
- **Geometry-Aware Supertagging with Heterogeneous Dynamic Graph Convolutions (2023).** *CLASP 2023*. ACL: `https://aclanthology.org/2023.clasp-1.13.pdf`
- **Kartsaklis, D., Fan, I., Yeung, R., Pearson, A., Lorenz, R., Toumi, A., de Felice, G., Meichanetzidis, K., Clark, S., & Coecke, B. (2021).** *lambeq: An Efficient High-Level Python Library for Quantum NLP.* `https://arxiv.org/abs/2110.04236`
- **Lambek, J. (1958).** *The mathematics of sentence structure.* *American Mathematical Monthly* 65(3):154–170.
- **Lambek, J. (1999).** *Type grammar revisited.* *LACL 1997*, *LNCS 1582*.
- **Lambek, J. (2008).** *Pregroup Grammars and Chomsky's Earliest Examples.* *JoLLI* 17(2):141–160.
- **Lorenz, R., Pearson, A., Meichanetzidis, K., Kartsaklis, D., & Coecke, B. (2023).** *QNLP in Practice: Running Compositional Models of Meaning on a Quantum Computer.* *JAIR* 76:1305–1342. `https://arxiv.org/abs/2102.12846` | JAIR: `https://www.jair.org/index.php/jair/article/view/14329`
- **LVC in UD for South Asian Languages (2024).** *ACL 2024 MWE Workshop*. ACL: `https://aclanthology.org/2024.mwe-1.21.pdf`
- **Moot, R., & Piazza, M. (2001).** *Linguistic applications of first order multiplicative linear logic.* *JoLLI* 10(2):211–232.
- **Moot, R. (2013/2014a/b).** *Extended Lambek calculi and first-order linear logic.* `https://arxiv.org/abs/1305.6238`
- **Moot, R. (2015).** *Comparing and evaluating extended Lambek calculi.* `https://arxiv.org/html/1506.05561v1`
- **Moot, R. (2016).** *Proof nets for the Displacement calculus.* `https://arxiv.org/html/1606.01720v1`
- **Morrill, G., & Valentín, O. (2010).** *Displacement Calculus.* `https://arxiv.org/pdf/1004.4181`
- **Morrill, G., Valentín, O., & Fadda, M. (2011).** *The Displacement Calculus.* *JoLLI* 20(1):1–48. DOI: `https://doi.org/10.1007/s10849-010-9129-2`
- **Morrill, G., & Valentín, O. (2018).** *Spurious Ambiguity and Focalization.* *Computational Linguistics* 44(2):285–338. MIT Press: `https://direct.mit.edu/coli/article/44/2/285/1604/Spurious-Ambiguity-and-Focalization`
- **Naik et al. (2026a/b).** *When Does Grammar Help Quantum Natural Language Processing? A Controlled Study of Hindi Sentiment and Negation* (`arXiv:2612.30698v1`, `https://arxiv.org/abs/2612.30698`) and *Scrambling Is Not Role Reversal: Karaka-Typed Pregroup…* (`arXiv:2612.30698v2`, `https://arxiv.org/html/2612.30698v2`). *(See also Hindi sentiment QNLP pipeline `https://arxiv.org/pdf/2607.16765`.)*
- **Ojha, A. K. (2019).** *English–Bhojpuri SMT System: Insights from the Karaka Model.* PhD thesis, JNU. `arXiv:1905.02239`
- **Ojha, A. K., & Zeman, D. (2020).** *Universal Dependency Treebanks for Low-Resource Indian Languages: The Case of Bhojpuri.* *WILDRE5*, pp. 33–38. ACL: `https://aclanthology.org/2020.wildre-1.7/`
- **Ojha, A. K., Priya, K., et al. (2021).** *IIT-BHU / Project Varanasi Bhojpuri linguistic resources.* `https://arxiv.org/html/2004.13945v2`
- **Schiffer, L. K., Kuhlmann, M., & Satta, G. (2022).** *Tractable Parsing for CCGs of Bounded Degree.* *Computational Linguistics* 48(3):593–633. DOI: `https://doi.org/10.1162/coli_a_00441` | ACL: `https://aclanthology.org/2022.cl-3.4/`
- **Shukla, S. (1981).** *Bhojpuri Grammar.* Georgetown University Press.
- **Slavnov, S. (2023).** *Making first order linear logic a generating grammar.* *Logical Methods in Computer Science (LMCS)* 19(4). `https://lmcs.episciences.org/12566` | `https://arxiv.org/html/2206.08955v5`
- **Steedman, M. (2000).** *The Syntactic Process.* MIT Press.
- **Thakur Lohar, G. (2020/2021).** *A Grammar of Bhojpuri* (Bara–Parsa variety, Tribhuvan University).
- **Wijnholds, G., & Sadrzadeh, M. (2022/2023).** *Categorical Vector Space Semantics for Lambek Calculus with a Relevant Modality.* *Compositionality*. `https://compositionality.episciences.org/13521/pdf`
- **Yeung, R., & Kartsaklis, D. (2021).** *A CCG-Based Version of the DisCoCat Framework.* `https://arxiv.org/html/2105.07720v3`
- ***First-Order Intuitionistic Linear Logic and Hypergraph Languages* (2025).** *LIPIcs ICALP 2025:170*. `https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2025.170` | `https://arxiv.org/pdf/2502.05816`
- ***Honorific Expansion and the Loss of Number Agreement in Bhojpuri* (2026).** *MRR Journal* (Saran dialect). `https://mrrjournal.in/counter/d/4-4-74/MRR20264474.pdf`
- ***Efficient Generation of Parameterised Quantum Circuits from Large… (DisCoCirc / lambeq extension)* (2025).** `https://arxiv.org/html/2505.13208v1`
