# Mathematical Derivations (`grammar_v2` — Machine-Verified Proof Traces)

Every derivation below is copied verbatim from [`grammar_v2/sample_proof_traces_v2.txt`](grammar_v2/sample_proof_traces_v2.txt), produced by [`grammar_v2/pregroup_v2.py`](grammar_v2/pregroup_v2.py) via bounded BFS over free-pregroup contractions and restricted Debnath & Shrivastava (2019) / Casadio & Sadrzadeh (2014) `(;ll)` / `(;rr)` rewrites.

- **Legend:**
  - `x^l`, `x^r`, `x^ll`, `x^rr`: left/right single and double adjoints.
  - `s^rr[x]`: sentence spine raised by `RR-WRAP` carrying wrap-owner `x` (`PRECYCLIC_RULES.md` §3).
  - Confluent contractions `x^(k) · x^(k+1) → 1` fire immediately after each rewrite, recording `(slot_role → arg_block_id)` wires.
  - `roles={...}` is read directly off those contraction wires (never from an oracle or `permutations()`).

---

## 1. Hindi Baseline Sanity Checks (Debnath & Shrivastava 2019)

### 1.1 `गाना टीना ने गाया` (`OSV`, ergative Hindi) — `PASS` (`1` reading, `4` precyclic steps)

```text
Lexical types: गाना:N | टीना:N | ने:ne:κ1(ERG) | गाया:V_erg_trans
Stage 1:
  - S1_BARE[गाना]: o (PO:n<=o)
  - S1_PP[टीना ने/ne:κ1(ERG)]: n · n^r · n -> n [n·n^r->1]
  - S1_VERB[गाया]: o^r · n^r · s
Stage 2 (exact type-level rewrites):
  - [INIT] Stage-2 start (2 locked args, 2 verb slots)  ==>  o · n · o^r · n^r · s
  - [LL-SLOT] (o^r · n^r) ;ll (n^r · o^l) [D&S Eq.7]  ==>  o · o^l · s
  - [RR-WRAP] (o · (o^l · s)) ;rr ((o^r · s^rr[o]) · o) [D&S Eq.8]  ==>  o^r · s^rr[o] · o
  - [LL-DISCH] (o^r · s^rr[o]) ;ll (s^rr · o^l) [scoped discharge]  ==>  s^rr
  - [UNIT-LL] (s^rr · 1) ;ll (1 · s)  ==>  s
Wire-extracted roles: {'n': 'टीना ने', 'o': 'गाना'}
```

*(Note exact correspondence to D&S 2019 p. 129: `(o)(n)(o^r n^r s) ;ll (o)(n)(n^r o^l s) → (o)(o^l s) ;rr (o^r s^{rr})(o) ;ll (s^{rr} o^l)(o) → s^{rr} ;ll s`.)*

### 1.2 `किताब सीता को राम ने दी` (`OISV`, Hindi ditransitive) — `PASS` (`1` reading, `5` precyclic steps)

```text
Stage 1:
  - S1_BARE[किताब]: o (PO:n<=o)
  - S1_PP[सीता को/ko:κ4(DAT)]: n · n^r · p -> p [n·n^r->1]
  - S1_PP[राम ने/ne:κ1(ERG)]: n · n^r · n -> n [n·n^r->1]
  - S1_VERB[दी]: o^r · p^r · n^r · s
Stage 2:
  - [INIT] Stage-2 start (3 locked args, 3 verb slots)  ==>  o · p · n · o^r · p^r · n^r · s
  - [LL-SLOT] (p^r · n^r) ;ll (n^r · p^l) [D&S Eq.7]  ==>  o · p · n · o^r · n^r · p^l · s
  - [LL-SLOT] (o^r · n^r) ;ll (n^r · o^l) [D&S Eq.7]  ==>  o · p · o^l · p^l · s
  - [RR-WRAP] (p · (o^l · p^l · s)) ;rr ((o^r · p^r · s^rr[p]) · p) [D&S Eq.8]  ==>  p^r · s^rr[p] · p
  - [LL-DISCH] (p^r · s^rr[p]) ;ll (s^rr · p^l) [scoped discharge]  ==>  s^rr
  - [UNIT-LL] (s^rr · 1) ;ll (1 · s)  ==>  s
Wire-extracted roles: {'n': 'राम ने', 'o': 'किताब', 'p': 'सीता को'}
```

*(Note why `o · o^r` disappears inside step 4: `RR-WRAP` turns `(o^l · p^l · s)` into `(o^r · p^r · s^rr[p])`, which immediately cancels `o · o^r → 1` on its left!)*

---

## 2. Bhojpuri Preverbal Word-Order Derivations (`bho_poly_ke+anim`)

### 2.1 `किताब सीता के राम देलस` (`OISV`) — `PASS` (`1` reading, `5` steps)

