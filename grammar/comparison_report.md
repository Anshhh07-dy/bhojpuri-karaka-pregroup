# Pregroup Grammar Comparison: Hindi `κ_i` vs. Bhojpuri-Adapted Grammars

Generated reproducibly by `grammar/evaluate_grammars.py` using `grammar/pregroup_engine.py`.

| ID | Lang | Sentence | Exp | Hindi `κ_i` | Bho Mono-`के` | Bho Poly-`के` | Poly+Anim | Poly+Anim+Extrap | Notes |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| HI-01 | hi | `राम ने कल किताब देखा` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi ERG2 reference |
| HI-02 | hi | `किताब कल राम ने देखा` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi ERG2 scrambled |
| HI-03 | hi | `किताब ने कल राम देखा` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi ERG2 role-reversed |
| HI-04 | hi | `राम ने सीता को किताब दी` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi DAT reference |
| HI-05 | hi | `किताब सीता को राम ने दी` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi DAT V3 scramble (preprint Fig 1) |
| HI-06 | hi | `सीता ने राम को किताब दी` | ✓ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi DAT role-reversed |
| HI-07 | hi | `ने राम किताब देखा` | ✗ | FAIL | FAIL | FAIL | FAIL | FAIL | Detached marker must fail |
| BHO-01 | bho | `राम किताब पढ़लस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Past trans, no ne, bare inanimate obj |
| BHO-02 | bho | `किताब राम पढ़लस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Scrambled OSV bare obj |
| BHO-03 | bho | `मोहन सोहन देखलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (2) | PASS (2) | Two unmarked animates (tests ambiguity!) |
| BHO-04 | bho | `मोहन सोहन के देखलस` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | DOM ke, no ne |
| BHO-05 | bho | `सोहन के मोहन देखलस` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | Scrambled OSV DOM ke |
| BHO-06 | bho | `सोहन मोहन के देखलस` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | Role-reversed DOM ke |
| BHO-07 | bho | `राम सीता के किताब देलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Ditransitive ke (no ne/ko) |
| BHO-08 | bho | `किताब सीता के राम देलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Scrambled OISV ditransitive ke |
| BHO-09 | bho | `सीता राम के किताब देलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Role-reversed ditransitive ke |
| BHO-10 | bho | `राम के भाई किताब देलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Possessive ke (note: missing recip -> fails ditrans!) |
| BHO-11 | bho | `कुशल के बाबूजी सरिता के डंटनी` | ✓ | FAIL | FAIL | PASS (1) | PASS (1) | PASS (1) | Real IIT-BHU doc4:L29275: ke(GEN) + ke(DOM) |
| BHO-12 | bho | `सरिता के कुशल के बाबूजी डंटनी` | ✓ | FAIL | FAIL | PASS (2) | PASS (2) | PASS (2) | Scrambled dual-ke |
| BHO-13 | bho | `राम के भाई सोहन के किताब देलस` | ✓ | FAIL | FAIL | PASS (4) | PASS (2) | PASS (2) | Dual ke: GEN + DAT in ditransitive |
| BHO-14 | bho | `सोहन के राम के भाई किताब देलस` | ✓ | FAIL | FAIL | PASS (4) | PASS (2) | PASS (2) | Scrambled dual-ke ditransitive |
| BHO-15 | bho | `सुकन्या बच्चा खातिर दूध लेलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Benefactive खातिर |
| BHO-16 | bho | `बच्चा खातिर सुकन्या दूध लेलस` | ✓ | FAIL | PASS (2) | PASS (2) | PASS (1) | PASS (1) | Scrambled benefactive खातिर |
| BHO-17 | bho | `मोहन सरिता से बात_कइलस` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | Comitative से |
| BHO-18 | bho | `हमरा के भूख लागल_बा` | ✓ | FAIL | FAIL | PASS (1) | PASS (1) | PASS (1) | Experiencer ke |
| BHO-19 | bho | `भूख हमरा के लागल_बा` | ✓ | FAIL | FAIL | PASS (1) | PASS (1) | PASS (1) | Scrambled experiencer ke |
| BHO-20 | bho | `हम रउआ के देखनी` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | 1sg verb agreement match |
| BHO-21 | bho | `रउआ हमरा के देखनीं` | ✓ | FAIL | PASS (1) | PASS (1) | PASS (1) | PASS (1) | 2hon verb agreement match |
| BHO-22 | bho | `हम रउआ के देखलस` | ✗ | FAIL | FAIL | FAIL | FAIL | FAIL | Agreement mismatch (1sg subj + 3nh verb) must fail |
| BHO-23 | bho | `पान के बाप बीड़ा थम्हवलन` | ✗ | FAIL | FAIL | PASS (1) | PASS (1) | PASS (1) | Intended split-genitive; tests syntactic '[paan's father]' re-parse! |
| BHO-23b | bho | `के बाप पान बीड़ा थम्हवलन` | ✗ | FAIL | FAIL | FAIL | FAIL | FAIL | Detached leading 'के' marker must fail |
| BHO-24 | bho | `बाप थम्हवलन पान के बीड़ा` | ✓ | FAIL | FAIL | FAIL | FAIL | PASS (1) | Postverbal object (requires extraposition) |
| BHO-25 | bho | `मोहन बात_कइलस सरिता से` | ✓ | FAIL | FAIL | FAIL | FAIL | PASS (1) | Postverbal oblique से (requires extraposition) |
| BHO-26 | bho | `राम ने किताब पढ़लस` | ✗ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi 'ne' probe on Bhojpuri verb |
| BHO-27 | bho | `राम ने सीता को किताब देलस` | ✗ | PASS (1) | FAIL | FAIL | FAIL | FAIL | Hindi 'ne/ko' probe on Bhojpuri verb |

