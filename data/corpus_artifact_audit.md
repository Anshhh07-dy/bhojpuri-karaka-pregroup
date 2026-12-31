# Corpus-Artifact Audit: Bhojpuri vs. Hindi Kāraka Claims

Generated reproducibly by `scripts/audit_corpus_artifacts.py`. All numbers below come directly from the downloaded public files (zero synthetic rows).

## 1. Is the Absence of Ergative `ने` (`ne`) Genuine or a Corpus Artifact?

| Corpus | Unique/Total Sents | Past/Perf. Transitive Bhojpuri Verbs **with** `ने` | Past/Perf. Transitive Bhojpuri Verbs **without** `ने` | `ने` Hits | `ने` Hits w/ Hindi Cues | Corpus Baseline w/ Hindi Cues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| UD_Bhojpuri-BHTB (dedup) | 268 | 0 | 27 | 1 | 1 | 31 (11.6%) |
| IIT-BHU chunked v1.3 | 7804 | 1 | 439 | 5 PSP (7 any) | 5 PSP (6 any) | 1080 (13.8%) |
| BHLTR train (EN–BHO) | 28999 | 7 | 960 | 37 sents | 9 (24.3%) | 745 (2.6%) |

**Interpretation (balanced, non-forced):**
- Absence of `ने` is **NOT** caused by a lack of perfective transitive clauses: across all three corpora, hundreds/thousands of Bhojpuri past-transitive verbs (`कइलस`, `देलस`, `कहलस`, `देखलस`, `दिहले`, etc.) appear with zero `ने`.
- Every `ने` PSP occurrence in `UD_Bhojpuri-BHTB` and `IIT-BHU` inspected below is either Hindi quotation/code-switching or orthographic noise/syllable listing.
- **Corpus caveat:** BHLTR has a higher Hindi-cue rate and contains Hindi-calqued translations, so `ने` and `को` appear more often there — inflating their apparent frequency if BHLTR were used uncleaned.
- **Still test with native speakers:** Regional/contact varieties (e.g., western Purvanchal / urban Hindi-contact speakers) could accept Hindi-borrowed `ने` marginally; corpus absence proves absence in these *written/literary/translated* registers, not zero acceptability across every dialect.

### All `ने` (PSP) Hits in `IIT-BHU`
- Doc 4, line 34417 (hindi_cue=True, prev=`”पुष्यमित्र`): `पंडित बाद बदंते झूठा। भारतीय जीवन में ब्राह्मणवाद , क्षत्रियवाद जइसन कवनो चीज कबो ना रहल। समाज में आचरण के पवित्रता आ सहजता के चलते ब्राह्मण विशिष्ट रहे आ ओकर बेसी मान-जान रहे। शुरू में कवनो वर्ण जाति`
- Doc 4, line 34417 (hindi_cue=True, prev=`ब्राह्मण`): `पंडित बाद बदंते झूठा। भारतीय जीवन में ब्राह्मणवाद , क्षत्रियवाद जइसन कवनो चीज कबो ना रहल। समाज में आचरण के पवित्रता आ सहजता के चलते ब्राह्मण विशिष्ट रहे आ ओकर बेसी मान-जान रहे। शुरू में कवनो वर्ण जाति`
- Doc 16, line 176616 (hindi_cue=True, prev=`साहब`): `-- ना शकुन्तला , परसउंए चेफ एकाउंटेट साहेब हमरा से कहत रहले- मैनेजर साहब ने तुमको ज्वाइन तो करवा दिया मगर ऊपर से डायरेक्टर साहब का परमिशन नहीं आया ।`
- Doc 16, line 181749 (hindi_cue=True, prev=`डाक्टरों`): `डाक्टरों ने बताया है कि इसको अपने पति और बेटी के मरने का सदमा लगा है ।`
- Doc 16, line 185613 (hindi_cue=True, prev=`लोगों`): `ओझा लोगों ने अपने कमाने का अच्छा धंध बना लिया है ।`

### `ने` Hits in `UD_Bhojpuri-BHTB` (dedup)
- `f1-26` (upos=ADP, deprel=case, hindi_cue=True): `एह में दयाशंकर तिवारी , भालचंद्र त्रिपाठी , कमलेश राय , भगवती प्रसाद द्विवेदी , शशि प्रेमदेव , प्रकाश उदय , कन्हैया पाण्डेय , शत्रुघ्न पाण्डेय , विजय मिश्र , शिवजी पाण्डेय रसराज , नवचन्द तिवारी , बी एल शर्मा मृदुल , विजय शंकर पाण्डेय , हीरालाल हीरा , शिवपूजन लाल विद्यार्थी , अशोक तिवारी , अशोक द्विवदी , त्रिभुवन प्रसाद सिंह प्रीतम , गिरिधर , जनार्दन राय ने काव्य पाठ किया ।`

