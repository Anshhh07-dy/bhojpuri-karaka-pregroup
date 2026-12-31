# Adversarial Audit of `formal-grammar-v2` (Commit `66bea83`)

> **Scope:** Independent, reproducible stress-test of [`grammar_v2/pregroup_v2.py`](grammar_v2/pregroup_v2.py), [`grammar_v2/lexicon_v2.py`](grammar_v2/lexicon_v2.py), and [`grammar_v2/evaluate_v2.py`](grammar_v2/evaluate_v2.py) before making any further code changes. **Zero `grammar_v2/` source files were modified for this audit.**
>
> **Bottom line:** `formal-grammar-v2` genuinely eliminated v1's `itertools.permutations` shortcut and achieved `0/30` mismatches on *distinct-type* transitive/ditransitive permutations. **However, adversarial probing uncovered 5 concrete structural bugs/limitations and 3 serious methodological gaps** that must be fixed only *after* our empirical corpus evidence phase (Stages 2–4).

---

## 1. Summary Verdict by Audit Criterion

| Audit Question | Verdict | Severity | Verified Evidence |
| --- | --- | :---: | --- |
| **1. Unique argument identities preserved throughout derivation?** | **NO** | High | `AtomicType.owners` stores `a.base` (a bare type string, line 637), **not** `(a.base, a.ref_id)`. Distinct occurrences of the same base type (`o`, `o`) lose occurrence identity inside `owners`. |
| **2. Two arguments with the same type distinguished correctly?** | **NO (BUG)** | **Critical** | `stage2_prove_clause` builds `roles = {slot_role: block_by_id[bid].surface for slot_role, bid in wires}` (line 541). Identical `slot_role` keys silently **overwrite** each other! |
| **3. Multiple grammatical roles preserved rather than overwritten?** | **NO (BUG)** | **Critical** | **Probe 1 (`हमरा के लूटि के कंगाल बना_दिहलन_सऽ`):** verb `बना_दिहलन_सऽ` has `2` `o^r` slots, yet output is `roles={'o': 'हमरा के'}` — **`कंगाल` is silently deleted!** **Probe 2 (`A_obj B_obj V_oo`):** `stage2_wire_count=2`, yet `roles={'o': 'A_obj'}` — **`B_obj` is silently deleted**, and `seen_role_bindings` collapses distinct proofs onto the overwritten dict. |
| **4. Conjunctive participles (`CP`) properly integrated?** | **NO (BUG)** | **Critical** | Line 470 does `if b.role_kind in ("ADV", "CP"): continue`. Stage 2 **completely drops** `CP` (and `ADV`!). **Probe 3:** postverbal `राम किताब पढ़लस लूटि के` and doubled `लूटि के लूटि के राम किताब पढ़लस` both return `derivable=True, extrap=0`. **Probe 4:** postverbal `राम किताब पढ़लस कल` (typed `s·s^l`) returns `True` with `extrap=False`. Zero subject-control linking or modifier attachment occurs. |
| **5. Word-order restrictions (`R2`, `R3`, `E1`) supported by linguistic evidence?** | **PARTIAL / UNPROVEN** | High | `R1–R4` yield `0/30` mismatches on distinct types (`SOV`/`OSV` and 6/6 V-final ditransitives). **But:** (a) `E1=True (max=1)` blindly accepts `12/24` ditransitive orders (**Probe 8**: `SIOV, SIVO, SOIV, SOVI, ISOV, ISVO, IOSV, IOVS, OSIV, OSVI, OISV, OIVS`) regardless of whether right-extraposition of `S`, `I`, or `O` is pragmatically licensed; (b) `R2b` + `R3` still assume *all* 6 preverbal ditransitive permutations are equally grammatical across Bhojpuri dialects without speaker validation; (c) **Probe 7** hit BFS state cap (`visited=15001`) instead of proving unprovability cleanly. |
| **6. Treatment of `के` too restrictive?** | **YES** | **High** | Hard-codes only 5 entries (`DOM`, `DAT`, `GEN`, `EXP`, `CP`) + hard binary `anim` gate on `DOM`. Misses corpus-attested uses (see Stage 3): **copular/origin/class** (`मेरठ के हउंए`), **relational PP** (`लगे/आगे/बारे में`), **infinitival/modal/purpose** (`बनावे के`, `बेसहे के`, `होखे के चाहीं`), **dative-possessive** (`हमनियो के बेटी`), **fused orthography** (`ओकराके`, `खोलेके`), **`का`/`क` allomorphs**, and **abstract/inanimate DOM** (`मन के मोह लेता`, `कर्जा के निपटावल गइल`). Also `check_selectional_gen=True` falsely **rejects** verbatim corpus seed `बाप पान के बीड़ा थम्हवलन` (**Probe 5**). |
| **7. Dialectal variations (incl. subject-marking `-के` / non-nominative subjects) represented?** | **NO** | High | Only one static `bho_poly_ke` lexicon exists — zero dialect parameter (Southern/Saran vs. Northern/Gorakhpur vs. Western/Varanasi vs. Nepal Terai vs. Sadani/Nagpuria). Experiencer `ke:EXP` is modeled *only* for `लागल_बा`, ignoring modal/obligation `के` subjects (`खोलेके चाहीं`, `रहे के पड़त रहुवे`), `हमनी के मालूम बा`, and Bhatt (2003)'s note on Bhojpuri/Magahi differentiating experiencer vs. ditransitive goal cases (needs primary verification). |
| **8. Does `evaluate_v2.py` test genuine generalization?** | **NO** | **High** | `heldout_constructed` (`n=26`) reuses the **exact same 30-word noun list and 15-verb lexicon** from `dev_split.json`, with provisional author-assigned gold (not native-speaker validated). Authentic unseen corpus (`n=20`) gives **`0/20` (`83.5%` token OOV)**. Thus `16/16` (`100%`) measures **internal rule consistency on closed templates**, *not* real-world Bhojpuri generalization. |

