#!/usr/bin/env python3
"""
Build v2 fully blinded annotation sheets, reclassified 190-row audit table,
separate Pass 2 paired-equivalence sheets, 28-item blinded pilot packet, and
dialect metadata template.

Never modifies any v1 file from baseline commit f0e8ea4.
Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER_V1 = ROOT / "data" / "annotation_sheet_master.csv"
OUT_DIR = ROOT / "data" / "v2_blinded"

# Exact row-by-row manual audit reclassification grounded in VALIDATION_REPORT.md §5
# Tuple format: (v2_reclassified_category, on_target_v1_bucket, audit_issue_note)
MANUAL_PART1_AUDIT: dict[str, tuple[str, str, str]] = {
    # ditrans_recip (n=8)
    "BHO-001": ("passive_or_naming", "no", "Passive light-verb construction (बदल दिहल जाव), not active ditransitive"),
    "BHO-002": ("ditrans_or_3arg_borderline", "borderline", "3-arg 'बतवले' with से + के; verify if भरत सिंह के is GEN of परिचय or recipient"),
    "BHO-003": ("ditrans_or_3arg_borderline", "borderline", "3-arg 'बतवले' with हमरा लगे + अखबार के खबर (GEN inside O, locative adjunct)"),
    "BHO-004": ("passive_or_naming", "no", "Passive 'आर्डर ... दिहल गइल बा', not prototypical active ditransitive"),
    "BHO-005": ("passive_or_naming", "no", "Passive naming verb 'राजा कहल जाँय' with GEN के/क"),
    "BHO-006": ("passive_or_naming", "no", "Passive naming verb 'कहल जाई', fragmented punctuation"),
    "BHO-007": ("ditrans_recip_clean", "yes", "Clear active ditransitive 'सुनवनी' with recipient 'हमरा के'"),
    "BHO-008": ("passive_or_naming", "no", "Passive 'दिहल गइल बा'; शब्दन के is target/recipient of translation"),

    # ke_obj_trans (n=32)
    "BHO-009": ("dom_transitive", "yes", "Clear DOM object 'अबरा के' with transitive 'चंपलस'"),
    "BHO-010": ("dom_transitive", "yes", "Clear DOM object 'कवनो लउंडा के'; OCR typo 'बोलार्इं' (बोलाईं)"),
    "BHO-011": ("ke_obj_or_gen_uncertain", "borderline", "Verb 'सोचसु' with 'एडमिशन के'; possibly elliptical 'सोचे के'/topic-GEN"),
    "BHO-012": ("dom_transitive", "yes", "DOM 'मेहरारू के' plus earlier 'हहा के' (possessive or participle? verify)"),
    "BHO-013": ("experiencer_dative", "no", "Copular/possessive 'हमनी के इहै नेति बा', not transitive DOM"),
    "BHO-014": ("nonfinite_purpose_ke", "borderline", "'ओकरा के चालू करे खातिर' embedded DOM inside purpose clause + copula 'बाड़न'"),
    "BHO-015": ("dom_transitive", "yes", "Clear reflexive DOM 'अपना के' with 'पावत रहलन'"),
    "BHO-016": ("experiencer_dative", "no", "Dative-experiencer causative 'आप सब के ... दुख तकलीफ ना होखे देब'"),
    "BHO-017": ("ditrans_or_caus_ke", "borderline", "Ditransitive/benefactive 'हमरा के ई का देखावत बानी जा' (recipient-like के)"),
    "BHO-018": ("copula_or_origin", "no", "Copular origin 'मेरठ के हउंए', not DOM object"),
    "BHO-019": ("copula_or_origin", "no", "Copular origin 'यूपी बिहार के बा' (+ earlier GEN 'गुजरात के')"),
    "BHO-020": ("ditrans_or_caus_ke", "borderline", "Embedded 'हमरा के बेवकूफ बनावे के' (DOM + infinitival GEN/CP) under 'सोचले बाड़ऽ'"),
    "BHO-021": ("ditrans_or_caus_ke", "borderline", "Ditransitive 'कहलसि ह' with 'हमरा के' (recipient) + 'बेसहे के' (infinitival)"),
    "BHO-022": ("dom_transitive", "yes", "Clear DOM object 'जयराज के' with 'देखत'"),
    "BHO-023": ("copula_or_origin", "no", "Copular 'ह' with GEN 'हमनी के लोकतंत्र क विकास'"),
    "BHO-024": ("copula_or_origin", "no", "Copular class/origin 'मध्यम आय वर्ग के रहलन'"),
    "BHO-025": ("genitive_relational", "no", "Spatial relational postposition 'लोगन के लगे रहब' (copular/locative)"),
    "BHO-026": ("experiencer_dative", "no", "Experiencer 'अपना के ... निम्मन नइखै लागत'"),
    "BHO-027": ("experiencer_dative", "no", "Experiencer 'हमनी के सभ मालूम बा'"),
    "BHO-028": ("fragment_or_horoscope", "no", "Horoscope line with typo/fused copula 'जोगबा' ('जोग बा')"),
    "BHO-029": ("dom_transitive", "yes", "Clear DOM object 'बाबूजी के' with 'बोलवले बाड़े'"),
    "BHO-030": ("experiencer_dative", "no", "Dative-experiencer 'हमरा के ... सेवा चाहति बा'"),
    "BHO-031": ("dom_transitive", "yes", "Dual-के + CP 'भेज के' + DOM 'लइका के' and 'चाची जी के'"),
    "BHO-032": ("dom_transitive", "yes", "Passive-promoted DOM-marked 'ओकरा के ... मानल जाला'"),
    "BHO-033": ("experiencer_dative", "no", "Experiencer/relational 'जोखन का माई के आँख ... नौजवान के लागलि' (multiple के/का)"),
    "BHO-034": ("dom_transitive", "yes", "Passive with DOM/patient 'दूनों कर्जा के निपटावल गइल' + CP 'बेंचि के' + GEN 'बनिया के'"),
    "BHO-035": ("genitive_relational", "no", "Existential/copular 'हमनी के घरे मेहरारू के ईजत रहल हा'"),
    "BHO-036": ("dom_transitive", "yes", "Clear DOM 'लाखो लोगन के' + CP 'तड़पा तड़पा के' + 'मरले रहन'"),
    "BHO-037": ("fragment_or_horoscope", "no", "Fragment/horoscope copular line 'परिवर्तन के बा' (elliptical head noun?)"),
    "BHO-038": ("ditrans_or_caus_ke", "borderline", "Clear ditransitive recipient 'उनकरा के' + 'का जवाब दीं'"),
    "BHO-039": ("dom_transitive", "yes", "Clear DOM 'मन के' with 'मोह लेता' (+ GEN 'प्रकृति के')"),
    "BHO-040": ("copula_or_origin", "no", "Copular age predicate 'आठ दस साल के रहलन'"),

    # perf_trans_no_ne (n=24)
    "BHO-050": ("perf_trans_prodrop_or_uncertain", "borderline", "Omitted/pro-drop object ('केंवाड़ी का आड़ से कइले बा')"),
    "BHO-057": ("perf_trans_prodrop_or_uncertain", "borderline", "Intransitive/directional 'ओर देखले' without overt NP object"),
    "BHO-059": ("fragment_or_participial", "no", "Participial/elliptical clause ending in 'लिहले' without finite aux"),

    # ke_poss (n=30)
    "BHO-065": ("genitive_horoscope", "borderline", "Valid GEN 'सफलता के जोग' but horoscope/formulaic register"),
    "BHO-071": ("dative_possessive", "no", "Predicative/dative possession 'हमनियो के ... बेटी पतोह बाड़ी', not adnominal GEN"),
    "BHO-074": ("conjunctive_participle", "no", "Conjunctive participle 'बनठन के', not possessive GEN"),
    "BHO-075": ("temporal_or_typo_ke", "no", "Likely temporal/typo 'पाछि के' before intransitive 'बनि गइलँऽ'"),
    "BHO-087": ("dom_transitive_scrambled", "no", "Scrambled OSV DOM object 'तवनो के हिडिमा सह जातिया', NOT possessive!"),
    "BHO-090": ("genitive_horoscope", "borderline", "Valid GEN 'घर , वाहन के योग बा' but horoscope/formulaic register"),

    # bare_obj_trans (n=28)
    "BHO-095": ("bare_obj_trans_clean", "yes", "Clean bare object 'हमार साधुवाद लिहीं' (imperative/honorific)"),
    "BHO-096": ("intransitive_or_modal", "no", "Experiencer/evaluative 'जोखन का ई नीक ना लागे'"),
    "BHO-097": ("intransitive_or_modal", "no", "Compound intransitive 'लट्टू हो गइल' (missed by first-token filter)"),
    "BHO-098": ("intransitive_or_modal", "no", "Passive/intransitive 'ना बुझाइल'"),
    "BHO-099": ("bare_obj_trans_clean", "yes", "Clean bare object 'चाउर फटकत' + light verb 'मुसुकी काटत रहली'"),
    "BHO-100": ("intransitive_or_modal", "no", "Compound intransitive 'आन्हर हो गइल रहलीं'"),
    "BHO-101": ("bare_obj_trans_clean", "yes", "Transitive/passive-like 'आपन कर्तव्य काहे भुलाइल जात बानी ?' (verify voice)"),
    "BHO-102": ("intransitive_or_modal", "no", "Copular/existential 'नाँव होइत'"),
    "BHO-103": ("intransitive_or_modal", "no", "Intransitive 'उपजल'"),
    "BHO-104": ("intransitive_or_modal", "no", "Intransitive/psych 'बुरा मान जाई'"),
    "BHO-105": ("copula_or_origin", "no", "Equational copula 'हऊ'"),
    "BHO-106": ("copula_or_origin", "no", "Stative/passive 'धइल बा' with interrogative 'का' ('what')"),
    "BHO-107": ("copula_or_origin", "no", "Copula 'ह'"),
    "BHO-108": ("passive_or_naming", "no", "Passive 'मानल जात रहलन'"),
    "BHO-109": ("intransitive_or_modal", "no", "Stative intransitive 'ओठँघल रहनी'"),
    "BHO-110": ("bare_obj_trans_prodrop", "borderline", "Transitive 'छोड़ले बा' with pro-drop object or subject"),
    "BHO-111": ("intransitive_or_modal", "no", "Intransitive 'बाधा आई'"),
    "BHO-112": ("intransitive_or_modal", "no", "Intransitive 'ना रहसु'"),
    "BHO-113": ("intransitive_or_modal", "no", "Compound intransitive 'बन गइल'"),
    "BHO-114": ("intransitive_or_modal", "no", "Intransitive 'पड़ी'"),
    "BHO-115": ("intransitive_or_modal", "no", "Modal 'होखे के चाहीं'"),
    "BHO-116": ("intransitive_or_modal", "no", "Intransitive 'सरके लागत बो'"),
    "BHO-117": ("bare_obj_trans_clean", "yes", "Bare object / LV 'आपन बतकुच्चन करत रहब'"),
    "BHO-118": ("intransitive_or_modal", "no", "Compound intransitive 'राज करत चलि आइल'"),
    "BHO-119": ("copula_or_origin", "no", "Existential/experiencer 'रूचि रहेला'"),
    "BHO-120": ("bare_obj_trans_clean", "yes", "Light-verb transitive 'भरोसा करऽ'"),
    "BHO-121": ("bare_obj_trans_clean", "yes", "Clean bare object 'करिया हंडि़या ध देहली सन' (with plural clitic सन)"),
    "BHO-122": ("intransitive_or_modal", "no", "Compound intransitive 'चल गइले'"),

    # non_sov_or_front (n=20)
    "BHO-123": ("vocative_or_adverb_final", "no", "Postverbal adverb/particle 'थोरे', not argument"),
    "BHO-124": ("postverbal_extraposition", "yes", "Genuine postverbal oblique argument 'केहू से' after 'छिपल नइखे'"),
    "BHO-125": ("plural_clitic_final", "no", "Postverbal plural clitic 'लो' mis-chunked as NP"),
    "BHO-126": ("vocative_or_adverb_final", "no", "Postverbal temporal adverb 'अब'"),
    "BHO-127": ("vocative_or_adverb_final", "no", "Postverbal vocative 'सरकार'"),
    "BHO-128": ("postverbal_extraposition", "yes", "Genuine postverbal possessor/pronoun 'राउर' after 'ना होखे'"),
    "BHO-129": ("vocative_or_adverb_final", "no", "Postverbal vocative 'इयवा'"),
    "BHO-130": ("vocative_or_adverb_final", "no", "Postverbal adverbial fragment 'आजु तकले कब्बो ना'"),
    "BHO-131": ("vocative_or_adverb_final", "no", "Postverbal locative adverb 'एहीजा'"),
    "BHO-132": ("postverbal_extraposition", "yes", "Genuine right-extraposed origin PP 'पंजाब के' after 'बा'"),
    "BHO-133": ("direct_quote_final", "no", "Postverbal quoted utterance '- ओने केने जी ?'"),
    "BHO-134": ("chunker_error_vgnf", "no", "Chunker mis-tagged 'खाए बदे' (VGNF purpose) as VGF; actually SOV"),
    "BHO-135": ("postverbal_extraposition", "yes", "Postverbal adjunct/extraposition 'खासतौर से बशर आर' (verify spelling 'आर')"),
    "BHO-136": ("fragment_or_verbless", "no", "Verbless idiom 'देह में चिरले खून ना'"),
    "BHO-137": ("postverbal_extraposition", "yes", "Right-extraposed coordinated NP list 'गेंहू तेल गूर' after 'बा'"),
    "BHO-138": ("postverbal_extraposition", "yes", "Genuine poetic VOS/V-initial inversion 'पास बुलावति बा जन जन के लतिका कऽ सुघराई'"),
    "BHO-139": ("plural_clitic_final", "no", "Postverbal plural clitic 'लोग' mis-chunked as NP"),
    "BHO-140": ("fragment_or_verbless", "no", "Verbless parallel NP line"),
    "BHO-141": ("vocative_or_adverb_final", "no", "Postverbal vocative 'मेठ जी'"),
    "BHO-142": ("vocative_or_adverb_final", "no", "Postverbal vocative 'बछिया'"),
}

# 28 stratified pilot items (16 Part-1 corpus + 12 Part-2, max 1 per MP family so zero twin leakage!)
PILOT_V1_IDS = [
    # 16 Part 1 authentic IIT-BHU items across phenomena
    "BHO-007",  # ditrans_recip_clean
    "BHO-003",  # ditrans_or_3arg_borderline
    "BHO-009",  # dom_transitive
    "BHO-012",  # dom_transitive + earlier ke
    "BHO-022",  # dom_transitive (देखत)
    "BHO-027",  # experiencer_dative (हमनी के)
    "BHO-031",  # dual-ke DOM + CP
    "BHO-038",  # ditrans_or_caus_ke (उनकरा के)
    "BHO-045",  # perf_trans_no_ne
    "BHO-047",  # perf_trans_no_ne (interrogative + DOM)
    "BHO-069",  # genitive_relational
    "BHO-074",  # conjunctive_participle (बनठन के)
    "BHO-087",  # scrambled OSV DOM (reclassified from ke_poss!)
    "BHO-095",  # bare_obj_trans_clean
    "BHO-124",  # postverbal_extraposition (केहू से)
    "BHO-132",  # postverbal_extraposition (पंजाब के)
    # 12 Part 2 items (strictly 1 from each MP-01..MP-12 family; MP-11a is corpus-seeded!)
    "MP-01d",   # Hindi ने probe
    "MP-02b",   # scrambled DOM OSV
    "MP-03c",   # bare animate ambiguity
    "MP-04d",   # Hindi ने/को probe
    "MP-05a",   # oblique pronoun recipient
    "MP-06c",   # dual-के (GEN + DAT)
    "MP-07a",   # benefactive खातिर
    "MP-08d",   # postverbal से
    "MP-09c",   # split-GEN ungrammaticality probe
    "MP-10a",   # experiencer के
    "MP-11a",   # corpus seed (हमरा के लूटि के...)
    "MP-12d",   # agreement mismatch probe
]

FORBIDDEN_LEAK_TERMS = [
    "probe",
    "control",
    "ungramm",
    "syncretism",
    "minimal_pair",
    "iitbhu",
    "iit-bhu",
    "bho-",
    "mp-",
    "source_type",
    "source_location",
    "condition",
    "pair_id",
    "category",
    "task_prompt",
    "hindi_ne",
    "hindi_ko",
    "split_ke",
    "agr_mismatch",
    "role_reversed",
    "scrambled_",
    "corpus_original",
    "corpus_seed",
]

PASS1_FIELDS = [
    "item_id",
    "original_sentence",
    "transliteration",
    "is_natural_bhojpuri_1to5",
    "is_hindi_influenced_yes_no_unsure",
    "agent_who_does_action",
    "patient_what_is_affected",
    "recipient_or_beneficiary",
    "ke_function",
    "ke_roles_list",
    "word_order_label",
    "english_translation",
    "annotator_confidence",
    "comments_or_dialect_note",
]

PASS2_FIELDS = [
    "pair_item_id",
    "sentence_X",
    "sentence_Y",
    "same_core_event_X_vs_Y",
    "more_natural_X_Y_equal_neither",
    "difference_note",
    "annotator_confidence",
]


def reclassify_row(r: dict[str, str]) -> tuple[str, str, str]:
    sid = r["sentence_id"]
    if r["section"] == "part2_minimal_pairs":
        st = r["source_type"]
        if st == "iitbhu_corpus":
            return ("part2_corpus_seed", "na_part2", f"Verbatim IIT-BHU seed for {r['pair_id']} ({r['condition']})")
        return (f"part2_{r['condition']}", "na_part2", f"Constructed minimal-pair variant ({r['pair_id']})")

    if sid in MANUAL_PART1_AUDIT:
        return MANUAL_PART1_AUDIT[sid]
    cat = r["category"]
    if cat == "perf_trans_no_ne":
        return ("perf_trans_no_ne_clean", "yes", "Past/perfective transitive without 'ने' (note: occasional Hindi loans)")
    if cat == "ke_poss":
        return ("genitive_relational_clean", "yes", "Adnominal genitive/relational 'के' (note: clause itself may be copular/intransitive)")
    return (cat, "borderline", "Unreviewed fallback")


def assert_no_blinding_leaks(path: Path) -> None:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    assert rows, f"Empty CSV: {path}"
    header_joined = " | ".join(rows[0]).lower()
    for term in FORBIDDEN_LEAK_TERMS:
        assert term not in header_joined, f"HEADER LEAK '{term}' in {path.name}: {rows[0]}"
    for ridx, row in enumerate(rows[1:], start=2):
        text = " | ".join(row).lower()
        for term in FORBIDDEN_LEAK_TERMS:
            assert term not in text, f"CELL LEAK '{term}' in {path.name} line {ridx}: {row[:3]}"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with MASTER_V1.open(encoding="utf-8-sig", newline="") as f:
        v1_rows = list(csv.DictReader(f))
    assert len(v1_rows) == 190, f"Expected 190 rows, got {len(v1_rows)}"
    assert len(PILOT_V1_IDS) == 28 and len(set(PILOT_V1_IDS)) == 28

    # Confirm provenance counts
    st_counts = Counter(r["source_type"] for r in v1_rows)
    assert st_counts["iitbhu_corpus"] == 145 and st_counts["minimal_pair_proposed"] == 45, st_counts

    # Assign opaque random IDs ITEM-001..ITEM-190 deterministically
    rng_id = random.Random(20261231)
    perm_indices = list(range(len(v1_rows)))
    rng_id.shuffle(perm_indices)
    v1_to_opaque: dict[str, str] = {}
    for rank, idx in enumerate(perm_indices, start=1):
        v1_to_opaque[v1_rows[idx]["sentence_id"]] = f"ITEM-{rank:03d}"

    pilot_set = set(PILOT_V1_IDS)
    # Build reclassified audit table and private blinding key
    reclassified_rows: list[dict] = []
    private_key_rows: list[dict] = []
    pass1_base_rows: list[dict] = []

    for r in v1_rows:
        sid = r["sentence_id"]
        oid = v1_to_opaque[sid]
        v2_cat, on_tgt, note = reclassify_row(r)
        is_pilot = "yes" if sid in pilot_set else "no"

        reclassified_rows.append({
            "opaque_item_id": oid,
            "v1_sentence_id": sid,
            "pair_id": r["pair_id"],
            "condition": r["condition"],
            "section": r["section"],
            "source_type": r["source_type"],
            "source_corpus": r["source_corpus"],
            "source_location": r["source_location"],
            "v1_category": r["category"],
            "v2_reclassified_category": v2_cat,
            "on_target_v1_bucket": on_tgt,
            "in_pilot_28": is_pilot,
            "audit_issue_note": note,
            "original_sentence": r["original_sentence"],
            "transliteration": r["transliteration"],
            "license": r["license"],
            "attribution": r["attribution"],
        })

        private_key_rows.append({
            "opaque_item_id": oid,
            "v1_sentence_id": sid,
            "pair_id": r["pair_id"],
            "condition": r["condition"],
            "section": r["section"],
            "source_type": r["source_type"],
            "source_location": r["source_location"],
            "v1_category": r["category"],
            "v2_reclassified_category": v2_cat,
            "on_target_v1_bucket": on_tgt,
            "in_pilot_28": is_pilot,
            "license": r["license"],
            "attribution": r["attribution"],
        })

        blank_row = {k: "" for k in PASS1_FIELDS}
        blank_row["item_id"] = oid
        blank_row["original_sentence"] = r["original_sentence"]
        blank_row["transliteration"] = r["transliteration"]
        pass1_base_rows.append(blank_row)

    # Sort audit/key cleanly by opaque_item_id for easy joins; write both
    reclassified_rows.sort(key=lambda x: x["v1_sentence_id"])
    private_key_rows.sort(key=lambda x: x["opaque_item_id"])
    write_csv(OUT_DIR / "reclassified_190_audit.csv", list(reclassified_rows[0].keys()), reclassified_rows)
    write_csv(OUT_DIR / "blind_key_PRIVATE.csv", list(private_key_rows[0].keys()), private_key_rows)

    # Generate Pass 1 full blinded sheets with DISTINCT random shuffles for A1 vs A2
    a1_full = [dict(x) for x in pass1_base_rows]
    a2_full = [dict(x) for x in pass1_base_rows]
    random.Random(101).shuffle(a1_full)
    random.Random(202).shuffle(a2_full)
    write_csv(OUT_DIR / "full_annotator_1_blind.csv", PASS1_FIELDS, a1_full)
    write_csv(OUT_DIR / "full_annotator_2_blind.csv", PASS1_FIELDS, a2_full)

    # Generate 28-item blinded pilot packet (same opaque IDs, distinct shuffles)
    pilot_oids = {v1_to_opaque[s] for s in PILOT_V1_IDS}
    pilot_a1 = [dict(x) for x in pass1_base_rows if x["item_id"] in pilot_oids]
    pilot_a2 = [dict(x) for x in pass1_base_rows if x["item_id"] in pilot_oids]
    random.Random(303).shuffle(pilot_a1)
    random.Random(404).shuffle(pilot_a2)
    assert len(pilot_a1) == 28 and len(pilot_a2) == 28
    write_csv(OUT_DIR / "pilot_annotator_1.csv", PASS1_FIELDS, pilot_a1)
    write_csv(OUT_DIR / "pilot_annotator_2.csv", PASS1_FIELDS, pilot_a2)

    # Generate Pass 2 paired-equivalence sheets (STRICTLY 36 non-'a' minimal-pair comparisons)
    by_sid = {r["sentence_id"]: r for r in v1_rows}
    pair_defs = []
    for mp_num in range(1, 13):
        anchor_sid = f"MP-{mp_num:02d}a"
        anchor = by_sid[anchor_sid]
        for suffix in ("b", "c", "d"):
            target_sid = f"MP-{mp_num:02d}{suffix}"
            target = by_sid[target_sid]
            pair_defs.append((anchor, target))
    assert len(pair_defs) == 36

    rng_pair = random.Random(505)
    rng_pair.shuffle(pair_defs)
    pass2_base: list[dict] = []
    pass2_key: list[dict] = []
    for idx, (anchor, target) in enumerate(pair_defs, start=1):
        pid = f"PAIR-{idx:02d}"
        swap = rng_pair.random() < 0.5
        if swap:
            sent_x, sent_y = target["original_sentence"], anchor["original_sentence"]
            x_role, y_role = "target", "anchor"
        else:
            sent_x, sent_y = anchor["original_sentence"], target["original_sentence"]
            x_role, y_role = "anchor", "target"
        pass2_base.append({
            "pair_item_id": pid,
            "sentence_X": sent_x,
            "sentence_Y": sent_y,
            "same_core_event_X_vs_Y": "",
            "more_natural_X_Y_equal_neither": "",
            "difference_note": "",
            "annotator_confidence": "",
        })
        pass2_key.append({
            "pair_item_id": pid,
            "pair_id": anchor["pair_id"],
            "anchor_v1_id": anchor["sentence_id"],
            "anchor_opaque_id": v1_to_opaque[anchor["sentence_id"]],
            "target_v1_id": target["sentence_id"],
            "target_opaque_id": v1_to_opaque[target["sentence_id"]],
            "target_condition": target["condition"],
            "X_is": x_role,
            "Y_is": y_role,
        })

    write_csv(OUT_DIR / "paired_pass2_key_PRIVATE.csv", list(pass2_key[0].keys()), pass2_key)
    p2_a1 = [dict(x) for x in pass2_base]
    p2_a2 = [dict(x) for x in pass2_base]
    random.Random(606).shuffle(p2_a1)
    random.Random(707).shuffle(p2_a2)
    write_csv(OUT_DIR / "paired_pass2_annotator_1.csv", PASS2_FIELDS, p2_a1)
    write_csv(OUT_DIR / "paired_pass2_annotator_2.csv", PASS2_FIELDS, p2_a2)

    # Dialect metadata template (one row per annotator)
    meta_fields = [
        "annotator_id",
        "home_district_and_state",
        "dialect_area_group",
        "native_bhojpuri_since_age",
        "daily_languages_ranked",
        "hindi_schooling_years",
        "devanagari_bhojpuri_reading_comfort_1to5",
        "urban_or_rural_upbringing",
        "notes_on_regional_features",
    ]
    write_csv(OUT_DIR / "annotator_metadata_template.csv", meta_fields, [
        {k: ("A1" if k == "annotator_id" else "") for k in meta_fields},
        {k: ("A2" if k == "annotator_id" else "") for k in meta_fields},
    ])

    # Run strict zero-leak verification across ALL annotator-facing CSVs
    annotator_csvs = [
        OUT_DIR / "full_annotator_1_blind.csv",
        OUT_DIR / "full_annotator_2_blind.csv",
        OUT_DIR / "pilot_annotator_1.csv",
        OUT_DIR / "pilot_annotator_2.csv",
        OUT_DIR / "paired_pass2_annotator_1.csv",
        OUT_DIR / "paired_pass2_annotator_2.csv",
    ]
    for p in annotator_csvs:
        assert_no_blinding_leaks(p)

    # Emit summary JSON for audit transparency
    part1_reclass = [r for r in reclassified_rows if r["section"] == "part1_corpus_sentences"]
    summary = {
        "n_total": len(reclassified_rows),
        "source_type_counts": dict(st_counts),
        "part1_on_target_by_v1_category": {
            cat: dict(Counter(r["on_target_v1_bucket"] for r in part1_reclass if r["v1_category"] == cat))
            for cat in sorted({r["v1_category"] for r in part1_reclass})
        },
        "part1_overall_on_target": dict(Counter(r["on_target_v1_bucket"] for r in part1_reclass)),
        "v2_reclassified_counts": dict(Counter(r["v2_reclassified_category"] for r in reclassified_rows).most_common()),
        "pilot_n": len(pilot_a1),
        "pilot_source_counts": dict(Counter(r["source_type"] for r in reclassified_rows if r["in_pilot_28"] == "yes")),
        "pilot_mp_families_count": len({r["pair_id"] for r in reclassified_rows if r["in_pilot_28"] == "yes" and r["pair_id"]}),
        "pass2_pairs_n": len(pass2_base),
        "blinding_leak_checks_passed": [p.name for p in annotator_csvs],
    }
    (OUT_DIR / "v2_sheet_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Verify ordering differs between A1 and A2
    assert [r["item_id"] for r in a1_full] != [r["item_id"] for r in a2_full]
    assert [r["item_id"] for r in pilot_a1] != [r["item_id"] for r in pilot_a2]
    assert [r["pair_item_id"] for r in p2_a1] != [r["pair_item_id"] for r in p2_a2]

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("PASS: All 6 annotator-facing CSVs passed zero-leak blinding checks and distinct-shuffle checks.")


if __name__ == "__main__":
    main()
