# Native-Speaker Annotation Guide (v2 — Fully Blinded Protocol)

**Do NOT distribute the older v1 files (`data/annotator_1_sheet.csv`, `data/annotator_2_sheet.csv`).**
This v2 protocol replaces them with fully blinded, shuffled sheets and a two-pass workflow.

> **Researcher note (keep PRIVATE files out of annotator packets):**
> Send **only** the annotator's own blinded files + this guide + `annotator_metadata_template.csv`.
> **Never** send `blind_key_PRIVATE.csv`, `paired_pass2_key_PRIVATE.csv`, `reclassified_190_audit.csv`, or any file from `data/` root.

---

## Files in the Annotator Packet

| Stage | Annotator 1 | Annotator 2 | Items |
| --- | --- | --- | ---: |
| **Background** | `annotator_metadata_template.csv` (fill row `A1`) | `annotator_metadata_template.csv` (fill row `A2`) | 1 row |
| **Stage 1 — Pilot (do FIRST)** | `pilot_annotator_1.csv` | `pilot_annotator_2.csv` | 28 |
| **Stage 2 — Pass 1 Full Blind** | `full_annotator_1_blind.csv` | `full_annotator_2_blind.csv` | 190 |
| **Stage 3 — Pass 2 Paired Comparison** | `paired_pass2_annotator_1.csv` | `paired_pass2_annotator_2.csv` | 36 pairs |

**Order rule:** Complete and save **Stage 1 (Pilot)** first so the team can resolve instruction confusions. Complete and freeze **Stage 2 (Pass 1)** *before* opening **Stage 3 (Pass 2)** so paired sentences do not bias single-sentence judgments.

---

## Independence & Dialect Neutrality

- Work completely **independently** — do not discuss any item with the other annotator until both raw files are saved and locked.
- Judge strictly by **your own natural spoken Bhojpuri**, *not* textbook Hindi.
- If a sentence mixes Hindi words/markers or sounds acceptable only in urban/Hindi-contact speech, record that honestly.
- **Disagreements across dialects are valuable data**, not errors to hide.
- Aim to recruit **≥2 native speakers from different dialect areas**, e.g.:
  - Southern Standard (Bhojpur/Shahabad, Buxar, Rohtas, Kaimur, Saran, Siwan, Gopalganj, Ballia)
  - Northern Standard (Gorakhpur, Deoria, Basti, Champaran)
  - Western Standard (Varanasi, Ghazipur, Azamgarh, Chandauli, Mirzapur)
  - Nepal Terai (Bara, Parsa, Rautahat) or Nagpuria/Sadani

---

## Stage 1 & 2 Column Instructions (Pass 1 — Single Sentence)

Do **not** modify `item_id`, `original_sentence`, or `transliteration`. Fill columns D–N.

