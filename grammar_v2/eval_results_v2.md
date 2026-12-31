# Formal Grammar Evaluation Report (v2 — Type-Level Prover)

> **Methodological separation:** Results below come from `grammar_v2/pregroup_v2.py` (genuine type-level `(ll)`/`(rr)` double-adjoint rewrites — **zero `itertools.permutations`**). All role labels on constructed sets are **provisional author references** pending independent native-speaker validation. No held-out corpus words were added to `lexicon_v2.py`.

## Split: `dev_bhojpuri`

| Model | Coverage (pos) | False Accept (neg) | Precision | Role Acc (any reading) | Mean Readings | % Ambig | OOV Fails |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hindi_karaka` | 0/18 (0%) | 2/10 (20%) | 0.00 | 0/17 (0%) | None | n/a | 1 |
| `bho_mono_ke` | 12/18 (67%) | 0/10 (0%) | 1.00 | 12/17 (71%) | 1.667 | 67% | 0 |
| `bho_poly_ke` | 18/18 (100%) | 0/10 (0%) | 1.00 | 17/17 (100%) | 1.611 | 50% | 0 |
| `bho_poly_ke+anim` | 18/18 (100%) | 0/10 (0%) | 1.00 | 17/17 (100%) | 1.111 | 11% | 0 |
| `bho_poly_ke+anim+E1` | 20/20 (100%) | 0/8 (0%) | 1.00 | 19/19 (100%) | 1.1 | 10% | 0 |
| `SOV-positional` | 17/17 (100%) | n/a | n/a | 4/17 (24%) | 1.0 | 0% | - |

## Split: `heldout_constructed`

| Model | Coverage (pos) | False Accept (neg) | Precision | Role Acc (any reading) | Mean Readings | % Ambig | OOV Fails |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hindi_karaka` | 0/16 (0%) | 0/10 (0%) | n/a | 0/16 (0%) | None | n/a | 3 |
| `bho_mono_ke` | 12/16 (75%) | 1/10 (10%) | 0.92 | 12/16 (75%) | 1.583 | 58% | 0 |
| `bho_poly_ke` | 16/16 (100%) | 1/10 (10%) | 0.94 | 16/16 (100%) | 1.438 | 44% | 0 |
| `bho_poly_ke+anim` | 16/16 (100%) | 0/10 (0%) | 1.00 | 16/16 (100%) | 1.0 | 0% | 0 |
| `bho_poly_ke+anim+E1` | 16/16 (100%) | 2/10 (20%) | 0.89 | 16/16 (100%) | 1.0 | 0% | 0 |
| `SOV-positional` | 16/16 (100%) | n/a | n/a | 3/16 (19%) | 1.0 | 0% | - |

## Unseen Authentic Corpus Split (Zero Lexicon Tuning)

- **Sentences sampled:** 20 (`10` IIT-BHU v1.3 excl. `doc_18` & v1 + `10` UD_Bhojpuri-BHTB deduped)
- **End-to-end derivable:** 0/20 (`0%`)
- **Failed due to lexical OOV:** 20 | **In-lexicon syntax failures:** 0
- **Token-level OOV rate:** `83.5%`

> Zero held-out corpus tokens were added to lexicon_v2.py; this measures the real gap between a closed-lexicon formal grammar and open-domain Bhojpuri text before a morphological analyzer / supertagger is trained.