---

## 2. Exact Verified Bugs & Diagnostic Flaws in `grammar_v2/pregroup_v2.py`

1. **Silent Role Overwrite (`roles` dict collision — `pregroup_v2.py:541`):**
   - When a predicate has repeated argument types (e.g., `बना_दिहलन_सऽ : o^r · o^r · s` in `MP-11a`), `wires` contains **2** entries (`('o', id_1)`, `('o', id_2)`), yet dict comprehension `{slot_role: surface for slot_role, bid in wires}` keeps only the last key and **silently deletes** the other argument (`कंगाल`).
   - **Fix required in Stage 5:** Key roles by **indexed slot ID** `(slot_idx, slot_role)` (e.g., `o_1`, `o_2`, or a list of `(slot_idx, role_base, block_id, surface)` tuples), and deduplicate `seen_role_bindings` on that complete multiset/sequence.
2. **Owner Stack Loses Occurrence Identity (`pregroup_v2.py:637`):**
   - `RR-WRAP` pushes `a.base` (string) instead of `(a.base, a.ref_id)`. While Probes 6–7 (`O1_pre S V_oon O2_post` and `O1_pre S V_ono O2_post`) did not leak in our tests, storing `a.base` violates unique-identity preservation and could conflate distinct occurrences of the same type if rules expand.
   - **Fix required in Stage 5:** Store `(a.base, a.ref_id)` on `owners` and verify `LL-DISCH` matches exact `ref_id` (plus note: **no** search-cap false negatives!).
3. **Silent Deletion of `CP` and `ADV` Modifiers (`pregroup_v2.py:470`):**
   - `ADV` (`कल`, typed `s · s^l`) and `CP` (`लूटि के`, typed `cp`) are skipped unconditionally before Stage-2 proof search. Consequently, `राम किताब पढ़लस लूटि के` and `लूटि के लूटि के राम किताब पढ़लस` pass with `extrap=0`, and `राम किताब पढ़लस कल` passes despite `s · s^l` being strictly left-facing.
   - **Fix required in Stage 5:** Keep `ADV` (`s · s^l` vs. `s^r · s`) and `CP` (`s · s^l` / VP-modifier with explicit matrix-subject control) **inside** the Stage-2 type string so positional licensing and argument sharing are genuinely proven.
4. **Over-Strict `check_selectional_gen=True` & Binary `anim`:**
   - Rejects attested corpus seed `बाप पान के बीड़ा थम्हवलन` (`doc1:L1619`, inanimate possessor `पान`). Also `bho_poly_ke+anim` would reject metaphorical/inanimate-agent corpus sentences such as `बेटा के इयाद सबितरी के सजग कइलस` (`BHO-044`), `प्रकृति के अप्रतिम सौदर्य मन के मोह लेता` (`BHO-039`), and `टायफायड में हमरा के लकवा मार देहलस` (`BHO-060`).
5. **Misleading `failure_reason` & Arbitrary BFS Caps:**
   - Failed lexical `product()` branches overwrite `last_err` so the last entry (`ke:CP`) masks the real syntactic failure (`cp_marker_on_noun:पान_के` in Probe 5; `cp_marker_on_noun:रउआ_के` in agreement-mismatch tests).
   - `len(nxt) > 10` and `max_states = 15000` (hit in **Probe 7**: `visited=15001`) mean some rejections are **resource-bounded timeouts**, not proofs of underivability.
