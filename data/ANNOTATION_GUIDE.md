# Native-Speaker Annotation Guide — Bhojpuri Word Order, Case Marking & Roles

**Files:**
- Annotator 1 sheet: `data/annotator_1_sheet.csv` (190 rows; Part 1 shuffled with seed 42)
- Annotator 2 sheet: `data/annotator_2_sheet.csv` (190 rows; Part 1 shuffled with seed 99 to reduce fatigue/order effects)
- Master reference sheet (do **not** open before finishing annotation): `data/annotation_sheet_master.csv`

> **Important (Independence & Neutrality):**
> Complete your CSV **independently** without discussing any sentence with the other annotator and without opening `annotation_sheet_master.csv`. Do **not** try to match "standard Hindi" grammar — judge strictly by **your own natural spoken Bhojpuri**. If a sentence sounds fine with Hindi-borrowed words or markers (even `ने`/`को`), say so honestly! Disagreements are valuable data, especially across regional varieties.

---

## 0. Record Your Background First

Before annotating, save a short note (e.g., inside a separate text file or top comment) with:
- Annotator ID (`A1` or `A2`)
- Home district / dialect area (e.g., Ballia/Ghazipur/Varanasi/Gorakhpur/Bhojpur/Saran/Siwan/Champaran/Rohtas/Nepal Terai)
- Daily languages spoken (Bhojpuri / Hindi / English / other)
- Reading comfort with Devanagari Bhojpuri

---

## 1. Structure of the Sheet

- **Part 1 (`part1_corpus_sentences`, 142 rows):** Real sentences mined from the IIT-BHU Project Varanasi Bhojpuri corpus (CC BY-NC-SA 4.0). You may occasionally encounter literary phrasing, idioms, typos, or non-standard spelling.
- **Part 2 (`part2_minimal_pairs`, 48 rows = 12 sets × 4 variants):** Controlled sets (`MP-01`..`MP-12`) testing word scrambling, role reversal, possessive vs. object/recipient `के`, verb agreement, and Hindi-marker probes (`ने`/`को`/`कर`).

Do **not** edit columns A–H (`sentence_id` through `task_prompt`). Fill only columns I–S.

---

## 2. Column-by-Column Instructions

| Column | Allowed Values | How to Judge |
| --- | --- | --- |
| `is_natural_bhojpuri_1to5` | `1`, `2`, `3`, `4`, `5` | `5` = completely natural Bhojpuri; `4` = natural, slightly literary/regional; `3` = understandable but awkward or stiff; `2` = very unnatural / sounds like Hindi or broken grammar; `1` = ungrammatical / nonsensical |
| `is_hindi_influenced_yes_no_unsure` | `yes`, `no`, `unsure` | `yes` if a word, postposition (e.g., `ने`, `को`, `का/की` genitive, `कर` participle), or verb ending sounds borrowed from Hindi rather than Bhojpuri |
| `agent_who_does_action` | exact phrase from sentence, `PRO_DROP`, `NONE`, or `UNSURE` | Who performs the action? Write `PRO_DROP` if the subject is omitted (e.g., implied *"they"* or *"I"*). Leave `NONE` only for copular/stateless sentences with no actor. |
| `patient_what_is_affected` | exact phrase from sentence, `NONE`, or `UNSURE` | What/who is directly acted on, given, seen, read, etc.? |
| `recipient_or_beneficiary` | exact phrase from sentence, `NONE`, or `UNSURE` | To whom / for whom is something given, said, bought, or done (e.g., *"to Sita"*, *"for the child"*)? Also mark experiencers here if relevant (note in comments). |
| `ke_function` | `possessive`, `object_dom`, `recipient`, `experiencer_subj`, `participle`, `multiple`, `none`, `unsure` | Primary function of `के` in the sentence. Use `none` if `के` is absent; use `multiple` if `के` appears 2+ times with different roles (explain each in `comments_or_dialect_note`, e.g., `के1=poss; के2=dom`). Note: `का` meaning *"what"* is **not** a postposition! |
| `word_order_label` | `SOV`, `OSV`, `SVO`, `OVS`, `SIOV`, `OISV`, `ISOV`, `postverbal`, `other`, `unclear` | Core clause order of Subject (`S`), Object (`O`), Recipient/Indirect Object (`I`), Verb (`V`). Use `postverbal` if an argument/adjunct occurs *after* the main verb (excluding pure punctuation). |
| `same_core_meaning_as_pair_a` | `yes`, `no`, `na`, `unsure` | **Part 1:** write `na`. **Part 2:** for variant `b`, `c`, `d`, answer whether it describes the **same event** (*same who-did-what-to-whom*, ignoring emphasis/topic focus!) as variant `a` of the same `pair_id`. For variant `a` itself, write `na`. |
| `english_translation` | free text | Natural English translation reflecting your interpretation (literal gloss helpful in parentheses if ambiguous). |
| `annotator_confidence` | `high`, `med`, `low` | Self-reported certainty in your role and `ke_function` judgment. |
| `comments_or_dialect_note` | free text | Flag: ambiguity (2+ readings), missing context, dialect difference (e.g., *"we'd say देखलें instead of देखनीं"*), typo, or why a scrambled sentence feels odd. |

---

## 3. Worked Examples (Illustrative Only — Not in Test Sheet)

1. **Simple transitive with unmarked object:**
   - *"लड़का आम खइलस।"* -> `natural=5`, `hindi_influenced=no`, `agent=लड़का`, `patient=आम`, `recipient=NONE`, `ke_function=none`, `word_order=SOV`, `same_core_meaning=na`.
2. **Same words, `के` used twice (possessive + object):**
   - If you mark `ke_function=multiple`, write in comments: `के1=possessive (X's Y); के2=object_dom (to/at Z)`.
3. **Scrambling vs. Role Reversal (`same_core_meaning_as_pair_a`):**
   - Changing emphasis (*"A book, Ram gave to Sita"* vs *"Ram gave Sita a book"*) keeps the **same** giver, recipient, and object -> **`yes`**.
   - Swapping giver and recipient (*"Sita gave Ram a book"*) changes who gave to whom -> **`no`**.
   - If a variant is ungrammatical or totally ambiguous so you cannot tell who acted -> **`unsure`** (and lower `is_natural_bhojpuri_1to5`).

---

## 4. What Happens After Both Sheets Are Completed?

1. **Freeze both raw files** before comparing (keep unmodified backups `annotator_1_raw.csv` and `annotator_2_raw.csv`).
2. Run inter-annotator agreement:
   ```bash
   python3 scripts/compute_iaa.py \
     --a1 data/annotator_1_sheet.csv \
     --a2 data/annotator_2_sheet.csv \
     --out-dir data/iaa_results
   ```
3. Report **raw agreement**, **Cohen's κ** (unweighted for categorical, quadratic weighted for 1–5 naturalness), and **PABAK** (for skewed label distributions) **before** adjudication.
4. Meet to adjudicate disagreements (`disagreements.csv`). Preserve legitimate dialect differences rather than forcing consensus on genuinely ambiguous items!
5. Note on **formal grammar mentor review**: Once adjudicated, share the `part2_minimal_pairs` judgments + any new failure cases discovered in `part1` with a formal-grammar mentor to review the pregroup type assignments in `grammar/pregroup_engine.py`.

---

## 5. Attribution & Licensing

Source corpus: **Project Varanasi, NLPRL, IIT (BHU), Varanasi** (`bhojpuri-chunked-ver-1.3.txt`), licensed under **CC BY-NC-SA 4.0** (https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources). Derived annotation sheets remain **CC BY-NC-SA 4.0** (non-commercial research, share-alike, attribute original creators).