### `को` Enrichment in Hindi-Cue Sentences
- **UD_Bhojpuri-BHTB**: 0 tokens of `को`.
- **IIT-BHU**: 21 `PSP` tokens of `को`; **10 (47.6%)** occur in sentences with Hindi-only function words vs. **13.8%** corpus baseline.
- **BHLTR train**: 103 sentences with `को`; **6 (5.8%)** contain Hindi-only function words vs. **2.6%** corpus baseline.

### Crucial False-Positive Trap: `का` (`kā`)
- In **IIT-BHU**, `का` POS tags are: `{'PSP': 1032, 'WQ': 182, 'PRP': 6, 'RP': 1, 'VAUX': 1, 'NN': 1}` — many tokens are interrogative pronouns (`WQ`/`PR` = *'what'*, Hindi `क्या`), NOT Hindi genitive `का`!
- In **UD_Bhojpuri-BHTB** (dedup), `का` UPOS tags are: `{'ADP': 55, 'PRON': 1}`.
- In **BHLTR train**, **882** sentences containing `का` align with English `what`.

## 2. Is `के` (`ke`) Multifunctionality Genuine or an Annotation Artifact?

- **UD_Bhojpuri-BHTB** (dedup) `के` XPOS tags: `{'PSP': 356, 'PR_PRQ': 1}`.
- **UD_Bhojpuri-BHTB** (dedup) `के` (`deprel=case`) head deprels: `{'nmod': 274, 'nsubj': 21, 'compound': 13, 'obl': 8, 'iobj': 4, 'det': 3, 'xcomp': 3, 'amod': 3, 'root': 2, 'discourse': 1, 'ccomp': 1, 'nummod': 1, 'conj': 1, 'obj': 1, 'acl': 1}`.
- **IIT-BHU** `के` POS tags: `{'PSP': 6690, 'WQ': 21, 'VAUX': 9, 'NNP': 6, 'RP': 3, 'NN': 2, 'SYM': 2, 'PRP': 1, 'UT': 1, 'RB': 1}`.
- **IIT-BHU** `के` (`PSP`) chunk contexts: `{'NP_ke_before_NP': 4188, 'inside_VG_chunk': 1424, 'NP_ke_before_VG': 685, 'after_oblique_pron': 216, 'NP_ke_before_JJP': 85, 'NP_ke_other_END': 45, 'NP_ke_before_CCP': 15, 'NP_ke_other_BLK': 13, 'NP_ke_before_RBP': 12, 'NP_ke_before_NEGP': 7}`.

**Per-document check in IIT-BHU** (`ke_psp`, `k_psp`, `ka_psp`, `ne_psp`, `ko_psp`):
| Doc | Sents | Toks | `के` PSP | `क` PSP | `कर` PSP | `का` PSP | `की` PSP | `को` PSP | `ने` PSP | `खातिर/बदे/ला` PSP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| doc_1 | 523 | 5663 | 332 | 106 | 0 | 32 | 7 | 0 | 0 | 13 |
| doc_2 | 369 | 5557 | 448 | 5 | 0 | 16 | 3 | 0 | 0 | 34 |
| doc_3 | 165 | 1705 | 137 | 0 | 0 | 4 | 1 | 0 | 0 | 3 |
| doc_4 | 376 | 5608 | 360 | 0 | 0 | 27 | 4 | 4 | 2 | 18 |
| doc_5 | 393 | 5789 | 357 | 42 | 0 | 72 | 2 | 0 | 0 | 29 |
| doc_6 | 355 | 5541 | 329 | 34 | 0 | 148 | 0 | 1 | 0 | 24 |
| doc_7 | 150 | 1683 | 103 | 1 | 0 | 25 | 2 | 0 | 0 | 7 |
| doc_8 | 429 | 5543 | 409 | 38 | 0 | 62 | 3 | 1 | 0 | 24 |
| doc_9 | 496 | 5738 | 361 | 15 | 0 | 23 | 4 | 0 | 0 | 28 |
| doc_10 | 242 | 5677 | 332 | 42 | 0 | 75 | 0 | 0 | 0 | 41 |
| doc_11 | 523 | 5779 | 315 | 63 | 0 | 28 | 50 | 2 | 0 | 17 |
| doc_12 | 248 | 5461 | 379 | 39 | 0 | 52 | 5 | 1 | 0 | 26 |
| doc_13 | 473 | 5646 | 356 | 12 | 0 | 47 | 1 | 0 | 0 | 19 |
| doc_14 | 327 | 5588 | 396 | 10 | 0 | 63 | 0 | 0 | 0 | 17 |
| doc_15 | 418 | 5601 | 406 | 7 | 0 | 77 | 2 | 0 | 0 | 19 |
| doc_16 | 1366 | 16938 | 929 | 114 | 0 | 204 | 62 | 11 | 3 | 33 |
| doc_17 | 462 | 5606 | 374 | 3 | 0 | 29 | 7 | 1 | 0 | 9 |
| doc_18 | 489 | 5796 | 367 | 12 | 0 | 48 | 1 | 0 | 0 | 21 |

