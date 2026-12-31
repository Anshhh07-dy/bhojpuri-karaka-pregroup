# Source Attribution & Per-Dataset Licensing Matrix

This repository separates **original code** from **upstream corpora and dataset-derived artifacts**. Upstream datasets retain their original Creative Commons licenses — **do not** conflate the MIT code license (`LICENSE`) with dataset licensing.

| Path / Artifact | Content | License | Attribution / Source | Redistribution Rule |
| --- | --- | --- | --- | --- |
| `scripts/*.py`, `grammar/*.py`, `grammar_v2/*.py`, `evidence_v3/extract_evidence.py`, `tests/*.py`, notebook code cells | Original research scripts, provers, IAA utilities, and tests | **MIT License** *(code only; provisional — owner should confirm MIT vs. CC BY-NC-SA 4.0)* | See [`LICENSE`](LICENSE) | Code reuse allowed with copyright notice |
| `evidence_v3/evidence_ud_bhtb.csv` | Derived extract from `UD_Bhojpuri-BHTB` (`267` unique sents) | **CC BY-SA 4.0** | Ojha & Zeman (2020), *WILDRE5*, pp. 33–38 (`https://github.com/UniversalDependencies/UD_Bhojpuri-BHTB`) | ShareAlike; keep separate from `CC BY-NC-SA 4.0` files |
| `evidence_v3/evidence_iitbhu.csv` *(git-ignored, local only)* | Derived extract from IIT (BHU) Project Varanasi `ver-1.3` (`5,588` rows) | **CC BY-NC-SA 4.0** | NLP Research Lab (NLPRL), IIT (BHU) Varanasi (`https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources`) | NonCommercial, Attribution, ShareAlike |
| `evidence_v3/evidence_bhltr.csv` *(git-ignored, local only)* | Derived extract from `BHLTR` (`17,688` rows) | **CC BY-NC-SA 4.0** | Ojha (2019), PhD thesis, JNU (`arXiv:1905.02239`, `https://github.com/shashwatup9k/BHLTR`) | NonCommercial, Attribution, ShareAlike |
| `data/*.csv` *(legacy v1)*, `data/v2_blinded/*.csv` | Derived IIT-BHU annotation sheets + constructed minimal pairs | **CC BY-NC-SA 4.0** | Project Varanasi, NLPRL, IIT (BHU) | NonCommercial, Attribution, ShareAlike |
| `data/v3_pilot_blinded/pilot_v3_*.csv` *(git-ignored, local only)* | Mixed pilot packet (`22` IIT-BHU + `7` UD-BHTB + `15` constructed) & private keys | **CC BY-NC-SA 4.0** *(strictest governing term for combined packet)* | Per-row license recorded in git-ignored `pilot_v3_key_PRIVATE.csv` (see [`data/v3_pilot_blinded/LICENSE_V3_PILOT.md`](data/v3_pilot_blinded/LICENSE_V3_PILOT.md)) | **Excluded from public GitHub**; regenerate locally via `build_v3_pilot_sheets.py`; separate by license before public deposit |
| `data/corpus_artifact_audit.{md,json}`, `evidence_v3/evidence_stats.{md,json}` | Aggregate statistics & selected linguistic citations | **CC BY-NC-SA 4.0** *(includes IIT-BHU/BHLTR counts)* | Sources listed above | NonCommercial, Attribution, ShareAlike |
| External restricted corpus *(NOT downloaded)* | LDC-IL *Bhojpuri Parallel Text Corpus* (2026, CIIL Mysore, ISBN `978-81-69099-95-0`) | Copyright LDC-IL / CIIL | `oap.ciil.org` | **Do NOT download/redistribute without written permission** |

## Prior Theory & Benchmarks Cited
- **Debnath, A., & Shrivastava, M. (2019).** *A pregroup representation of word order alternation using Hindi syntax.* *NAACL-HLT 2019 SRW*, pp. 125–135.
- **Debnath, A., & Shrivastava, M. (2023).** *Journal of Logic, Language and Information* 32(5):759–776 (`doi:10.1007/s10849-023-09404-2`).
- **Naik, G. S., Krishnan, A., Bhatia, K., & Babu, A. (2026).** *Scrambling Is Not Role Reversal…* (`arXiv:2612.30698v2`).
- **Yeung, R., & Kartsaklis, D. (2021).** *A CCG-Based Version of the DisCoCat Framework* (`arXiv:2105.07720v3`).