| Column | Allowed Values | How to Judge |
| --- | --- | --- |
| `is_natural_bhojpuri_1to5` | `1`–`5` | `5` = completely natural Bhojpuri; `4` = natural, slightly literary/regional; `3` = understandable but stiff/awkward; `2` = very unnatural / Hindi-like / broken; `1` = ungrammatical / nonsensical |
| `is_hindi_influenced_yes_no_unsure` | `yes`, `no`, `unsure` | `yes` if vocabulary, postposition (e.g., `ने`, `को`, `कर`), or verb inflection sounds borrowed from Hindi |
| `agent_who_does_action` | exact phrase from sentence, `PRO_DROP`, `NONE`, or `UNSURE` | Who performs the action? Write `PRO_DROP` if omitted/implied. Write `NONE` only for stateless/copular clauses. Copy the **exact surface span** from `original_sentence` (scored by exact-span match, token-overlap F1, and head-token agreement). |
| `patient_what_is_affected` | exact phrase from sentence, `NONE`, or `UNSURE` | What/who is directly acted on, given, seen, read, etc.? Copy exact surface span. |
| `recipient_or_beneficiary` | exact phrase from sentence, `NONE`, or `UNSURE` | To whom / for whom something is done, given, or experienced (mark experiencers here too and tag `ke_function=experiencer_subj`). |
| `ke_function` | `possessive`, `object_dom`, `recipient`, `experiencer_subj`, `participle`, `multiple`, `none`, `unsure` | Primary function of `के` (`none` if absent; `multiple` if 2+ occurrences perform distinct functions). Note: `का` meaning *"what"* is **not** a postposition! |
| `ke_roles_list` | semicolon-separated subset of `{possessive, object_dom, recipient, experiencer_subj, participle, none, unsure}` | **Structured list of ALL `के` roles present** (left-to-right; keep duplicates if two tokens share a role, e.g., `possessive;recipient` or `object_dom;participle`). Enables multi-label Jaccard/F1 agreement even when `ke_function=multiple`! |
| `word_order_label` | `SOV`, `OSV`, `SVO`, `OVS`, `SIOV`, `OISV`, `ISOV`, `postverbal`, `other`, `unclear` | Core clause order of Subject (`S`), Direct Object (`O`), Indirect Object/Recipient (`I`), Verb (`V`). Use `postverbal` if an argument or adjunct follows the finite verb (ignoring punctuation/vocatives — note vocatives in comments). |
| `english_translation` | free text | Natural English translation reflecting your interpretation; add literal gloss in parentheses if ambiguous. |
| `annotator_confidence` | `high`, `med`, `low` | Certainty in your roles and `ke_function` labels. |
| `comments_or_dialect_note` | free text | Flag ambiguity (2+ readings), typos/OCR errors, missing context, or regional phrasing differences. |

---

## Stage 3 Column Instructions (Pass 2 — Paired Event Comparison)

Open **only after** saving Pass 1. Do not edit `pair_item_id`, `sentence_X`, or `sentence_Y`.
*(Order of X vs. Y is randomized per pair — do not assume X is always the "base" sentence.)*

| Column | Allowed Values | How to Judge |
| --- | --- | --- |
| `same_core_event_X_vs_Y` | `yes`, `no`, `unsure` | Do `sentence_X` and `sentence_Y` describe the **same who-did-what-to-whom event** (ignoring emphasis/word-order focus)? Write `unsure` if either is ungrammatical or too ambiguous to decide. |
| `more_natural_X_Y_equal_neither` | `X`, `Y`, `equal`, `neither` | Which phrasing sounds more natural in your spoken Bhojpuri? |
| `difference_note` | free text | Briefly describe the difference (e.g., *"emphasis only"*, *"swapped giver & recipient"*, *"X has Hindi marker"*, *"Y sounds broken"*). |
| `annotator_confidence` | `high`, `med`, `low` | Certainty in your comparison. |

---

## Pilot Checkpoints (Before Scaling to Full 190)

After both annotators finish `pilot_annotator_{1,2}.csv` (28 items):
1. Freeze raw pilot files.
2. Run `scripts/compute_iaa_v2.py --a1 ... --a2 ... --out-dir ...` to inspect:
   - Quadratic & linear weighted κ + MAE on `is_natural_bhojpuri_1to5`
   - Exact-span match, token-overlap F1, and head-token match on role spans
   - Unweighted Cohen's κ (+ BP/PABAK + bootstrap CIs) on closed categorical fields
   - Multi-label Jaccard & F1 on `ke_roles_list`
3. Discuss **guide ambiguities** (NOT specific answers to copy!), refine `ANNOTATION_GUIDE_V2.md` if needed, lock it, and then complete the full 190-item Pass 1 (reusing pilot ratings if the guide did not change that item's definition, or re-labeling revised columns only) and 36-pair Pass 2.

---

## Attribution & Licensing

Authentic sentences originate from **Project Varanasi, NLPRL, IIT (BHU), Varanasi** (`bhojpuri-chunked-ver-1.3.txt`, CC BY-NC-SA 4.0). Provenance & exact doc/line references are preserved in `data/v2_blinded/reclassified_190_audit.csv` and `data/v2_blinded/blind_key_PRIVATE.csv` (kept outside annotator packets to preserve blinding). Derived annotation datasets remain **CC BY-NC-SA 4.0**.