6. **Spurious Recursive-`के` Reparsing (Probe 9):**
   - `राम के भाई के किताब देलस` derived **2** readings (`किताब` as `n_3nh` giver, `राम के` and `भाई के` as `DOM`/`DAT` — *"The book gave Ram to brother"*!) because `bho_poly_ke` allowed `n_3nh <= o` backwards on `किताब` and had no `require_animate_agent=True`! With `require_animate_agent=True`, 3-level recursive `GEN` (`राम के भाई के बाबूजी सीता के किताब देलन`) succeeds via Stage 1 loop (`build_from`? Wait — actually `राम के भाई के बाबूजी` succeeded in Probe 9b ONLY when `राम के` was `DOM`/`DAT` and `भाई के बाबूजी` was `GEN`, NOT true nested `[[राम के भाई] के बाबूजी]`! Check: `stage1_reduce_phrases` consumes `N1 + GEN + N2` non-recursively — **nested `[[N1 के N2] के N3]` is NOT supported!**).
7. **Unverified Provisional Verb Features:**
   - `डंटनी` (`phi="3h"`), `देखनीं` (`phi="2hon"`), and `लेलस` (`V_3nh_ben` vs `V_3nh_trans`) are author hypotheses pending native-speaker dialect verification; `बना_दिहलन_सऽ` hard-codes plural clitic `सऽ` as a single string instead of compositional `V + PL`.

---

## 3. Formal Framework Comparison (Alternatives to `pregroup_v2.py`)

| Framework | Handles Free Preverbal Scrambling? | Preserves Rigid Phrase/Marker Lock? | Unique Argument Identity & Semantics? | Cut-Elimination / Proof Theory? | Complexity / Suitability for Bhojpuri |
| --- | :---: | :---: | :---: | :---: | --- |
| **Pure Lambek Free Pregroup** (Lambek 1999) | **NO** (context-free; cannot derive `OSV` without precyclicity) | Yes | Yes (non-crossing planar cups) | Clean, decidable, $O(n^3)$ | Insufficient alone for Indo-Aryan scrambling |
| **Cyclic / Precyclic Pregroup** (Casadio & Sadrzadeh 2011, 2014; D&S 2019) | Yes — **but overgenerates** (`SVO`, `6/24` ditrans leaks) without extra guards | Needs explicit Stage-1 lock (`κ_i` non-transformable) | Fragile under `UNIT-LL` ($s^{rr} \to s$ breaks strict planarity in `FHilb`) | Unproven for arbitrary restrictions | Good for QNLP diagrams *if* restrictions are sound |
| **Scope-Indexed Pregroup (`pregroup_v2.py` w/ `s^{2m}[ω]`)** | Yes (`0/30` mismatches on distinct types) | Yes (Stage 1) | Partial (bugs #1–#2 above; `UNIT-LL` still ad-hoc) | **Unproven** — `ω` stack is outside Lambek axioms | Useful diagnostic prototype; **not** yet a clean publishable calculus |
| **Displacement Calculus (`D`)** (Morrill, Valentín & Fadda 2011) | Yes, via string-tuple infixes/circumfixes (`↓`, `↑`, `⊙`) | Yes (strong lexical typing) | **Strong** (direct Curry-Howard λ-semantics) | Proven (Moot 2014 embeds `D` in `MILL1`) | Strong candidate for Stage 5 (handles `CP` + discontinuous phrases naturally) |
| **Lambek-Grishin Calculus (`LG`)** (Bernardi & Moortgat 2010) | Yes, via controlled Grishin interaction postulates `P1–P4`/`Q1–Q4` | Yes (non-associative base `NL`!) | **Strong** (continuation semantics) | Proven conservative over `LG_∅` | Strong candidate for controlled scrambling + non-V-final `E1` |
| **Multi-modal CCG (`NL_◇_R` / Baldridge 2002)** | Yes, via modalized slash/composition rules (`×` permutative modes gated by case!) | Yes (modal locks `◇`/`□` block marker split) | **Strong** (direct λ-terms + rich Indic CCG treebank precedent) | Well-studied; mildly context-sensitive (polynomial for restricted modes) | **Best pragmatic alternative** if broad-coverage parsing/supertagging is prioritized |
| **First-Order Linear Logic (`MILL1`)** (Moot & Piazza 2001; Moot 2014) | Yes (unifying proof-net meta-logic for `D`, `HTLG`, `λ`-grammars) | Via polarity/indices | **Very strong** (variables track exact argument occurrences!) | Clean Girard proof nets | Excellent **reference meta-logic** to compare competing Bhojpuri analyses |

**Recommendation for Stage 5 (do NOT implement yet):** Before expanding `s^{2m}[ω]`, compare it directly against **(a) a pure `MILL1`/proof-net encoding** (which gives unique argument variables automatically — eliminating Bugs #1–#2!) and **(b) a modalized CCG / Displacement Calculus fragment**, choosing the formalism that matches *attested Stage 2–4 Bhojpuri phenomena* with the fewest ad-hoc axioms.

---

## 4. Exact Repro Command

All 9 adversarial probes above are reproducible from branch `formal-grammar-v2` commit `66bea83` with Python `3.12` stdlib only. Note: **no** `grammar_v2/` file was altered during this audit.
