# Stage Two Evidence Extraction Summary (`evidence_v3`)

> **License separation:** Raw evidence CSVs are stored separately per license (`evidence_ud_bhtb.csv` = `CC BY-SA 4.0`; `evidence_iitbhu.csv` and `evidence_bhltr.csv` = `CC BY-NC-SA 4.0`). All tags carry `epistemic_tier = attested_corpus_heuristic_tagged`.

## 1. Deduplication & Cross-Corpus Overlap

- **UD_Bhojpuri-BHTB:** `357` total → `267` unique (`89` duplicate groups)
- **IIT-BHU v1.3:** `7804` total → `6332` unique (`988` duplicate groups; `doc_seq=18` excluded)
- **BHLTR parallel:** `29749` total → `28606` unique (`594` duplicate groups)
- **Cross-corpus exact normalized overlaps:** **`13`** (`{'IITBHU+BHLTR': 13}`)

## 2. Postposition Sentence Counts (Unique Extracted Rows)

| Postposition | BHTB (`n=267`) | IIT-BHU (`n=5588`) | BHLTR (`n=17688`) |
| --- | ---: | ---: | ---: |
| `के` | 186 | 3402 | 5928 |
| `का` | 47 | 911 | 3741 |
| `क` | 9 | 483 | 2736 |
| `की` | 1 | 86 | 1082 |
| `से` | 76 | 1237 | 2920 |
| `में` | 94 | 1723 | 3049 |
| `पर` | 37 | 622 | 794 |
| `प` | 8 | 64 | 27 |
| `पै` | 0 | 17 | 0 |
| `खातिर` | 9 | 308 | 741 |
| `बदे` | 0 | 20 | 54 |
| `ला` | 2 | 17 | 59 |
| `ले` | 11 | 194 | 508 |
| `तक` | 3 | 82 | 205 |
| `तकले` | 1 | 11 | 0 |
| `ओर` | 3 | 97 | 50 |
| `लगे` | 2 | 44 | 292 |
| `आगे` | 1 | 58 | 68 |
| `सोझा` | 1 | 48 | 0 |
| `सोंझा` | 0 | 1 | 0 |
| `ने` | 1 | 6 | 40 |
| `को` | 0 | 19 | 106 |

## 3. Open-Ended Candidate `के` Function Distribution (NOT Forced into 5 Labels)

| Candidate `के` Function | BHTB | IIT-BHU | BHLTR |
| --- | ---: | ---: | ---: |
| `adnominal_gen_or_rel` | 158 | 2467 | 5133 |
| `conjunctive_participle_cp` | 37 | 1038 | 157 |
| `dom_or_obj_candidate` | 5 | 541 | 0 |
| `fused_ke_orthography` | 22 | 311 | 3774 |
| `infinitival_modal_or_purpose` | 15 | 203 | 267 |
| `relational_pp_complement` | 2 | 169 | 627 |
| `unclassified_ambiguous` | 3 | 72 | 117 |
| `ditrans_or_recipient_or_gen_ambig` | 0 | 69 | 0 |
| `dative_experiencer_subj_or_modal` | 12 | 45 | 32 |
| `copular_pred_or_origin` | 0 | 41 | 32 |
| `ke_marked_nsubj_audit` | 15 | 0 | 0 |
| `ditrans_or_recipient` | 4 | 0 | 0 |
| `dative_possessive` | 0 | 1 | 1 |
| `ka_interrogative_what_note` | 0 | 0 | 965 |
| `dative_experiencer_or_poss` | 0 | 0 | 1 |

## 4. Plural Clitic Ordering (`लोग`/`सभ`/`सन`/`लो`/`स` vs. `के`/`का`/`क`)

- **BHTB:** `{'PL_before_ke': 11}`
- **IIT-BHU:** `{'PL_before_ke': 165, 'ke_before_PL': 67}`
- **BHLTR:** `{'PL_before_ke': 182, 'ke_before_PL': 34}`

## 5. Hindi-Cue Flagged Rows & Top Fused `*के` Tokens

- **BHTB Hindi-cue:** `28` (`10.49%`)
- **IIT-BHU Hindi-cue:** `957` (`17.13%`)
- **BHLTR Hindi-cue:** `2202` (`12.45%` — *note: heuristic underestimates MT/Hindi contamination!*)
- **BHTB top fused `*के`:** `{'हमनीके': 3, 'मुल्के': 2, 'लेके': 2, 'करके': 2, 'जाके': 2, 'करेके': 2, 'उठाके': 2, 'देके': 1, 'मालिके': 1, 'जेके': 1, 'कहिके': 1, 'पढ़िके': 1, 'ओकराके': 1, 'उहाँके': 1, 'खोलेके': 1}`
- **IIT-BHU top fused `*के`:** `{'लेके': 78, 'होके': 34, 'हमके': 31, 'आके': 31, 'जाके': 24, 'सबके': 21, 'उनके': 20, 'ओनके': 16, 'तोहके': 14, 'लउके': 12, 'करेके': 12, 'करके': 11, 'कइके': 9, 'देके': 8, 'मिलाके': 7}`