# Licensing & Attribution for `evidence_v3/`

Outputs in `evidence_v3/` are kept **strictly separated by upstream license** so `CC BY-SA 4.0` and `CC BY-NC-SA 4.0` derived sentence sets are never mixed inside one redistributed file:

| File | Committed in `evidence-v3`? | Source & Citation | License |
| --- | :---: | --- | --- |
| `evidence_ud_bhtb.csv` | **YES** | **Universal Dependencies Bhojpuri Treebank (`UD_Bhojpuri-BHTB`)** — Ojha, Atul Kr. & Zeman, Daniel (2020), *Universal Dependency Treebanks for Low-Resource Indian Languages: The Case of Bhojpuri*, WILDRE5, pp. 33–38 (`https://github.com/UniversalDependencies/UD_Bhojpuri-BHTB`, branch `master`) | **CC BY-SA 4.0** (Attribution–ShareAlike 4.0 International) |
| `evidence_iitbhu.csv` | **NO (`.gitignore`d)** | **Project Varanasi, NLPRL, IIT (BHU), Varanasi** (`bhojpuri-chunked-ver-1.3.txt`, `https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources`, branch `main`) | **CC BY-NC-SA 4.0** — excluded from Git pending redistribution & license-compatibility review; regenerate locally via `python3 evidence_v3/extract_evidence.py` |
| `evidence_bhltr.csv` | **NO (`.gitignore`d)** | **Bhojpuri Language Technological Resources (`BHLTR`)** — Ojha, Atul Kr. (2019), `arXiv:1905.02239` (`https://github.com/shashwatup9k/BHLTR`, branch `master`) | **CC BY-NC-SA 4.0** — excluded from Git pending redistribution & license-compatibility review; regenerate locally via `python3 evidence_v3/extract_evidence.py` |
| `extract_evidence.py` | **YES** | Original pipeline script (Python 3.12 stdlib only) | Research code (compatible w/ ShareAlike terms; see root `LICENSE_NOTES.md`) |
| `evidence_stats.md`, `evidence_stats.json`, `cross_corpus_duplicates.json` | **YES** | Aggregate counts, cross-corpus duplicate hashes/short snippets, and short cited diagnostic pointers | Aggregate research metadata (non-commercial, attributed — `CC BY-NC-SA 4.0` safest umbrella if citing short IIT-BHU snippets inside `evidence_stats.json`) |

- **No private annotation keys or speaker data** are present in `evidence_v3/`.
