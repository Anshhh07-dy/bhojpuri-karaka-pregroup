# Native-Speaker Annotation Guide (Stage Four Pilot — Blinded Protocol v3)

> **Researcher instruction (keep outside annotator packets):**
> Share **only** the annotator's own assigned CSV (`pilot_v3_annotator_{k}.csv` first, then `pilot_v3_pass2_annotator_{k}.csv` **only after** Pass 1 is saved and locked), this guide, and `annotator_metadata_v3_template.csv`.
> **Never** share `pilot_v3_key_PRIVATE.csv`, `pilot_v3_pass2_key_PRIVATE.csv`, `data/annotator_{1,2}_sheet.csv` (legacy v1), or any file from `data/v2_blinded/`.

---

## General Rules

1. **Work independently.** Do not discuss sentences or compare notes with any other annotator until both raw files are saved and locked.
2. **Use your own everyday spoken Bhojpuri.** Do not correct sentences toward school/textbook Hindi or toward what you think a book "should" say.
3. **Cross-dialect differences are expected and valuable.** There is no single "correct" answer; record how *you* understand each sentence naturally.
4. **Never leave cells blank unless skipping unintentionally.** Follow the four distinct status codes below carefully:
   - **Blank (`""`)**: Reserved for accidental skips (*treated as `missing` data*).
   - **`UNSURE`**: You read the sentence and tried to answer, **but cannot decide** (e.g., ambiguous, confusing, or unfamiliar word).
   - **`NA`**: The question **genuinely does not apply** to this sentence (e.g., `ke_primary_function = NA` when the word `के` does not appear; `recipient_or_experiencer_span = NA` when nobody receives/experiences anything; `patient_span = NA` for an action with no affected object).
   - **`PRO_DROP`** *(span fields only)*: The sentence describes a real participant who is **understood from context but not spoken** in the sentence.
5. Do **not** modify `item_id`, `pair_id`, `utterance`, `utterance_X`, or `utterance_Y`.

---

## Step 1 — Background (`annotator_metadata_v3_template.csv`)

Fill your assigned row (`A1`, `A2`, …):
- Mark `is_researcher_self_yes_no` as `yes` if you are one of the project researchers (otherwise `no`). Researcher judgments are recorded separately and **not** counted as independent validation.
- Record your home district/state, dialect region, languages spoken daily, years of Hindi schooling, Devanagari reading comfort (`1–5`), and urban/rural upbringing.

---

## Step 2 — Pass 1 (`pilot_v3_annotator_{k}.csv`, 44 sentences)

Complete and save **Pass 1** *before* opening Pass 2.

| Column | Allowed Values | Instructions |
| --- | --- | --- |
| `is_natural_bhojpuri_1to5_or_UNSURE` | `1`, `2`, `3`, `4`, `5`, or `UNSURE` | `5` = completely natural Bhojpuri; `4` = natural (slightly literary/regional); `3` = understandable but stiff/unusual; `2` = very unnatural or broken; `1` = ungrammatical / makes no sense; `UNSURE` = cannot judge. |
| `is_hindi_influenced` | `yes`, `no`, `UNSURE` | `yes` if any word, ending, or phrasing feels borrowed from standard Hindi rather than your natural Bhojpuri. |
| `agent_span` | Exact phrase copied from `utterance`, `PRO_DROP`, `NA`, or `UNSURE` | Who/what performs or causes the action? Copy the exact words from `utterance` (e.g., include attached particles if you view them as part of the phrase). |
| `patient_span` | Exact phrase from `utterance`, `PRO_DROP`, `NA`, or `UNSURE` | Who/what is directly acted upon, moved, given, seen, or affected? |
| `recipient_or_experiencer_span` | Exact phrase from `utterance`, `PRO_DROP`, `NA`, or `UNSURE` | To whom / for whom something is done or given, OR who feels/knows/needs/has something. Use `NA` if none. |
| `ke_present` | `yes`, `no`, `UNSURE` | Does the token `के` (spaced or fused inside a word like `ओकराके` / `खोलेके`) occur in this sentence? *(Careful: do not confuse endings like `-ए` on nouns with `के`.)* |
| `ke_primary_function` | `possessive`, `object`, `recipient`, `experiencer`, `verb_participle`, `infinitival_modal`, `wh_who`, `copular_pred`, `relational_pp`, `fused_unclear`, `multiple`, `NA`, `UNSURE` | Use `NA` if `ke_present = no`. Use `multiple` if two or more `के` tokens play different roles (list all roles in the next column). |
| `ke_all_roles_list` | Semicolon-separated list of labels above, `NA`, or `UNSURE` | List **every** `के` occurrence left-to-right (keep repeats, e.g., `possessive;recipient` or `object;verb_participle`). Use `NA` if `के` is absent. |
| `clause_order_label` | `SOV`, `OSV`, `SVO`, `OVS`, `SIOV`, `SOIV`, `OSIV`, `OISV`, `ISOV`, `IOSV`, `postverbal`, `V_initial`, `other`, `UNSURE` | Order of Subject (`S`), direct Object (`O`), Indirect object/experiencer (`I`), and main Verb (`V`). Use `postverbal` if a main argument follows the verb (ignore punctuation). |
| `english_gloss` | Free text or `UNSURE` | Natural English translation capturing your reading. If two readings are possible, give both! |
| `confidence` | `high`, `med`, `low`, `UNSURE` | Overall certainty in your annotation of this sentence. |
| `notes_or_dialect_comment` | Free text (optional) | Note ambiguity, alternative phrasing in your region, spelling/OCR issues, or context needed. |

---

## Step 3 — Pass 2 (`pilot_v3_pass2_annotator_{k}.csv`, 12 sentence pairs)

Open **only after** saving and locking Pass 1. *(Whether `X` or `Y` appears first is randomized per pair.)*

| Column | Allowed Values | Instructions |
| --- | --- | --- |
| `same_core_event` | `yes`, `no`, `NA`, `UNSURE` | Do `utterance_X` and `utterance_Y` express the **same basic who-did-what-to-whom meaning** (ignoring emphasis or phrasing style)? Use `NA` if either sentence is ungrammatical/uninterpretable so no event comparison applies; `UNSURE` if ambiguous. |
| `preferred_phrasing` | `X`, `Y`, `equal`, `neither`, `UNSURE` | Which sounds more natural in your spoken Bhojpuri? |
| `difference_note` | Free text | Briefly state what feels different (e.g., emphasis, swapped roles, regional preference, awkwardness). |
| `confidence` | `high`, `med`, `low`, `UNSURE` | Certainty in your pair comparison. |