**Interpretation:** `के` multifunctionality is spread across ALL 18 IIT-BHU documents and confirmed across independent annotation schemes (BHTB UD + IIT-BHU SSF) — it is **not** a single-document fluke. *However*, BHTB also contains clear annotation noise (89 duplicate sentences; `Case=Acc,Erg` on `ओतने`, `माने`, `हम`, `आपने`; `के` attached to `compound`), so exact raw UD counts (e.g., `nsubj=28`) must be manually audited rather than treated as gold linguistic frequencies.

### All `Case=Erg` Tags in `UD_Bhojpuri-BHTB` (dedup)
- `f1-62`: `आपने` (deprel=`nsubj`, feats=`Case=Acc,Erg|Number=Sing|Person=2|Polite=Form|PronType=Prs`)
- `f2-16`: `ओतने` (deprel=`nmod`, feats=`Case=Acc,Erg|Number=Sing|Person=2|Polite=Form|PronType=Prs`)
- `f2-75`: `माने` (deprel=`compound`, feats=`Case=Acc,Erg|Number=Sing|Person=2|Polite=Form|PronType=Prs`)
- `f3-50`: `हम` (deprel=`nsubj`, feats=`Case=Acc,Erg|Number=Sing|Person=1|PronType=Prs`)

## 3. Word-Order Variation: Genuine Scrambling vs. Construction/Parser Artifact

- **UD_Bhojpuri-BHTB** (dedup): `39/268` (**14.6%**) non-projective sentences.
- Root-verb clauses with `nsubj` + `obj`: `{'SOV': 27, 'OSV': 4, 'SOVI': 2, 'SVO': 1, 'VSO': 1}`.

### Every Non-SOV Clause in `UD_Bhojpuri-BHTB` (dedup) for Manual Verification
- `f1-17` **[SVO]** (S=`खातिर`, O=`आवे`, I=`None`, V=`बा`/VERB): एकरा के कानूनी रूप से सकार लिहल जाव एह खातिर जरूरी बा कि भोजपुरी में हर तरह के लेखन सामने आवे ।
- `f1-27` **[SOVI]** (S=`सिंह`, O=`कविता`, I=`सुनेवालन`, V=`सुना`/VERB): सम्मेलन में डा. नीरज सिंह , डा. जयकांत सिंह , डा. ब्रजभूषण डा. रघुवंशमणि पाठक आदि करुण , शुभचिन्तक कलंकी आपन आपन कविता सुना के तरह तरह के रस के सवाद सुनेवालन के चखवले ।
- `f2-15` **[VSO]** (S=`लेखक`, O=`प्रवृत्ति`, I=`None`, V=`बा`/VERB): दोसर विशेषता बा लेखक के व्यंग्य - विनोद के प्रवृत्ति ।
- `f2-49` **[OSV]** (S=`बिना`, O=`जाइत`, I=`None`, V=`बतवले`/VERB): अभी इनकर ध्यान ओह पर जाइत कि ओकरा पहिलहीं ओकर स्टेशन आ गइल आ बिना कुछ बतवले चुपचाप उतरि गइल ।
- `f2-59` **[OSV]** (S=`हमनी`, O=`पढाई`, I=`None`, V=`भावल`/VERB): पढाई हमनी के अतना भावल कि ओह दौरान केहूँ के मोबाइल ऑन ना रहत रहे , ढेर से ढेर साइलेंट मोड में आ टॉयलेट जाए के त केहूँ नाँवे ना लेइ , डर रहे कि कुछ छूटि जाई ।
- `f2-68` **[OSV]** (S=`होली`, O=`कीन`, I=`None`, V=`जाले`/VERB): बाजारू रंग लगवला के बहुत नुकसान बा आ महङा रंग जे कीन सकता , ऊ दू चुटकी अबीरे से काम चला लेला भा छी - मानुख में ओकर होली निकलि जाले ।
- `f2-146` **[OSV]** (S=`हम`, O=`बताईं`, I=`None`, V=`जाईं`/VERB): एह हालत में रउरे बताईं कि हम कहाँ जाईं ।
- `f2-149` **[SOVI]** (S=`आजादी`, O=`अधिकार`, I=`संविधान`, V=`हवे`/VERB): बोले भा अभिव्यक्ति के आजादी सबले खास मौलिक अधिकार हवे हमहन के संविधान के ।