| ID | Source | # Toks | # OOV | Sample OOV | Sentence |
| --- | --- | ---: | ---: | --- | --- |
| `TEST-IIT-01` | `unseen_iitbhu_corpus` | 6 | 5 | इहवाँ, जिनिगी, कुछ, मोल, नइखे | इहवाँ जिनिगी के कुछ मोल नइखे । |
| `TEST-IIT-02` | `unseen_iitbhu_corpus` | 7 | 6 | किछु, कीने, बेसाहे, होखे, त | किछु कीने बेसाहे के होखे त बोल । |
| `TEST-IIT-03` | `unseen_iitbhu_corpus` | 7 | 5 | डकौतिया, जी, कइसे, भेंट, होखो | अब डकौतिया जी के कइसे भेंट होखो । |
| `TEST-IIT-04` | `unseen_iitbhu_corpus` | 6 | 5 | भलही, जान, दे, देबे, पड़े | भलही जान दे देबे के पड़े । |
| `TEST-IIT-05` | `unseen_iitbhu_corpus` | 7 | 6 | एगो, पुरान, मोटर, खरीद, आ | एगो पुरान मोटर खरीद के आ गइल । |
| `TEST-IIT-06` | `unseen_iitbhu_corpus` | 5 | 4 | लइकन, विशेष, लाभ, होई | लइकन के विशेष लाभ होई । |
| `TEST-IIT-07` | `unseen_iitbhu_corpus` | 6 | 4 | दुखन, मुक्ति, पा, गइलें | सभ दुखन से मुक्ति पा गइलें । |
| `TEST-IIT-08` | `unseen_iitbhu_corpus` | 7 | 6 | बाबा, आवाज, बड़ा, डूबल, डूबल | बाबा के आवाज बड़ा डूबल डूबल रहे । |
| `TEST-IIT-09` | `unseen_iitbhu_corpus` | 6 | 5 | उड़ि, जाता, पंछी, बसेरा, छोड़ि | उड़ि जाता पंछी बसेरा छोड़ि के । |
| `TEST-IIT-10` | `unseen_iitbhu_corpus` | 6 | 5 | एहवाती, मेहरारू, चूरी, सुहाग, ह | एहवाती मेहरारू के चूरी सुहाग ह . |
| `TEST-BHTB-01` | `unseen_ud_bhtb_corpus` | 4 | 4 | आईं, आ, सपरिवार, आईं | आईं आ सपरिवार आईं । |
| `TEST-BHTB-02` | `unseen_ud_bhtb_corpus` | 6 | 6 | बंदा, पहिले, अपना, बिआह, में | बंदा पहिले अपना बिआह में अझूराला । |
| `TEST-BHTB-03` | `unseen_ud_bhtb_corpus` | 5 | 4 | प्रियंका, चोपड़ा, बिआह, होखो | प्रियंका चोपड़ा के बिआह होखो । |
| `TEST-BHTB-04` | `unseen_ud_bhtb_corpus` | 8 | 6 | इटली, नागरिकता, शायद, ले, नइखी | इटली के नागरिकता शायद आजु ले नइखी छोड़ले । |
| `TEST-BHTB-05` | `unseen_ud_bhtb_corpus` | 9 | 7 | दोसर, विशेषता, बा, लेखक, व्यंग्य | दोसर विशेषता बा लेखक के व्यंग्य - विनोद के प्रवृत्ति । |
| `TEST-BHTB-06` | `unseen_ud_bhtb_corpus` | 7 | 7 | अतने, ना, ओकराके, तीन, बोतल | अतने ना ओकराके तीन बोतल खूनो दिहले । |
| `TEST-BHTB-07` | `unseen_ud_bhtb_corpus` | 4 | 3 | जापान, गइल, रहन | ऊ जापान गइल रहन । |
| `TEST-BHTB-08` | `unseen_ud_bhtb_corpus` | 10 | 8 | आजुओ, लेखक, लोगन, पर, लोगन | आजुओ लेखक लोगन पर से लोगन के भरोसा नइखे हटल । |
| `TEST-BHTB-09` | `unseen_ud_bhtb_corpus` | 9 | 9 | हर, हप्ता, एगो, खम्भा, खड़ा | हर हप्ता एगो खम्भा खड़ा कइल आसान ना होखे । |
| `TEST-BHTB-10` | `unseen_ud_bhtb_corpus` | 8 | 6 | रउए, बता, दीं, कि, कहाँ | अब रउए बता दीं कि हम कहाँ जाईं । |