Identical Stage-2 proof shape to §1.2, **without** `ने` or `को` — subject `राम` carries `n_3nh` agreeing with `देलस` (`o^r · p^r · n_3nh^r · s`):

```text
  - [INIT]     o · p · n_3nh · o^r · p^r · n_3nh^r · s
  - [LL-SLOT]  (p^r · n_3nh^r) ;ll (n_3nh^r · p^l)  ==>  o · p · n_3nh · o^r · n_3nh^r · p^l · s
  - [LL-SLOT]  (o^r · n_3nh^r) ;ll (n_3nh^r · o^l)  ==>  o · p · o^l · p^l · s
  - [RR-WRAP]  (p · (o^l · p^l · s)) ;rr ((o^r · p^r · s^rr[p]) · p)  ==>  p^r · s^rr[p] · p
  - [LL-DISCH] (p^r · s^rr[p]) ;ll (s^rr · p^l)  ==>  s^rr
  - [UNIT-LL]  (s^rr · 1) ;ll (1 · s)  ==>  s
Wire-extracted roles: {'n_3nh': 'राम', 'o': 'किताब', 'p': 'सीता के'}
```

### 2.2 `राम किताब सीता के देलस` (`SOIV`) — `PASS` (`1` reading, `6` steps)

```text
  - [INIT]     n_3nh · o · p · o^r · p^r · n_3nh^r · s
  - [RR-ARG]   (o · p) ;rr (p^rr · o)  ==>  n_3nh · p^rr · p^r · n_3nh^r · s
  - [LL-SLOT]  (p^r · n_3nh^r) ;ll (n_3nh^r · p^l)  ==>  n_3nh · p^rr · n_3nh^r · p^l · s
  - [LL-SLOT]  (p^rr · n_3nh^r) ;ll (n_3nh^r · p)  ==>  p · p^l · s
  - [RR-WRAP]  (p · (p^l · s)) ;rr ((p^r · s^rr[p]) · p)  ==>  p^r · s^rr[p] · p
  - [LL-DISCH] (p^r · s^rr[p]) ;ll (s^rr · p^l)  ==>  s^rr
  - [UNIT-LL]  (s^rr · 1) ;ll (1 · s)  ==>  s
Wire-extracted roles: {'o': 'किताब', 'n_3nh': 'राम', 'p': 'सीता के'}
```

### 2.3 `किताब राम सीता के देलस` (`OSIV` — **Zero `s` Modification!**) — `PASS` (`2` steps)

```text
  - [INIT]     o · n_3nh · p · o^r · p^r · n_3nh^r · s
  - [LL-ARG]   (o · n_3nh) ;ll (n_3nh · o^ll)  ==>  n_3nh · o^ll · p · o^r · p^r · n_3nh^r · s
  - [LL-SLOT]  (o^r · p^r) ;ll (p^r · o^l)  ==>  s
Wire-extracted roles: {'p': 'सीता के', 'o': 'किताब', 'n_3nh': 'राम'}
```

*(Step 3 triggers the exact cascade: `p · p^r → 1`, then `o^ll · o^l → 1` since $(o^{ll})^r = o^l$, then `n_3nh · n_3nh^r → 1`!)*

### 2.4 `सीता के किताब राम देलस` (`IOSV` — **Zero `s` Modification!**) — `PASS` (`2` steps)

```text
  - [INIT]     p · o · n_3nh · o^r · p^r · n_3nh^r · s
  - [RR-ARG]   (o · n_3nh) ;rr (n_3nh^rr · o)  ==>  p · n_3nh^rr · p^r · n_3nh^r · s
  - [LL-SLOT]  (n_3nh^rr · p^r) ;ll (p^r · n_3nh)  ==>  s
Wire-extracted roles: {'o': 'किताब', 'p': 'सीता के', 'n_3nh': 'राम'}
```

*(Note `(n_3nh^rr)^ll = n_3nh`, so `p · p^r → 1` and `n_3nh · n_3nh^r → 1` immediately!)*

---

## 3. Bhojpuri `के` Polymorphism, Plural Clitics & Experiencers

### 3.1 Dual-`के` Genuine Ambiguity: `राम के भाई सोहन के किताब देलस` — `PASS` (`2` readings with `anim_agent=True`)

- **Reading 1 (`के₁=DAT`, `के₂=GEN`, `ISOV`, 4 precyclic steps):**
  - Stage 1: `[राम के]_p`, `[भाई]_n_3nh`, `[सोहन के किताब]_o`
  - Stage 2: `p · n_3nh · p^r · n_3nh^r · s ;ll p · p^l · s ;rr p^r · s^rr[p] · p ;ll s^rr ;ll s`
  - Roles: `{'o': 'सोहन के किताब', 'n_3nh': 'भाई', 'p': 'राम के'}` (*"The brother gave Sohan's book to Ram."*)