### Simple Monoclausal Chunk Sequences in `IIT-BHU` (1 `VGF`, no `CCP`, no `कि`, 3–10 toks)
- Top 15 chunk sequences: `{'NP NP VGF': 703, 'NP VGF': 641, 'NP NP NP VGF': 218, 'NP VGF NP': 91, 'BLK NP VGF': 71, 'BLK NP NP VGF': 47, 'NP NP VGF NP': 42, 'NP VGNF NP VGF': 38, 'NP NP VGNF VGF': 36, 'NP VGNF VGF': 33, 'NP NP VGNF NP VGF': 22, 'NP NP NP NP VGF': 20, 'BLK NP VGF NP': 19, 'NP VGF NP NP': 17, 'VGF': 16}`.
- Sample postverbal-NP clauses (`... VGF NP ...`):
  - Doc 1, line 575 (`NP VGF NP`): रेवन्त कहताड़ें- ‘सुकन्या !
  - Doc 1, line 1035 (`NP VGF NP`): हमके माफ क द राधा… ।
  - Doc 1, line 2286 (`NP VGF NP`): एगो मेहरारू रहते ई दूसर अनरथ ?
  - Doc 1, line 2374 (`NP VGF NP`): के करी बिआह ?
  - Doc 1, line 3999 (`VGF NP`): कहेले - मोह कइसन बेटी !
  - Doc 1, line 4886 (`NP VGF NP`): राधा… ऊ गीतिया सुना दऽ राधा ।
  - Doc 1, line 5189 (`NP NP VGF NP`): फेनु कुछ खियाल पारि के चकचिहा गइलन ‘तूँ… ।
  - Doc 1, line 6450 (`NP VGF NP`): भाई मदन के समुझवलस ‘भइया !

## 4. `के` vs `क` vs `कर` & `को` Samples (BHLTR Noise Check)
- BHLTR line 3360 (hindi_cue=False): EN=`Tatsuhei asked you to give your body for one night to his brother.` | BHO=`तात सुहेइ ने तुहसे एक रात खातिन आपन सरीर।`
- BHLTR line 4221 (hindi_cue=False): EN=`Sister, people from the groom ` s side have hidden the groom ` s shoes in a red-yellow sweets box.` | BHO=`जीजी लड़के वालो ने जीजा क जुता एगो लाल पिला मिठाई की डिब्बा में छिवा दिहले हवसअ`
- BHLTR line 4569 (hindi_cue=False): EN=`Don't break your fast.` | BHO=`आप्न उपवास तोडीह ने ।`
- BHLTR line 4795 (hindi_cue=False): EN=`In the end Joe took on the job and went out with his wife.` | BHO=`आखिर में जोए ने नौकरी पकड़ी और अपनी पत्नी के साथे बाहर चल गईलअ।`
- BHLTR line 5646 (hindi_cue=False): EN=`At last Deepchand was put on a stand in the court.` | BHO=`आखिर में कोर्ट में दीपचंद ने एगो आपन नियत जगह लिहले।`
- BHLTR line 5930 (hindi_cue=True): EN=`Gunja! It was not about only me , it was about elder brother ` s happiness , it was about the house whom Bhauji had decorated with love , it was about the baby.` | BHO=`गुंजा बात खाली हमहम क ना रही गईल रहे . भईया की खुशी क बात रहे जेके भउजी ने एतना जतन से सबरले सजवले रहली; बात हमरा मुन्ना के रहे ।`
