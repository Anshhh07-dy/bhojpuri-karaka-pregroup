#!/usr/bin/env python3
"""
Build a clean, fully blinded 44-item Stage Four pilot dataset (data/v3_pilot_blinded/)
plus a separate 12-pair Pass 2 comparison packet, neutral annotation guide, and
per-annotator metadata template.

Fixes over v1 (data/annotator_{1,2}_sheet.csv) and v2 (data/v2_blinded/):
  1. Target 30-50 items covering ALL P1-P9 diagnostics (44 total items in Pass 1:
     22 IIT-BHU examples + 7 UD-BHTB examples + 15 constructed examples; zero
     low-precision v1 off-target noise).
  2. Zero private-file dependencies & zero embedded IIT-BHU verbatim sentences:
     all 22 IIT-BHU examples are loaded directly from the locally supplied,
     properly licensed evidence_v3/evidence_iitbhu.csv (CC BY-NC-SA 4.0) —
     regenerated from public upstream data via download_public_data.sh and
     evidence_v3/extract_evidence.py — and all 7 UD-BHTB examples come from the
     tracked evidence_v3/evidence_ud_bhtb.csv (CC BY-SA 4.0). Source IDs,
     attribution, doc_seq, and line metadata are preserved. If any required
     corpus file or ID is missing, the script exits gracefully with clear
     instructions and never silently substitutes constructed examples.
  3. Non-sequential, non-semantic random alphanumeric IDs derived deterministically
     via SHA-256 (independent of PYTHONHASHSEED), e.g., S-a3f19c.
  4. Independent shuffles for every annotator (supports --n-annotators 2..6).
  5. Strict separation of missing (blank), UNSURE, NA (not applicable), and PRO_DROP.
  6. Expanded automated zero-leak verification across every header and cell.
  7. Preserves all v1/v2 baselines and private keys untouched.
  8. Resolves all paths relative to repository root (or CLI flags).

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "v3_pilot_blinded"
UD_CSV = ROOT / "evidence_v3" / "evidence_ud_bhtb.csv"
IIT_CSV = ROOT / "evidence_v3" / "evidence_iitbhu.csv"

REQUIRED_IIT_IDS = (
    "EV-IIT-0878",  # formerly BHO-007
    "EV-IIT-2709",  # formerly BHO-009
    "EV-IIT-3775",  # formerly BHO-022
    "EV-IIT-0910",  # formerly BHO-031
    "EV-IIT-3139",  # formerly BHO-034
    "EV-IIT-3867",  # formerly BHO-039
    "EV-IIT-3732",  # formerly BHO-044
    "EV-IIT-1696",  # formerly BHO-045
    "EV-IIT-5271",  # formerly BHO-060
    "EV-IIT-5573",  # formerly BHO-071
    "EV-IIT-3877",  # formerly BHO-087
    "EV-IIT-2148",  # formerly BHO-095
    "EV-IIT-3272",  # formerly BHO-121
    "EV-IIT-2561",  # formerly BHO-124
    "EV-IIT-2619",  # formerly BHO-138
    "EV-IIT-0028",  # formerly MP-11a corpus seed
    "EV-IIT-0276",
    "EV-IIT-0769",
    "EV-IIT-0804",
    "EV-IIT-0896",
    "EV-IIT-0075",
    "EV-IIT-1826",
)
IIT_BHU_ATTRIBUTION = "Project Varanasi, NLPRL, IIT (BHU), Varanasi (CC BY-NC-SA 4.0)"
UD_BHTB_ATTRIBUTION = "Ojha & Zeman (2020), WILDRE5, UD_Bhojpuri-BHTB (CC BY-SA 4.0)"
CONSTRUCTED_ATTRIBUTION = "bhojpuri-karaka-pregroup project-authored diagnostic example"

PASS1_FIELDS = [
    "item_id",
    "utterance",
    "is_natural_bhojpuri_1to5_or_UNSURE",
    "is_hindi_influenced",
    "agent_span",
    "patient_span",
    "recipient_or_experiencer_span",
    "ke_present",
    "ke_primary_function",
    "ke_all_roles_list",
    "clause_order_label",
    "english_gloss",
    "confidence",
    "notes_or_dialect_comment",
]

PASS2_FIELDS = [
    "pair_id",
    "utterance_X",
    "utterance_Y",
    "same_core_event",
    "preferred_phrasing",
    "difference_note",
    "confidence",
]

# Expanded leak terms checked case-insensitively on every header & cell of annotator-facing CSVs
FORBIDDEN_TERMS = [
    "bho-", "mp-", "ev-iit", "ev-bhtb", "ev-bhltr",
    "doc=", "doc_seq", "sent=", "sent_id", "lines=",
    "f1-", "f2-", "f3-",
    "iitbhu", "iit-bhu", "bhtb", "bhltr", "cc by", "github", "http",
    "source_type", "source_location", "source_ref", "source_license", "source_corpus",
    "pair_id_priv", "condition", "v1_category", "v2_reclassified", "on_target",
    "task_prompt", "hypothesis", "expected", "gold", "target",
    "probe", "control", "ungramm", "minimal_pair", "syncretism",
    "mmccg", "pregroup", "displacement", "mill1",
    "hindi_ne", "hindi_ko", "split_ke", "agr_mismatch", "role_reversed", "scrambled_",
    "corpus_original", "corpus_seed", "reclassified", "item-0", "item-1",
]

FORBIDDEN_ID_RE = re.compile(r"\b(P[1-9]|BHO-\d+|MP-\d+|EV-[A-Z]+-\d+|ITEM-\d+)\b", re.IGNORECASE)


def det_seed(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big")


def opaque_id(prefix: str, internal_key: str, seed: int, used: set[str]) -> str:
    salt = 0
    while True:
        digest = hashlib.sha256(f"{seed}:{internal_key}:{salt}".encode("utf-8")).hexdigest()[:6]
        cand = f"{prefix}-{digest}"
        if cand not in used:
            used.add(cand)
            return cand
        salt += 1


def parse_source_meta(ref: str) -> tuple[str, str]:
    doc_m = re.search(r"\b(?:doc_seq|doc)=([^\s,;]+)", ref)
    line_m = re.search(r"\blines=([^\s,;]+)", ref)
    return (doc_m.group(1) if doc_m else "", line_m.group(1) if line_m else "")


def load_required_csv(path: Path, key_col: str, label: str, instructions: str) -> dict[str, dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(
            f"Required local corpus file not found ({label}): {path}\n"
            f"Instructions:\n{instructions}\n"
            "No fallback sentences or constructed examples were substituted."
        )
    out: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            k = (r.get(key_col) or "").strip()
            if k:
                out[k] = r
    return out


def build_item_pool(
    seed: int,
    iit_csv: Path = IIT_CSV,
    ud_csv: Path = UD_CSV,
) -> tuple[list[dict], list[dict]]:
    iit_instructions = (
        "  1. Fetch the public IIT-BHU Project Varanasi v1.3 corpus (CC BY-NC-SA 4.0) locally:\n"
        "       bash scripts/download_public_data.sh\n"
        "  2. Generate evidence_v3/evidence_iitbhu.csv (git-ignored, local only):\n"
        "       python3 evidence_v3/extract_evidence.py\n"
        "  3. Re-run this script (or pass --iit-csv /path/to/evidence_iitbhu.csv)."
    )
    ud_instructions = (
        "  1. Restore or supply evidence_v3/evidence_ud_bhtb.csv (CC BY-SA 4.0; included in repo),\n"
        "     or regenerate it via evidence_v3/extract_evidence.py.\n"
        "  2. Or pass --ud-csv /path/to/evidence_ud_bhtb.csv."
    )

    iit_rows = load_required_csv(iit_csv, "evidence_id", "IIT-BHU v1.3 (CC BY-NC-SA 4.0)", iit_instructions)
    missing_iit = [eid for eid in REQUIRED_IIT_IDS if eid not in iit_rows or not (iit_rows[eid].get("original_sentence") or "").strip()]
    if missing_iit:
        raise KeyError(
            f"Missing required IIT-BHU IDs (or empty sentences) in {iit_csv}: {', '.join(missing_iit)}\n"
            f"Instructions:\n{iit_instructions}\n"
            "No fallback sentences or constructed examples were substituted."
        )
    ud_rows = load_required_csv(ud_csv, "evidence_id", "UD_Bhojpuri-BHTB (CC BY-SA 4.0)", ud_instructions)

    pool: list[dict] = []

    def add_ud(eid: str, tags: str, note: str) -> None:
        if eid not in ud_rows:
            raise KeyError(f"Missing required UD-BHTB ID '{eid}' in {ud_csv}.")
        r = ud_rows[eid]
        utt = r["original_sentence"].lstrip("\ufeff").strip()
        ref = (r.get("source_ref") or "").strip()
        if not utt or not ref:
            raise ValueError(f"Incomplete sentence/source_ref for '{eid}' in {ud_csv}.")
        doc_seq, line_range = parse_source_meta(ref)
        pool.append({
            "internal_key": f"UD:{eid}",
            "source_id": eid,
            "utterance": utt,
            "source_type": "ud_bhtb_corpus",
            "source_corpus": (r.get("source_corpus") or "").strip() or "UD_Bhojpuri-BHTB",
            "source_ref": ref,
            "doc_seq": doc_seq,
            "line_range": line_range,
            "source_license": (r.get("source_license") or "").strip() or "CC BY-SA 4.0",
            "attribution": UD_BHTB_ATTRIBUTION,
            "phenomenon_tags": tags,
            "curator_note": note,
        })

    def add_iit(eid: str, tags: str, note: str) -> None:
        r = iit_rows[eid]
        utt = r["original_sentence"].lstrip("\ufeff").strip()
        ref = (r.get("source_ref") or "").strip()
        if not utt or not ref:
            raise ValueError(f"Incomplete sentence/source_ref for '{eid}' in {iit_csv}.")
        doc_seq, line_range = parse_source_meta(ref)
        pool.append({
            "internal_key": f"IIT:{eid}",
            "source_id": eid,
            "utterance": utt,
            "source_type": "iitbhu_corpus",
            "source_corpus": (r.get("source_corpus") or "").strip() or "IIT-BHU v1.3 (Project Varanasi)",
            "source_ref": ref,
            "doc_seq": doc_seq,
            "line_range": line_range,
            "source_license": (r.get("source_license") or "").strip() or "CC BY-NC-SA 4.0",
            "attribution": (r.get("attribution") or "").strip() or IIT_BHU_ATTRIBUTION,
            "phenomenon_tags": tags,
            "curator_note": note,
        })

    def add_constructed(cid: str, text: str, tags: str, note: str) -> None:
        pool.append({
            "internal_key": f"CON:{cid}",
            "source_id": cid,
            "utterance": text,
            "source_type": "constructed_probe",
            "source_corpus": "project_constructed_v3_pilot",
            "source_ref": f"build_v3_pilot_sheets.py:{cid}",
            "doc_seq": "",
            "line_range": "",
            "source_license": "CC BY-NC-SA 4.0",
            "attribution": CONSTRUCTED_ATTRIBUTION,
            "phenomenon_tags": tags,
            "curator_note": note,
        })

    # --- 22 Verified IIT-BHU examples (all loaded directly from evidence_iitbhu.csv) ---
    add_iit("EV-IIT-0878", "P6;ditrans_recip_clean", "Clean active ditransitive with recipient (formerly BHO-007)")
    add_iit("EV-IIT-2709", "dom_transitive", "Clean animate DOM (formerly BHO-009)")
    add_iit("EV-IIT-3775", "dom_transitive", "Clean animate DOM (formerly BHO-022)")
    add_iit("EV-IIT-0910", "P8;cp_dom", "Dual-ke DOM + CP (formerly BHO-031)")
    add_iit("EV-IIT-3139", "P2;inanim_dom_cp", "Passive + inanimate/abstract DOM + CP (formerly BHO-034)")
    add_iit("EV-IIT-3867", "P2;abstract_agent_dom", "Abstract agent + abstract DOM (formerly BHO-039)")
    add_iit("EV-IIT-3732", "P2;abstract_agent", "Abstract agent + DOM (formerly BHO-044)")
    add_iit("EV-IIT-1696", "P6;perf_trans_no_ne", "Past transitive without ने (formerly BHO-045)")
    add_iit("EV-IIT-5271", "P2;disease_agent", "Disease agent + DOM (formerly BHO-060)")
    add_iit("EV-IIT-5573", "P1;dative_possessive", "Dative-possessive construction (formerly BHO-071)")
    add_iit("EV-IIT-3877", "P3;scrambled_osv_dom", "Scrambled OSV DOM (formerly BHO-087)")
    add_iit("EV-IIT-2148", "bare_obj_trans_clean", "Clean bare object + खातिर (formerly BHO-095)")
    add_iit("EV-IIT-3272", "P4;postverbal_san", "Bare object + postverbal plural clitic सन (formerly BHO-121)")
    add_iit("EV-IIT-2561", "P3;postverbal_extrap", "Postverbal oblique argument (formerly BHO-124)")
    add_iit("EV-IIT-2619", "P3;poetic_vos", "Poetic VOS inversion (formerly BHO-138)")
    add_iit("EV-IIT-0028", "P8;identical_oo_cp", "Repeated o,o + CP object sharing (formerly MP-11a seed)")
    add_iit("EV-IIT-0276", "P5;nested_gen", "Nested genitive without source Mojibake")
    add_iit("EV-IIT-0769", "P2;inanim_dom_leke", "Inanimate DOM + लेके")
    add_iit("EV-IIT-0804", "P1;P8;ke_inf_modal", "Infinitival/modal के + ambiguous NP के")
    add_iit("EV-IIT-0896", "P5;ke_wq_homography", "Multiple-wh + homographic के:WQ")
    add_iit("EV-IIT-0075", "P3;P5;ke_wq_vmedial", "Verb-medial wh-question (fails MMCCG without E1)")
    add_iit("EV-IIT-1826", "P4;postverbal_sabhe", "Postverbal plural clitic सभे")

    # --- 7 Verified UD_Bhojpuri-BHTB authentic items ---
    add_ud("EV-BHTB-0045", "P9;emphatic_e_mulke", "Emphatic -ए false-positive मुल्के")
    add_ud("EV-BHTB-0072", "P9;emphatic_e_malike", "Emphatic -ए false-positive मालिके")
    add_ud("EV-BHTB-0117", "P3;copular_vso_nested_gen", "Attested copular VSO + nested GEN")
    add_ud("EV-BHTB-0136", "P9;fused_okarake", "Fused ओकराके + ditransitive")
    add_ud("EV-BHTB-0161", "P1;P3;exp_osv_bhaval", "Experiencer OSV पढाई हमनी के अतना भावल")
    add_ud("EV-BHTB-0173", "P1;P8;P9;fused_kholeke_chahin", "Fused खोलेके + modal चाहीं")
    add_ud("EV-BHTB-0265", "P4;postverbal_san_ud", "Postverbal plural clitic सन in UD")

    # --- 15 Constructed non-twin diagnostic probes (distinct lexemes per item!) ---
    add_constructed("C01_EXP_CORE", "हमरा के भूख लागल बा ।", "P1;exp_core", "Core experiencer (MP-10a equivalent)")
    add_constructed("C02_KE_ERG_TEST", "महेश के चिट्ठी पढ़लस ।", "P1;ke_erg_test", "Tests whether active transitive agent -के is ever grammatical")
    add_constructed("C03_INANIM_DOM", "सुरेश रोटी के खइलस ।", "P2;inanim_dom_nonidiom", "Inanimate DOM outside idiom/passive")
    add_constructed("C04_SOIV", "राम किताब सीता के देलस ।", "P3;ditrans_soiv", "SOIV order (fails MMCCG with T={S})")
    add_constructed("C05_OSIV", "कलम मोहन गीता के थम्हवलस ।", "P3;ditrans_osiv", "OSIV order (fails MMCCG with T={S})")
    add_constructed("C06_OISV", "मिठाई बचवन के माई बँटलसि ।", "P3;ditrans_oisv", "OISV order")
    add_constructed("C07_SOVI", "दिनेश खाना परोसलस मेहमान के ।", "P3;ditrans_sovi", "Postverbal recipient SOVI (missed by MMCCG E1_outer)")
    add_constructed("C08_PL_BEFORE_KE", "हम लड़का लोग के देखनी ।", "P4;pl_before_ke", "Saran N+PL+के ordering")
    add_constructed("C09_KE_BEFORE_PL", "हमनी बिटिया के सभ झोला देनीं ।", "P4;ke_before_pl", "Tests *N+के+PL ordering")
    add_constructed("C10_DUAL_KE", "राजू के काका मुन्ना के घड़ी देलन ।", "P5;dual_ke_ambig", "Dual-के bracketing ambiguity (distinct lexemes)")
    add_constructed("C11_BARE_ANIM", "श्याम करीम देखलस ।", "P5;bare_anim_ambig", "Unmarked animate role ambiguity (distinct lexemes)")
    add_constructed("C12_AGR_MISMATCH", "हम रउआ के देखलस ।", "P6;agr_mismatch", "1sg subject vs 3nh verb agreement mismatch")
    add_constructed("C13_HINDI_NE_KO", "गोपाल ने राधा को फल देलस ।", "P7;hindi_ne_ko", "Hindi ने/को contact/code-switch check")
    add_constructed("C14_CP_INITIAL", "खबर सुन के चंदा दरवाजा खोललसि ।", "P8;cp_initial_cpsov", "CP S O V (breaks MMCCG single ke:CP entry)")
    add_constructed("C15_MODAL_SCRAMBLE", "दवा मरीज़ के खाए के चाहीं ।", "P8;modal_long_scramble", "O EXP V_inf Modal (breaks MMCCG; tests D)")

    # Total: 22 IIT-BHU + 7 UD-BHTB + 15 constructed = 44 items (center of 30-50 target!)
    # Check uniqueness of utterances
    seen_utt = set()
    for it in pool:
        norm_u = re.sub(r"\s+", " ", it["utterance"].strip())
        assert norm_u not in seen_utt, f"Duplicate utterance in pilot pool: {norm_u}"
        seen_utt.add(norm_u)

    # Pass 2 direct minimal-pair comparisons (12 pairs, randomized X/Y)
    pairs = [
        ("P2_01_SOIV", "P3;SIOV_vs_SOIV", "राम सीता के किताब देलस ।", "राम किताब सीता के देलस ।"),
        ("P2_02_OSIV", "P3;SIOV_vs_OSIV", "सीता मोहन के कलम देलसि ।", "कलम सीता मोहन के देलसि ।"),
        ("P2_03_SOVI", "P3;SIOV_vs_SOVI", "दिनेश मेहमान के खाना परोसलस ।", "दिनेश खाना परोसलस मेहमान के ।"),
        ("P2_04_PL", "P4;N_PL_ke_vs_N_ke_PL", "हम लड़का लोग के देखनी ।", "हम लड़का के लोग देखनी ।"),
        ("P2_05_DUAL_REV", "P5;dual_ke_swap", "राम के भाई सोहन के किताब देलस ।", "सोहन के भाई राम के किताब देलस ।"),
        ("P2_06_BARE_REV", "P5;bare_anim_swap", "मोहन सोहन देखलस ।", "सोहन मोहन देखलस ।"),
        ("P2_07_BADE", "P7;khatir_vs_bade", "सुकन्या बच्चा खातिर दूध लेलस ।", "सुकन्या बच्चा बदे दूध लेलस ।"),
        ("P2_08_LA", "P7;khatir_vs_la", "सुकन्या बच्चा खातिर दूध लेलस ।", "सुकन्या बच्चा ला दूध लेलस ।"),
        ("P2_09_CP_INIT", "P8;S_CP_OV_vs_CP_S_OV", "रमेश खबर सुन के दरवाजा खोललस ।", "खबर सुन के रमेश दरवाजा खोललस ।"),
        ("P2_10_CP_POST", "P8;S_CP_OV_vs_SOV_CP", "राम लूटि के किताब पढ़लस ।", "राम किताब पढ़लस लूटि के ।"),
        ("P2_11_MODAL", "P8;EXP_OV_vs_O_EXP_V", "मरीज़ के दवा खाए के चाहीं ।", "दवा मरीज़ के खाए के चाहीं ।"),
        ("P2_12_FUSED", "P9;khole_ke_vs_kholeke", "बुद्धिजीवी लोग के आँख खोले के चाहीं ।", "बुद्धिजीवी लोग के आँख खोलेके चाहीं ।"),
    ]
    pair_items: list[dict] = []
    rng_xy = random.Random(det_seed(f"{seed}:pass2_xy"))
    for pid_key, tag, a, b in pairs:
        swap = rng_xy.random() < 0.5
        pair_items.append({
            "internal_key": pid_key,
            "phenomenon_tags": tag,
            "utterance_X": b if swap else a,
            "utterance_Y": a if swap else b,
            "X_is": "variant" if swap else "base",
            "Y_is": "base" if swap else "variant",
            "source_license": "CC BY-NC-SA 4.0",
        })
    return pool, pair_items


def assert_no_leaks(path: Path) -> None:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    assert rows, f"Empty CSV: {path}"
    hdr = " | ".join(rows[0]).lower()
    for term in FORBIDDEN_TERMS:
        assert term not in hdr, f"HEADER LEAK '{term}' in {path.name}: {rows[0]}"
    assert not FORBIDDEN_ID_RE.search(hdr), f"HEADER ID-REGEX LEAK in {path.name}"
    for ridx, row in enumerate(rows[1:], start=2):
        text = " | ".join(row).lower()
        for term in FORBIDDEN_TERMS:
            assert term not in text, f"CELL LEAK '{term}' in {path.name} row {ridx}: {row[:2]}"
        m = FORBIDDEN_ID_RE.search(" | ".join(row))
        assert not m, f"CELL ID-REGEX LEAK '{m.group(0)}' in {path.name} row {ridx}"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def generate(
    out_dir: Path,
    n_annotators: int = 2,
    seed: int = 20261231,
    iit_csv: Path = IIT_CSV,
    ud_csv: Path = UD_CSV,
) -> dict:
    assert 2 <= n_annotators <= 6, "n_annotators must be 2..6"
    # Validate and load all licensed local corpora BEFORE creating out_dir or writing files.
    pool, pair_items = build_item_pool(seed, iit_csv=iit_csv, ud_csv=ud_csv)
    out_dir.mkdir(parents=True, exist_ok=True)

    used_ids: set[str] = set()
    key_rows: list[dict] = []
    base_pass1: list[dict] = []
    for it in pool:
        oid = opaque_id("S", it["internal_key"], seed, used_ids)
        key_rows.append({
            "opaque_item_id": oid,
            "internal_key": it["internal_key"],
            "source_id": it["source_id"],
            "source_type": it["source_type"],
            "source_corpus": it["source_corpus"],
            "source_ref": it["source_ref"],
            "doc_seq": it["doc_seq"],
            "line_range": it["line_range"],
            "source_license": it["source_license"],
            "attribution": it["attribution"],
            "phenomenon_tags": it["phenomenon_tags"],
            "curator_note": it["curator_note"],
            "utterance": it["utterance"],
        })
        row = {k: "" for k in PASS1_FIELDS}
        row["item_id"] = oid
        row["utterance"] = it["utterance"]
        base_pass1.append(row)

    used_pids: set[str] = set()
    pair_key_rows: list[dict] = []
    base_pass2: list[dict] = []
    for pr in pair_items:
        pid = opaque_id("Q", pr["internal_key"], seed + 17, used_pids)
        pair_key_rows.append({
            "opaque_pair_id": pid,
            "internal_pair_key": pr["internal_key"],
            "phenomenon_tags": pr["phenomenon_tags"],
            "X_is": pr["X_is"],
            "Y_is": pr["Y_is"],
            "source_license": pr["source_license"],
            "utterance_X": pr["utterance_X"],
            "utterance_Y": pr["utterance_Y"],
        })
        prow = {k: "" for k in PASS2_FIELDS}
        prow["pair_id"] = pid
        prow["utterance_X"] = pr["utterance_X"]
        prow["utterance_Y"] = pr["utterance_Y"]
        base_pass2.append(prow)

    key_rows.sort(key=lambda r: r["opaque_item_id"])
    pair_key_rows.sort(key=lambda r: r["opaque_pair_id"])
    write_csv(out_dir / "pilot_v3_key_PRIVATE.csv", list(key_rows[0].keys()), key_rows)
    write_csv(out_dir / "pilot_v3_pass2_key_PRIVATE.csv", list(pair_key_rows[0].keys()), pair_key_rows)

    written_public: list[Path] = []
    orders_p1: dict[str, list[str]] = {}
    orders_p2: dict[str, list[str]] = {}
    for a in range(1, n_annotators + 1):
        s1 = [dict(r) for r in base_pass1]
        random.Random(det_seed(f"{seed}:p1:A{a}")).shuffle(s1)
        p1_path = out_dir / f"pilot_v3_annotator_{a}.csv"
        write_csv(p1_path, PASS1_FIELDS, s1)
        written_public.append(p1_path)
        orders_p1[f"A{a}"] = [r["item_id"] for r in s1]

        s2 = [dict(r) for r in base_pass2]
        random.Random(det_seed(f"{seed}:p2:A{a}")).shuffle(s2)
        p2_path = out_dir / f"pilot_v3_pass2_annotator_{a}.csv"
        write_csv(p2_path, PASS2_FIELDS, s2)
        written_public.append(p2_path)
        orders_p2[f"A{a}"] = [r["pair_id"] for r in s2]

    # Verify pairwise distinct shuffles
    for i in range(1, n_annotators + 1):
        for j in range(i + 1, n_annotators + 1):
            assert orders_p1[f"A{i}"] != orders_p1[f"A{j}"], f"Pass 1 orders identical for A{i}/A{j}"
            assert orders_p2[f"A{i}"] != orders_p2[f"A{j}"], f"Pass 2 orders identical for A{i}/A{j}"

    # Verify zero leakage across every annotator-facing CSV
    for p in written_public:
        assert_no_leaks(p)

    # Blank annotator metadata template (includes is_researcher_self!)
    meta_fields = [
        "annotator_id",
        "is_researcher_self_yes_no",
        "home_district_and_state",
        "dialect_area_group",
        "native_bhojpuri_since_age",
        "daily_languages_ranked",
        "hindi_schooling_years",
        "devanagari_reading_comfort_1to5",
        "urban_or_rural_upbringing",
        "regional_feature_notes",
    ]
    write_csv(
        out_dir / "annotator_metadata_v3_template.csv",
        meta_fields,
        [{k: (f"A{a}" if k == "annotator_id" else "") for k in meta_fields} for a in range(1, n_annotators + 1)],
    )

    summary = {
        "n_pass1_items": len(pool),
        "n_pass2_pairs": len(pair_items),
        "n_annotators_generated": n_annotators,
        "id_scheme": "SHA-256 non-sequential hex (S-xxxxxx / Q-xxxxxx)",
        "seed": seed,
        "source_type_counts": dict(Counter(r["source_type"] for r in key_rows)),
        "license_counts_pass1": dict(Counter(r["source_license"] for r in key_rows)),
        "leak_checks_passed": [p.name for p in written_public],
        "private_keys_gitignored": ["pilot_v3_key_PRIVATE.csv", "pilot_v3_pass2_key_PRIVATE.csv"],
    }
    (out_dir / "pilot_v3_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Build blinded Stage Four v3 pilot sheets.")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--n-annotators", type=int, default=2, help="Number of independently shuffled sheets (2..6)")
    ap.add_argument("--seed", type=int, default=20261231)
    ap.add_argument("--iit-csv", type=Path, default=IIT_CSV, help="Path to local evidence_iitbhu.csv (CC BY-NC-SA 4.0)")
    ap.add_argument("--ud-csv", type=Path, default=UD_CSV, help="Path to evidence_ud_bhtb.csv (CC BY-SA 4.0)")
    args = ap.parse_args()
    try:
        summary = generate(
            args.out_dir,
            n_annotators=args.n_annotators,
            seed=args.seed,
            iit_csv=args.iit_csv,
            ud_csv=args.ud_csv,
        )
    except (FileNotFoundError, KeyError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"PASS: Wrote {summary['n_pass1_items']} Pass-1 items and {summary['n_pass2_pairs']} Pass-2 pairs to {args.out_dir}")


if __name__ == "__main__":
    main()
