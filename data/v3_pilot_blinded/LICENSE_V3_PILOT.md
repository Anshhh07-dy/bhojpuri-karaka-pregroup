# Licensing Notice for `data/v3_pilot_blinded/`

Annotator-facing pilot sheets (`pilot_v3_annotator_*.csv`, `pilot_v3_pass2_annotator_*.csv`) are **private research-annotation packets** combining three sources whose provenance and licenses are tracked row-by-row inside the git-ignored key (`pilot_v3_key_PRIVATE.csv`):

- **22 items** from **IIT (BHU) Project Varanasi (`ver-1.3`)** — **CC BY-NC-SA 4.0** (NonCommercial, Attribution, ShareAlike).
- **7 items** from **`UD_Bhojpuri-BHTB`** (Ojha & Zeman 2020) — **CC BY-SA 4.0** (Attribution, ShareAlike).
- **15 constructed probes** (`Pass 1`) + **12 constructed pairs** (`Pass 2`) — original project material, **CC BY-NC-SA 4.0** for compatibility with IIT-BHU-derived rows.

**Redistribution rule:** Because `CC BY-NC-SA 4.0` and `CC BY-SA 4.0` rows are combined, **all generated `pilot_v3_*.csv` files (both annotator packets and private keys) are `.gitignore`d and excluded from public GitHub** — regenerate them locally via `python3 scripts/build_v3_pilot_sheets.py` (with upstream corpora staged via `scripts/download_public_data.sh`). Treat any locally generated packet as **NonCommercial, Attribution, ShareAlike (`CC BY-NC-SA 4.0`)**, and **separate rows by upstream license** (`pilot_v3_key_PRIVATE.csv`) before any public archival deposit of completed datasets. **Never** commit `pilot_v3_key_PRIVATE.csv`, `pilot_v3_pass2_key_PRIVATE.csv`, or filled participant responses.