### Summary (hi, n=7)

- **hindi_karaka**: `7/7` match expected derivability | `0` ambiguous (>1 distinct role binding)
- **bho_mono_ke**: `1/7` match expected derivability | `0` ambiguous (>1 distinct role binding)
- **bho_poly_ke**: `1/7` match expected derivability | `0` ambiguous (>1 distinct role binding)
- **bho_poly_ke_anim**: `1/7` match expected derivability | `0` ambiguous (>1 distinct role binding)
- **bho_poly_ke_ext**: `1/7` match expected derivability | `0` ambiguous (>1 distinct role binding)

### Summary (bho, n=28)

- **hindi_karaka**: `3/28` match expected derivability | `0` ambiguous (>1 distinct role binding)
- **bho_mono_ke**: `20/28` match expected derivability | `9` ambiguous (>1 distinct role binding)
- **bho_poly_ke**: `25/28` match expected derivability | `12` ambiguous (>1 distinct role binding)
- **bho_poly_ke_anim**: `25/28` match expected derivability | `4` ambiguous (>1 distinct role binding)
- **bho_poly_ke_ext**: `27/28` match expected derivability | `4` ambiguous (>1 distinct role binding)

### Key Structural Findings (No Forced Fit)
1. **Hindi `κ_i` fails on native Bhojpuri** (`0` valid native Bhojpuri passes) because it requires ergative `ने` on past-transitive agents and types `के` as genitive `κ₆`, not DOM/DAT.
2. **Naive Bhojpuri (`bho_mono_ke`) fails on real IIT-BHU sentence `BHO-11`** (`कुशल के बाबूजी सरिता के डंटनी`) because a single non-genitive `के` type cannot parse simultaneous possessive `के` + DOM `के`.
3. **Animacy is needed in NOM-ACC pregroups:** Without `require_animacy=True`, `bho_poly_ke` derives **2 readings** on `राम सीता के किताब देलस` (including nonsense *"The book gave Ram to Sita"*) because neither `राम` nor `किताब` carries `ने`. Enabling animacy collapses it to **1 reading**, yet **still** leaves `BHO-03` (`मोहन सोहन देखलस`, two unmarked animates) ambiguous (2 readings).
4. **Genuine `के`-syncretism bracketing ambiguity (`BHO-12`, `BHO-13`):** Even with animacy, `राम के भाई सोहन के किताब देलस` has **2 distinct grammatical readings**: `[राम के भाई] [सोहन के] [किताब]` (*Ram's brother gave Sohan a book*) vs. `[भाई] [राम के] [सोहन के किताब]` (*brother gave Ram Sohan's book*). Likewise, `सरिता के कुशल के बाबूजी डंटनी` parses as either *[Kushal's father] scolded [Sarita]* or *[father] scolded [Sarita's Kushal]*!
5. **Syntactic re-parse discovery (`BHO-23`):** `पान के बाप बीड़ा थम्हवलन` (intended split-genitive control!) is *syntactically derivable* as `[पान के बाप]` (*"paan's father"*) handed over `[बीड़ा]` — proving pregroup syntax alone cannot block semantic nonsense without selectional restrictions, unlike genuinely detached `के` (`BHO-23b`), which cleanly fails.
6. **Postverbal scrambling (`BHO-24`, `BHO-25`)** requires an explicit extraposition rule (`allow_postverbal=True`); strictly verb-final right-adjoint pregroups fail.