- **Reading 2 (`के₁=GEN`, `के₂=DAT`, `SIOV`, 0 precyclic steps):**
  - Stage 1: `[राम के भाई]_n_3nh`, `[सोहन के]_p`, `[किताब]_o`
  - Stage 2: `INIT ==> s`
  - Roles: `{'o': 'किताब', 'p': 'सोहन के', 'n_3nh': 'राम के भाई'}` (*"Ram's brother gave Sohan a book."*)

*(Without `require_animate_agent=True`, pure syntax returns `4` readings, additionally permitting inanimate `किताब` / `सोहन के किताब` as giver.)*

### 3.2 Plural Clitic Pre-Postposition: `हम लड़का लोग के देखनी` — `PASS` (`1` reading)

```text
  - S1_BARE[हम]: n_1sg (LEX)
  - S1_PP[लड़का लोग के/ke:DOM(κ2)]+PL(लोग): n · n^r · o -> o [n·n^r->1]
  - S1_VERB[देखनी]: o^r · n_1sg^r · s
  - [INIT]  ==>  s
Wire-extracted roles: {'o': 'लड़का लोग के', 'n_1sg': 'हम'}
```

### 3.3 Scrambled Experiencer: `भूख हमरा के लागल_बा` — `PASS` (`1` reading, `4` steps)

```text
  - S1_BARE[भूख]: n_nom (PO:n_3nh<=n_nom)
  - S1_PP[हमरा के/ke:EXP]: n · n^r · exp -> exp [n·n^r->1]
  - S1_VERB[लागल_बा]: n_nom^r · exp^r · s
  - [INIT]     n_nom · exp · n_nom^r · exp^r · s
  - [LL-SLOT]  (n_nom^r · exp^r) ;ll (exp^r · n_nom^l)  ==>  n_nom · n_nom^l · s
  - [RR-WRAP]  (n_nom · (n_nom^l · s)) ;rr ((n_nom^r · s^rr[n_nom]) · n_nom)  ==>  n_nom^r · s^rr[n_nom] · n_nom
  - [LL-DISCH] (n_nom^r · s^rr[n_nom]) ;ll (s^rr · n_nom^l)  ==>  s^rr
  - [UNIT-LL]  (s^rr · 1) ;ll (1 · s)  ==>  s
Wire-extracted roles: {'exp': 'हमरा के', 'n_nom': 'भूख'}
```

### 3.4 Marked Postverbal Extraposition (`E1=True` ONLY): `बाप थम्हवलन पान के बीड़ा` — `PASS` (`1` extraposition)

```text
  - [INIT]         n_3h · o^r · n_3h^r · s · o
  - [EXTRAPOSE-E1] (o^r ... s) => (... s · o^l) [marked postverbal extraposition]  ==>  s
Wire-extracted roles: {'n_3h': 'बाप', 'o': 'पान के बीड़ा'}
```

*(Strictly **unprovable** when `allow_extraposition=False`.)*

---

## 4. Machine-Verified Negative (Unprovable) Examples

| Negative Input (`bho_poly_ke+anim`) | Result | Exact Primary Diagnostic (Why No Proof Exists) |
| --- | :---: | --- |
| `राम पढ़लस किताब` (`SVO`, `E1=False`) | **FAIL** | `no_type_level_proof_to_s:reduced_start=n_3nh · o^r · n_3nh^r · s · o visited=4` (only 4 states reachable; `s^0` cannot be crossed!) |
| `हम लड़का के लोग देखनी` (`*N+के+PL`) | **FAIL** | Stage-1 rejects `plural_clitic_after_postposition:के_लोग` on all noun-postposition branches (`ke:CP` fails as `cp_marker_on_noun` on last branch) |
| `हम रउआ के देखलस` (`1sg` vs. `3nh`) | **FAIL** | `type_mismatch:args={'n_1sg': 1, 'o': 1}_vs_verb_slots={'o': 1, 'n_3nh': 1}` (Multiset Conservation Theorem rules out proof in $O(1)$!) |
| `राम ने किताब पढ़लस` (Hindi `ने`) | **FAIL** | `oov_or_unlicensed_token:ने` |
| `राम किताब के पढ़लस` (inanimate DOM) | **FAIL** | `inanimate_dom_blocked:किताब_के` on `ke:DOM`, arity/type mismatch on all other `के` entries |
| `के राम सीता किताब देलस` (dangling `के`) | **FAIL** | `dangling_postposition:के` |

*(Minor reporting note: `last_err` displays the last tried `product()` branch — e.g. `ke:CP` — while `diagnostics` preserves the substantive Stage-2 mismatch messages. Future `v2.1` can rank diagnostics by deepest progress.)*
