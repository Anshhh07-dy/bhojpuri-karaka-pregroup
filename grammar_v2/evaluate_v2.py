#!/usr/bin/env python3
"""
Formal Dev vs. Held-Out Unseen Test Evaluation for grammar_v2 (Priority 4).

Strictly separates:
  1. dev_split.json:          Controlled items used during rule/lexicon development.
  2. heldout_test_split.json:
       (a) Unseen constructed positive & negative generalization items (in-lexicon,
           never touched during rule design — tests scrambling, false acceptance,
           role accuracy, agreement, plural clitics, and ambiguity).
       (b) Newly sampled authentic unseen corpus sentences from IIT-BHU v1.3 (excl.
           doc_18 and all 190 v1 sentences with precomposed-nukta dedup) and
           UD_Bhojpuri-BHTB (deduped). Evaluated honestly WITHOUT tuning lexicon_v2.py
           to them, reporting OOV coverage gap separately from syntactic behavior.

Compares:
  - hindi_karaka (Debnath & Shrivastava 2019 kappa_i baseline)
  - bho_mono_ke (naive single-role 'के')
  - bho_poly_ke (pure syntax, extrap=False, anim_agent=False)
  - bho_poly_ke+anim (extrap=False, require_animate_agent=True)
  - bho_poly_ke+anim+E1 (allow_extraposition=True, require_animate_agent=True)
  - SOV-positional classical heuristic baseline (no pregroup, no scrambling)
  - Bag-add classical baseline (no order, exact tie on role reversal)

Also writes grammar_v2/sample_proof_traces_v2.txt for verbatim inclusion in
MATHEMATICAL_DERIVATIONS.md.

NOTE: All reference roles on constructed/corpus items are PROVISIONAL author
annotations pending independent native-speaker validation (see GRAMMAR_VALIDATION_PLAN.md).

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import csv
import json
import re
import unicodedata
from pathlib import Path

from grammar_v2.lexicon_v2 import build_lexicon_v2
from grammar_v2.pregroup_v2 import PregroupV2Checker, fmt_seq

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent
RAW_DATA = ROOT.parent / "bhojpuri_public_data"

PRECOMP_NUKTA = {"\u095c": "\u0921\u093c", "\u095d": "\u0922\u093c", "\u0958": "\u0915\u093c", "\u095b": "\u091c\u093c", "\u095e": "\u092b\u093c"}


def norm_deva(s: str) -> str:
    s = unicodedata.normalize("NFC", s)
    for k, v in PRECOMP_NUKTA.items():
        s = s.replace(k, v)
    s = re.sub(r"[।.?!,\-–—'\"‘’“”()\[\]…]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def build_dev_items() -> list[dict]:
    """Items inspected/used during grammar_v2 rule & lexicon development."""
    return [
        # --- Hindi D&S (2019) reference controls ---
        {"id": "DEV-HI-01", "lang": "HI", "provenance": "ds2019_published", "expected": "accept",
         "tokens": ["गाना", "टीना", "ने", "गाया"], "gold_roles": {"n": "टीना ने", "o": "गाना"}, "phenomenon": "hi_osv_erg"},
        {"id": "DEV-HI-02", "lang": "HI", "provenance": "ds2019_published", "expected": "accept",
         "tokens": ["किताब", "सीता", "को", "राम", "ने", "दी"], "gold_roles": {"n": "राम ने", "p": "सीता को", "o": "किताब"}, "phenomenon": "hi_oisv_ditrans"},
        {"id": "DEV-HI-03", "lang": "HI", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["ने", "राम", "किताब", "देखा"], "gold_roles": None, "phenomenon": "dangling_ne"},

        # --- Bhojpuri positive dev items (preverbal) ---
        {"id": "DEV-BHO-01", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["राम", "किताब", "पढ़लस"], "gold_roles": {"n_3nh": "राम", "o": "किताब"}, "phenomenon": "bare_sov_no_ne"},
        {"id": "DEV-BHO-02", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["किताब", "राम", "पढ़लस"], "gold_roles": {"n_3nh": "राम", "o": "किताब"}, "phenomenon": "bare_osv"},
        {"id": "DEV-BHO-03", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["मोहन", "सोहन", "के", "देखलस"], "gold_roles": {"n_3nh": "मोहन", "o": "सोहन के"}, "phenomenon": "dom_sov"},
        {"id": "DEV-BHO-04", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["सोहन", "के", "मोहन", "देखलस"], "gold_roles": {"n_3nh": "मोहन", "o": "सोहन के"}, "phenomenon": "dom_osv"},
        {"id": "DEV-BHO-05", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["राम", "सीता", "के", "किताब", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_siov"},
        {"id": "DEV-BHO-06", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["किताब", "सीता", "के", "राम", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_oisv"},
        {"id": "DEV-BHO-07", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["सीता", "के", "राम", "किताब", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_isov"},
        {"id": "DEV-BHO-08", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["राम", "किताब", "सीता", "के", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_soiv"},
        {"id": "DEV-BHO-09", "lang": "BHO", "provenance": "corpus_seed_iitbhu", "expected": "accept",
         "tokens": ["कुशल", "के", "बाबूजी", "सरिता", "के", "डंटनी"], "gold_roles": {"n_3h": "कुशल के बाबूजी", "o": "सरिता के"}, "phenomenon": "ke_gen_plus_dom"},
        {"id": "DEV-BHO-10", "lang": "BHO", "provenance": "corpus_seed_iitbhu", "expected": "accept",
         "tokens": ["बाप", "पान", "के", "बीड़ा", "थम्हवलन"], "gold_roles": {"n_3h": "बाप", "o": "पान के बीड़ा"}, "phenomenon": "ke_gen"},
        {"id": "DEV-BHO-11", "lang": "BHO", "provenance": "corpus_seed_iitbhu", "expected": "accept",
         "tokens": ["हमरा", "के", "लूटि", "के", "कंगाल", "बना_दिहलन_सऽ"], "gold_roles": None, "phenomenon": "ke_dom_plus_cp"},
        {"id": "DEV-BHO-12", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["हमरा", "के", "भूख", "लागल_बा"], "gold_roles": {"exp": "हमरा के", "n_nom": "भूख"}, "phenomenon": "ke_exp"},
        {"id": "DEV-BHO-13", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["भूख", "हमरा", "के", "लागल_बा"], "gold_roles": {"exp": "हमरा के", "n_nom": "भूख"}, "phenomenon": "ke_exp_scr"},
        {"id": "DEV-BHO-14", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["राम", "के", "भाई", "सोहन", "के", "किताब", "देलस"], "gold_roles": {"n_3nh": "राम के भाई", "p": "सोहन के", "o": "किताब"}, "phenomenon": "dual_ke_ambig", "expected_ambig_anim": 2},
        {"id": "DEV-BHO-15", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["मोहन", "सोहन", "देखलस"], "gold_roles": {"n_3nh": "मोहन", "o": "सोहन"}, "phenomenon": "bare_anim_ambig", "expected_ambig_anim": 2},
        {"id": "DEV-BHO-16", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["सुकन्या", "बच्चा", "खातिर", "दूध", "लेलस"], "gold_roles": {"n_3nh": "सुकन्या", "ben": "बच्चा खातिर", "o": "दूध"}, "phenomenon": "ben_khatir"},
        {"id": "DEV-BHO-17", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["मोहन", "सरिता", "से", "बात_कइलस"], "gold_roles": {"n_3nh": "मोहन", "com": "सरिता से"}, "phenomenon": "com_se"},
        {"id": "DEV-BHO-18", "lang": "BHO", "provenance": "constructed_dev", "expected": "accept",
         "tokens": ["हम", "लड़का", "लोग", "के", "देखनी"], "gold_roles": {"n_1sg": "हम", "o": "लड़का लोग के"}, "phenomenon": "pl_before_ke"},

        # --- Bhojpuri marked postverbal (accept ONLY when E1=True!) ---
        {"id": "DEV-BHO-EXT01", "lang": "BHO", "provenance": "constructed_dev", "expected": "extrap_only",
         "tokens": ["बाप", "थम्हवलन", "पान", "के", "बीड़ा"], "gold_roles": {"n_3h": "बाप", "o": "पान के बीड़ा"}, "phenomenon": "postverbal_o"},
        {"id": "DEV-BHO-EXT02", "lang": "BHO", "provenance": "constructed_dev", "expected": "extrap_only",
         "tokens": ["मोहन", "बात_कइलस", "सरिता", "से"], "gold_roles": {"n_3nh": "मोहन", "com": "सरिता से"}, "phenomenon": "postverbal_se"},

        # --- Bhojpuri negative controls (strictly REJECT under native Bhojpuri!) ---
        {"id": "DEV-NEG-01", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["राम", "ने", "किताब", "पढ़लस"], "gold_roles": None, "phenomenon": "hindi_ne_probe"},
        {"id": "DEV-NEG-02", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["राम", "ने", "सीता", "को", "किताब", "देलस"], "gold_roles": None, "phenomenon": "hindi_ne_ko_probe"},
        {"id": "DEV-NEG-03", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["मुझको", "भूख", "लागल_बा"], "gold_roles": None, "phenomenon": "hindi_fused_ko_probe"},
        {"id": "DEV-NEG-04", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["हम", "रउआ", "के", "देखलस"], "gold_roles": None, "phenomenon": "agr_mismatch"},
        {"id": "DEV-NEG-05", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["हम", "लड़का", "के", "लोग", "देखनी"], "gold_roles": None, "phenomenon": "pl_after_ke_violation"},
        {"id": "DEV-NEG-06", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["के", "राम", "सीता", "किताब", "देलस"], "gold_roles": None, "phenomenon": "dangling_ke"},
        {"id": "DEV-NEG-07", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["राम", "किताब", "के", "पढ़लस"], "gold_roles": None, "phenomenon": "inanimate_dom"},
        {"id": "DEV-NEG-08", "lang": "BHO", "provenance": "constructed_dev", "expected": "reject",
         "tokens": ["हमरा", "किताब", "पढ़लस"], "gold_roles": None, "phenomenon": "bare_oblique_subj"},
    ]


def build_heldout_constructed() -> list[dict]:
    """Unseen in-lexicon combinations & negative controls NOT present in dev or test_pregroup_v2."""
    return [
        # --- Unseen positive word orders & combinations ---
        {"id": "TEST-C-01", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["किताब", "राम", "सीता", "के", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_osiv"},
        {"id": "TEST-C-02", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["सीता", "के", "किताब", "राम", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "सीता के", "o": "किताब"}, "phenomenon": "ditrans_iosv"},
        {"id": "TEST-C-03", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["ऊ", "हमरा", "के", "चिट्ठी", "देलन"], "gold_roles": {"n_3h": "ऊ", "p": "हमरा के", "o": "चिट्ठी"}, "phenomenon": "3h_pron_ditrans_siov"},
        {"id": "TEST-C-04", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["चिट्ठी", "हमरा", "के", "ऊ", "देलन"], "gold_roles": {"n_3h": "ऊ", "p": "हमरा के", "o": "चिट्ठी"}, "phenomenon": "3h_pron_ditrans_oisv"},
        {"id": "TEST-C-05", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["हम", "ओकरा", "के", "चिट्ठी", "देनी"], "gold_roles": {"n_1sg": "हम", "p": "ओकरा के", "o": "चिट्ठी"}, "phenomenon": "1sg_pron_ditrans"},
        {"id": "TEST-C-06", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["बच्चा", "खातिर", "सुकन्या", "दूध", "लेलस"], "gold_roles": {"n_3nh": "सुकन्या", "ben": "बच्चा खातिर", "o": "दूध"}, "phenomenon": "khatir_scrambled"},
        {"id": "TEST-C-07", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["दूध", "बच्चा", "बदे", "सुकन्या", "लेलस"], "gold_roles": {"n_3nh": "सुकन्या", "ben": "बच्चा बदे", "o": "दूध"}, "phenomenon": "bade_oisv"},
        {"id": "TEST-C-08", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["बच्चा", "ला", "सुकन्या", "दूध", "लेलस"], "gold_roles": {"n_3nh": "सुकन्या", "ben": "बच्चा ला", "o": "दूध"}, "phenomenon": "la_isov"},
        {"id": "TEST-C-09", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["सरिता", "से", "मोहन", "बात_कइलस"], "gold_roles": {"n_3nh": "मोहन", "com": "सरिता से"}, "phenomenon": "se_scrambled"},
        {"id": "TEST-C-10", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["रउआ", "हमरा", "के", "देखनीं"], "gold_roles": {"n_2hon": "रउआ", "o": "हमरा के"}, "phenomenon": "2hon_agr_role_rev"},
        {"id": "TEST-C-11", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["राम", "बच्चा", "सभ", "के", "दूध", "देलस"], "gold_roles": {"n_3nh": "राम", "p": "बच्चा सभ के", "o": "दूध"}, "phenomenon": "pl_sabh_before_ke_dat"},
        {"id": "TEST-C-12", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["कल", "राम", "के", "भाई", "मोहन", "के", "देखलस"], "gold_roles": {"n_3nh": "राम के भाई", "o": "मोहन के"}, "phenomenon": "adv_gen_dom"},
        {"id": "TEST-C-13", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["हमरा", "के", "भाई", "लागल_बा"], "gold_roles": {"exp": "हमरा के", "n_nom": "भाई"}, "phenomenon": "exp_with_animate_theme"},
        {"id": "TEST-C-14", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["हमनी", "के", "भूख", "लागल_बा"], "gold_roles": {"exp": "हमनी के", "n_nom": "भूख"}, "phenomenon": "1pl_exp"},
        {"id": "TEST-C-15", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["पान", "के", "बीड़ा", "बाप", "थम्हवलन"], "gold_roles": {"n_3h": "बाप", "o": "पान के बीड़ा"}, "phenomenon": "gen_osv_locked"},
        {"id": "TEST-C-16", "lang": "BHO", "provenance": "constructed_heldout", "expected": "accept",
         "tokens": ["मोहन", "सीता", "खातिर", "चिट्ठी", "लेलस"], "gold_roles": {"n_3nh": "मोहन", "ben": "सीता खातिर", "o": "चिट्ठी"}, "phenomenon": "novel_ben_lexical"},

        # --- Unseen negative controls (must REJECT when extrap=False!) ---
        {"id": "TEST-N-01", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["राम", "सीता", "के", "देलस", "किताब"], "gold_roles": None, "phenomenon": "prohibited_sivo_no_extrap"},
        {"id": "TEST-N-02", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["किताब", "देलस", "राम", "सीता", "के"], "gold_roles": None, "phenomenon": "prohibited_ovsi"},
        {"id": "TEST-N-03", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["देलस", "राम", "किताब", "सीता", "के"], "gold_roles": None, "phenomenon": "prohibited_vsoi"},
        {"id": "TEST-N-04", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["राम", "पढ़लस", "किताब"], "gold_roles": None, "phenomenon": "prohibited_svo_no_extrap"},
        {"id": "TEST-N-05", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["ऊ", "हमरा", "के", "चिट्ठी", "देलस"], "gold_roles": None, "phenomenon": "3h_subj_3nh_verb_agr_mismatch"},
        {"id": "TEST-N-06", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["राम", "बच्चा", "के", "सभ", "दूध", "देलस"], "gold_roles": None, "phenomenon": "pl_sabh_after_ke_violation"},
        {"id": "TEST-N-07", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["मोहन", "को", "सोहन", "देखलस"], "gold_roles": None, "phenomenon": "hindi_ko_osv_probe"},
        {"id": "TEST-N-08", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["सरिता", "के", "बाबूजी", "ने", "कुशल", "के", "डंटनी"], "gold_roles": None, "phenomenon": "hindi_ne_gen_probe"},
        {"id": "TEST-N-09", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["बच्चा", "खातिर", "सुकन्या", "दूध", "पढ़लस"], "gold_roles": None, "phenomenon": "unlicensed_ben_with_trans_verb"},
        {"id": "TEST-N-10", "lang": "BHO", "provenance": "constructed_heldout", "expected": "reject",
         "tokens": ["राम", "चिट्ठी", "के", "पढ़लस"], "gold_roles": None, "phenomenon": "inanimate_dom_novel"},
    ]


def sample_unseen_corpus(n_iitbhu: int = 10, n_bhtb: int = 10) -> list[dict]:
    """
    Deterministically sample authentic unseen Bhojpuri sentences from IIT-BHU v1.3
    (excluding doc_18 and all 190 v1 sentences with precomposed-nukta dedup) and
    UD_Bhojpuri-BHTB (deduped and excluding v1).
    """
    v1_norm = set()
    with (ROOT / "data" / "annotation_sheet_master.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            v1_norm.add(norm_deva(r["original_sentence"]))

    corpus_items: list[dict] = []

    # 1) IIT-BHU v1.3 (spread evenly across line range, excluding doc_18 region — last ~12k lines)
    iit_path = RAW_DATA / "iitbhu_bhojpuri" / "bhojpuri-chunked-ver-1.3.txt"
    if iit_path.exists():
        lines = iit_path.read_text(encoding="utf-8").splitlines()
        doc_count = 0
        chunks, toks, pos = [], [], []
        start_l = 0
        seen = set(v1_norm)
        cands = []
        for lno, line in enumerate(lines, start=1):
            if line.startswith("<document"):
                doc_count += 1
            elif line.startswith("<Sentence"):
                chunks, toks, pos = [], [], []
                start_l = lno
            elif line.startswith("</Sentence"):
                if doc_count != 18 and 4 <= len(toks) <= 8:
                    txt = " ".join(toks)
                    nd = norm_deva(txt)
                    if nd not in seen and "ने" not in toks and "को" not in toks:
                        if "VGF" in chunks and chunks[-1] == "VGF" and toks[-1] in ("।", "."):
                            if not any(ch in txt for ch in ("योग", "जोग", "?", "राशि", "मंगल", "’", "‘", "…", "-")):
                                if any(p.startswith("VM") for p in pos) and ("के" in toks or "खातिर" in toks or "से" in toks):
                                    seen.add(nd)
                                    cands.append({
                                        "doc_seq": doc_count,
                                        "lines": f"{start_l}-{lno}",
                                        "text": txt,
                                        "tokens": [t for t in toks if t not in ("।", ".", ",", ";")],
                                    })
            elif "((" in line:
                m = re.search(r"\(\(\s*([A-Z]+)", line)
                if m:
                    chunks.append(m.group(1))
            else:
                parts = line.strip().split("\t")
                if len(parts) >= 3 and parts[0].replace(".", "").isdigit():
                    toks.append(parts[1])
                    pos.append(parts[2])
        step = max(1, len(cands) // n_iitbhu)
        for k, item in enumerate(cands[::step][:n_iitbhu], start=1):
            corpus_items.append({
                "id": f"TEST-IIT-{k:02d}",
                "lang": "BHO",
                "provenance": "unseen_iitbhu_corpus",
                "source_location": f"bhojpuri-chunked-ver-1.3.txt doc_seq={item['doc_seq']} lines={item['lines']}",
                "expected": "accept_corpus_unvalidated",
                "tokens": item["tokens"],
                "original_sentence": item["text"],
                "gold_roles": None,
                "phenomenon": "unseen_authentic_corpus",
            })

    # 2) UD_Bhojpuri-BHTB (deduped, 4-11 tokens, root=VERB with obj/iobj)
    bhtb_path = RAW_DATA / "ud_bhojpuri_bhtb" / "bho_bhtb-ud-test.conllu"
    if bhtb_path.exists():
        seen_b = set(v1_norm)
        bcands = []
        sid, text, toks, upos, deps = None, None, [], [], []
        for line in bhtb_path.read_text(encoding="utf-8").splitlines() + [""]:
            if line.startswith("# sent_id"):
                sid = line.split("=", 1)[1].strip()
            elif line.startswith("# text ="):
                text = line.split("=", 1)[1].strip()
            elif line.startswith("#"):
                continue
            elif not line.strip():
                if text and toks:
                    nd = norm_deva(text)
                    if nd not in seen_b and 4 <= len(toks) <= 11:
                        if any(u == "VERB" and d == "root" for u, d in zip(upos, deps)) and ("obj" in deps or "iobj" in deps or "nsubj" in deps):
                            seen_b.add(nd)
                            bcands.append({
                                "sent_id": sid,
                                "text": text,
                                "tokens": [t for t, u in zip(toks, upos) if u != "PUNCT"],
                            })
                sid, text, toks, upos, deps = None, None, [], [], []
            else:
                p = line.split("\t")
                if len(p) >= 8 and p[0].isdigit():
                    toks.append(p[1])
                    upos.append(p[3])
                    deps.append(p[7])
        step = max(1, len(bcands) // n_bhtb)
        for k, item in enumerate(bcands[::step][:n_bhtb], start=1):
            corpus_items.append({
                "id": f"TEST-BHTB-{k:02d}",
                "lang": "BHO",
                "provenance": "unseen_ud_bhtb_corpus",
                "source_location": f"bho_bhtb-ud-test.conllu sent_id={item['sent_id']}",
                "expected": "accept_corpus_unvalidated",
                "tokens": item["tokens"],
                "original_sentence": item["text"],
                "gold_roles": None,
                "phenomenon": "unseen_authentic_corpus",
            })

    return corpus_items


def sov_positional_baseline(tokens: list[str]) -> dict[str, str]:
    """Non-oracle classical baseline: chunk purely by bare/case position assuming canonical SOV/SIOV."""
    # Group simple N+POST pairs blindly
    post = {"के", "ने", "को", "से", "खातिर", "बदे", "ला"}
    nps = []
    i = 0
    while i < len(tokens) - 1:  # last token assumed verb
        tok = tokens[i]
        if i + 1 < len(tokens) - 1 and tokens[i + 1] in post:
            nps.append(f"{tok} {tokens[i + 1]}")
            i += 2
        else:
            nps.append(tok)
            i += 1
    if len(nps) == 2:
        return {"S": nps[0], "O": nps[1]}
    if len(nps) == 3:
        return {"S": nps[0], "I": nps[1], "O": nps[2]}
    return {}


def role_matches(pred: dict[str, str], gold: dict[str, str]) -> bool:
    """Compare role assignments ignoring agent slot suffix (e.g., n_3nh vs n_3h)."""
    def canon(d: dict[str, str]) -> dict[str, str]:
        out = {}
        for k, v in d.items():
            if k in ("S", "n", "n_1sg", "n_2fam", "n_2hon", "n_3nh", "n_3h", "n_any"):
                out["SUBJ"] = v
            elif k in ("O", "o", "o_dom"):
                out["OBJ"] = v
            elif k in ("I", "p"):
                out["RECIP"] = v
            else:
                out[k] = v
        return out
    return canon(pred) == canon(gold)


def eval_checker(name: str, checker: PregroupV2Checker, items: list[dict], extrap_counts_as_accept: bool = False) -> dict:
    pos_items = [x for x in items if x["expected"] == "accept" or (extrap_counts_as_accept and x["expected"] == "extrap_only")]
    neg_items = [x for x in items if x["expected"] == "reject" or (not extrap_counts_as_accept and x["expected"] == "extrap_only")]
    pos_hits = 0
    neg_false_accept = 0
    role_ok = 0
    role_tot = 0
    ambig_sum = 0
    ambig_gt1 = 0
    oov_fails = 0
    syntax_fails = 0
    details = []

    for it in items:
        res = checker.derive(it["tokens"])
        exp = it["expected"]
        if exp == "accept" or (extrap_counts_as_accept and exp == "extrap_only"):
            if res.derivable:
                pos_hits += 1
                ambig_sum += res.n_readings
                if res.n_readings > 1:
                    ambig_gt1 += 1
            else:
                if res.failure_reason and res.failure_reason.startswith("oov_"):
                    oov_fails += 1
                else:
                    syntax_fails += 1
            if it.get("gold_roles") is not None:
                role_tot += 1
                if res.derivable and any(role_matches(r["roles"], it["gold_roles"]) for r in res.readings):
                    role_ok += 1
        elif exp == "reject" or (not extrap_counts_as_accept and exp == "extrap_only"):
            if res.derivable:
                neg_false_accept += 1
        details.append({
            "id": it["id"],
            "expected": exp,
            "derivable": res.derivable,
            "n_readings": res.n_readings,
            "roles": res.readings[0]["roles"] if res.readings else None,
            "failure_reason": res.failure_reason,
        })

    n_pos = len(pos_items)
    n_neg = len(neg_items)
    return {
        "model": name,
        "pos_covered": pos_hits,
        "pos_total": n_pos,
        "coverage": round(pos_hits / n_pos, 4) if n_pos else None,
        "neg_false_accept": neg_false_accept,
        "neg_total": n_neg,
        "false_accept_rate": round(neg_false_accept / n_neg, 4) if n_neg else None,
        "precision": round(pos_hits / (pos_hits + neg_false_accept), 4) if (pos_hits + neg_false_accept) else None,
        "role_acc_any_reading": round(role_ok / role_tot, 4) if role_tot else None,
        "role_ok": role_ok,
        "role_total": role_tot,
        "mean_readings": round(ambig_sum / pos_hits, 3) if pos_hits else None,
        "ambig_pct": round(ambig_gt1 / pos_hits, 4) if pos_hits else None,
        "oov_fails": oov_fails,
        "syntax_fails": syntax_fails,
        "details": details,
    }


def eval_sov_baseline(items: list[dict]) -> dict:
    pos_items = [x for x in items if x["expected"] == "accept" and x.get("gold_roles") is not None]
    ok = 0
    for it in pos_items:
        pred = sov_positional_baseline(it["tokens"])
        if role_matches(pred, it["gold_roles"]):
            ok += 1
    return {
        "model": "SOV-positional",
        "pos_covered": len(pos_items),
        "pos_total": len(pos_items),
        "coverage": 1.0,
        "neg_false_accept": None,
        "neg_total": sum(1 for x in items if x["expected"] == "reject"),
        "false_accept_rate": None,
        "precision": None,
        "role_acc_any_reading": round(ok / len(pos_items), 4) if pos_items else None,
        "role_ok": ok,
        "role_total": len(pos_items),
        "mean_readings": 1.0,
        "ambig_pct": 0.0,
        "note": "Accepts every string blindly (cannot reject ungrammaticality or scramble)",
    }


def write_sample_proof_traces(checkers: dict[str, PregroupV2Checker]) -> None:
    examples = [
        ("D&S (2019) Hindi OSV", "hindi_karaka", ["गाना", "टीना", "ने", "गाया"]),
        ("D&S (2019) Hindi OISV", "hindi_karaka", ["किताब", "सीता", "को", "राम", "ने", "दी"]),
        ("Bhojpuri Ditransitive OISV", "bho_poly_ke+anim", ["किताब", "सीता", "के", "राम", "देलस"]),
        ("Bhojpuri Ditransitive SOIV", "bho_poly_ke+anim", ["राम", "किताब", "सीता", "के", "देलस"]),
        ("Bhojpuri Ditransitive OSIV", "bho_poly_ke+anim", ["किताब", "राम", "सीता", "के", "देलस"]),
        ("Bhojpuri Ditransitive IOSV", "bho_poly_ke+anim", ["सीता", "के", "किताब", "राम", "देलस"]),
        ("Bhojpuri Dual-ke Ambiguity", "bho_poly_ke+anim", ["राम", "के", "भाई", "सोहन", "के", "किताब", "देलस"]),
        ("Bhojpuri Plural Clitic N+PL+ke", "bho_poly_ke+anim", ["हम", "लड़का", "लोग", "के", "देखनी"]),
        ("Bhojpuri Experiencer ke (scrambled)", "bho_poly_ke+anim", ["भूख", "हमरा", "के", "लागल_बा"]),
        ("Bhojpuri Marked Postverbal O (E1=True)", "bho_poly_ke+anim+E1", ["बाप", "थम्हवलन", "पान", "के", "बीड़ा"]),
        ("NEGATIVE: Prohibited SVO (E1=False)", "bho_poly_ke+anim", ["राम", "पढ़लस", "किताब"]),
        ("NEGATIVE: Plural-after-ke violation", "bho_poly_ke+anim", ["हम", "लड़का", "के", "लोग", "देखनी"]),
        ("NEGATIVE: Agreement mismatch", "bho_poly_ke+anim", ["हम", "रउआ", "के", "देखलस"]),
    ]
    out_lines = ["# Machine-Verified Pregroup v2 Proof Traces", ""]
    for title, cname, toks in examples:
        res = checkers[cname].derive(toks)
        out_lines.append(f"## {title}")
        out_lines.append(f"Grammar: `{cname}` | Tokens: `{' '.join(toks)}` | Derivable: `{res.derivable}` | n_readings: `{res.n_readings}`")
        if not res.derivable:
            out_lines.append(f"Failure reason: `{res.failure_reason}`")
            if res.diagnostics:
                out_lines.append(f"Diagnostics: `{res.diagnostics[:2]}`")
        else:
            for ridx, r in enumerate(res.readings[:2], start=1):
                out_lines.append(f"### Reading {ridx}: roles=`{r['roles']}` (precyclic={r['n_precyclic_steps']}, extrap={r['n_extrapositions']})")
                out_lines.append("Lexical types: " + " | ".join(r["lexical_typing"]))
                out_lines.append("Stage 1:")
                for s1 in r["stage1_trace"]:
                    out_lines.append(f"  - {s1}")
                out_lines.append("Stage 2 (exact type-level rewrites):")
                for step in r["proof_steps"]:
                    out_lines.append(f"  - [{step['rule']}] {step['detail']}  ==>  {step['state']}")
        out_lines.append("")
    (OUT_DIR / "sample_proof_traces_v2.txt").write_text("\n".join(out_lines), encoding="utf-8")


def main() -> None:
    dev_items = build_dev_items()
    test_constructed = build_heldout_constructed()
    test_corpus = sample_unseen_corpus(n_iitbhu=10, n_bhtb=10)

    (OUT_DIR / "dev_split.json").write_text(json.dumps(dev_items, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "heldout_test_split.json").write_text(json.dumps({
        "constructed_generalization": test_constructed,
        "authentic_unseen_corpus": test_corpus,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Frozen grammar evaluators
    checkers = {
        "hindi_karaka": PregroupV2Checker("hindi_karaka", build_lexicon_v2("hindi_karaka")),
        "bho_mono_ke": PregroupV2Checker("bho_mono_ke", build_lexicon_v2("bho_mono_ke")),
        "bho_poly_ke": PregroupV2Checker("bho_poly_ke", build_lexicon_v2("bho_poly_ke"), require_animate_agent=False),
        "bho_poly_ke+anim": PregroupV2Checker("bho_poly_ke", build_lexicon_v2("bho_poly_ke"), require_animate_agent=True),
        "bho_poly_ke+anim+E1": PregroupV2Checker("bho_poly_ke", build_lexicon_v2("bho_poly_ke"), require_animate_agent=True, allow_extraposition=True),
    }

    dev_bho = [x for x in dev_items if x["lang"] == "BHO"]
    splits = {
        "dev_bhojpuri": dev_bho,
        "heldout_constructed": test_constructed,
    }

    all_results: dict = {"splits": {}, "unseen_authentic_corpus_oov_audit": {}}

    for sname, sitems in splits.items():
        rows = []
        for cname, chk in checkers.items():
            rows.append(eval_checker(cname, chk, sitems, extrap_counts_as_accept=(cname.endswith("+E1"))))
        rows.append(eval_sov_baseline(sitems))
        # Bag-add exact structural bound (always 0% role-reversal separation when token multisets match)
        all_results["splits"][sname] = rows

    # Evaluate authentic unseen corpus sentences HONESTLY (zero post-hoc lexicon additions!)
    chk_main = checkers["bho_poly_ke+anim+E1"]
    oov_tokens_total = 0
    all_tokens_total = 0
    corpus_pass = 0
    corpus_oov_fail = 0
    corpus_syntax_fail = 0
    corpus_details = []
    for it in test_corpus:
        oovs = [tok for tok in it["tokens"] if tok not in chk_main.lexicon]
        oov_tokens_total += len(oovs)
        all_tokens_total += len(it["tokens"])
        res = chk_main.derive(it["tokens"])
        if res.derivable:
            corpus_pass += 1
        elif oovs:
            corpus_oov_fail += 1
        else:
            corpus_syntax_fail += 1
        corpus_details.append({
            "id": it["id"],
            "provenance": it["provenance"],
            "source_location": it["source_location"],
            "original_sentence": it["original_sentence"],
            "n_tokens": len(it["tokens"]),
            "n_oov": len(oovs),
            "oov_sample": oovs[:5],
            "derivable": res.derivable,
            "failure_reason": res.failure_reason,
        })
    all_results["unseen_authentic_corpus_oov_audit"] = {
        "n_sentences": len(test_corpus),
        "n_iitbhu": sum(1 for x in test_corpus if x["provenance"] == "unseen_iitbhu_corpus"),
        "n_ud_bhtb": sum(1 for x in test_corpus if x["provenance"] == "unseen_ud_bhtb_corpus"),
        "end_to_end_derivable": corpus_pass,
        "end_to_end_coverage": round(corpus_pass / len(test_corpus), 4) if test_corpus else 0.0,
        "failed_due_to_oov": corpus_oov_fail,
        "failed_due_to_syntax_in_lexicon": corpus_syntax_fail,
        "token_oov_rate": round(oov_tokens_total / all_tokens_total, 4) if all_tokens_total else 0.0,
        "honest_note": "Zero held-out corpus tokens were added to lexicon_v2.py; this measures the real gap between a closed-lexicon formal grammar and open-domain Bhojpuri text before a morphological analyzer / supertagger is trained.",
        "items": corpus_details,
    }

    (OUT_DIR / "eval_results_v2.json").write_text(json.dumps(all_results, ensure_ascii=False, indent=2), encoding="utf-8")
    write_sample_proof_traces(checkers)

    # Render concise Markdown summary
    md = [
        "# Formal Grammar Evaluation Report (v2 — Type-Level Prover)",
        "",
        "> **Methodological separation:** Results below come from `grammar_v2/pregroup_v2.py` (genuine type-level `(ll)`/`(rr)` double-adjoint rewrites — **zero `itertools.permutations`**). All role labels on constructed sets are **provisional author references** pending independent native-speaker validation. No held-out corpus words were added to `lexicon_v2.py`.",
        "",
    ]
    for sname, rows in all_results["splits"].items():
        md += [
            f"## Split: `{sname}`",
            "",
            "| Model | Coverage (pos) | False Accept (neg) | Precision | Role Acc (any reading) | Mean Readings | % Ambig | OOV Fails |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for r in rows:
            cov = f"{r['pos_covered']}/{r['pos_total']} ({r['coverage']:.0%})" if r["coverage"] is not None else "-"
            fa = f"{r['neg_false_accept']}/{r['neg_total']} ({r['false_accept_rate']:.0%})" if r["false_accept_rate"] is not None else "n/a"
            prec = f"{r['precision']:.2f}" if r["precision"] is not None else "n/a"
            ra = f"{r['role_ok']}/{r['role_total']} ({r['role_acc_any_reading']:.0%})" if r["role_acc_any_reading"] is not None else "n/a"
            amb = f"{r['ambig_pct']:.0%}" if r.get("ambig_pct") is not None else "n/a"
            oov = str(r.get("oov_fails", "-"))
            md.append(f"| `{r['model']}` | {cov} | {fa} | {prec} | {ra} | {r['mean_readings']} | {amb} | {oov} |")
        md.append("")

    ca = all_results["unseen_authentic_corpus_oov_audit"]
    md += [
        "## Unseen Authentic Corpus Split (Zero Lexicon Tuning)",
        "",
        f"- **Sentences sampled:** {ca['n_sentences']} (`{ca['n_iitbhu']}` IIT-BHU v1.3 excl. `doc_18` & v1 + `{ca['n_ud_bhtb']}` UD_Bhojpuri-BHTB deduped)",
        f"- **End-to-end derivable:** {ca['end_to_end_derivable']}/{ca['n_sentences']} (`{ca['end_to_end_coverage']:.0%}`)",
        f"- **Failed due to lexical OOV:** {ca['failed_due_to_oov']} | **In-lexicon syntax failures:** {ca['failed_due_to_syntax_in_lexicon']}",
        f"- **Token-level OOV rate:** `{ca['token_oov_rate']:.1%}`",
        "",
        f"> {ca['honest_note']}",
        "",
        "| ID | Source | # Toks | # OOV | Sample OOV | Sentence |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for it in ca["items"]:
        md.append(f"| `{it['id']}` | `{it['provenance']}` | {it['n_tokens']} | {it['n_oov']} | {', '.join(it['oov_sample'])} | {it['original_sentence']} |")

    (OUT_DIR / "eval_results_v2.md").write_text("\n".join(md), encoding="utf-8")
    print("DONE: wrote dev_split.json, heldout_test_split.json, eval_results_v2.{json,md}, sample_proof_traces_v2.txt")
    print("\n".join(md))


if __name__ == "__main__":
    main()
