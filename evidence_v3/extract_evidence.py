#!/usr/bin/env python3
"""
Stage Two Reproducible Bhojpuri Grammatical Evidence Pipeline (evidence_v3).

Extracts, normalizes, deduplicates, and cross-links grammatical evidence from
three locally staged public Bhojpuri corpora (read-only; never modifies v1/v2):
  1. UD_Bhojpuri-BHTB   (CC BY-SA 4.0)      -> evidence_v3/evidence_ud_bhtb.csv
  2. IIT-BHU v1.3       (CC BY-NC-SA 4.0)   -> evidence_v3/evidence_iitbhu.csv
  3. BHLTR parallel     (CC BY-NC-SA 4.0)   -> evidence_v3/evidence_bhltr.csv

Outputs are kept STRICTLY SEPARATE by source license (no CC BY-SA + CC BY-NC-SA mixing!).
Also outputs:
  - evidence_v3/cross_corpus_duplicates.json  (intra- & inter-corpus exact normalized overlaps)
  - evidence_v3/evidence_stats.json           (complete empirical counts)
  - evidence_v3/evidence_stats.md             (concise readable analysis tables + attested examples)

Open-ended classification policy:
  Does NOT force every occurrence of 'के' into the v2 5-label schema. Uses transparent
  surface/POS/dependency heuristics spanning 12+ candidate functions plus `unclassified_ambiguous`
  and labels every extracted row `epistemic_tier = attested_corpus_heuristic_tagged`.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT.parent / "bhojpuri_public_data"
OUT = Path(__file__).resolve().parent

PRECOMP_NUKTA = {
    "\u095c": "\u0921\u093c",  # ड़ -> ड़
    "\u095d": "\u0922\u093c",  # ढ़ -> ढ़
    "\u0958": "\u0915\u093c",  # क़ -> क़
    "\u095b": "\u091c\u093c",  # ज़ -> ज़
    "\u095e": "\u092b\u093c",  # फ़ -> फ़
    "\u0959": "\u0916\u093c",
    "\u095a": "\u0917\u093c",
}

TARGET_POSTS = [
    "के", "का", "क", "की", "से", "में", "पर", "प", "पै",
    "खातिर", "बदे", "ला", "ले", "तक", "तकले", "ओर", "लगे", "आगे", "सोझा", "सोंझा",
    "ने", "को",
]
TARGET_POST_SET = set(TARGET_POSTS)

PLURAL_CLITICS = {"लोग", "लोगन", "सभ", "सब", "सन", "सऽ", "लो", "स"}
RELATIONAL_HEADS = {"लगे", "आगे", "पीछे", "सोझा", "सोंझा", "बारे", "ओर", "ऊपर", "उप्पर", "नीचे", "अंदर", "भीतर", "बाहर", "खातिर", "बदे", "लागि", "साथ", "संग", "पास", "अलावे", "उपलक्ष्य", "अनुसार", "जरिए", "माध्यम", "बीच", "बाद", "पहिले", "चलते", "कारण", "तरह", "तरे"}
COPULA_TOKENS = {"बा", "बाड़े", "बाड़न", "बाड़ी", "बाड़ऽ", "बानी", "ह", "हऽ", "हवे", "हउंए", "हऊ", "हईं", "रहल", "रहलन", "रहले", "रहली", "रहे", "रहुवे", "नइखे", "नइखै", "नइखीं", "नाहीं"}
EXP_PREDS = {"लागे", "लागत", "लागलि", "लागल", "भावल", "मालूम", "चाहीं", "चाहति", "पड़त", "पड़ल", "परल", "पड़ी", "बुझाइल", "बुझाता", "होला", "विश्वास", "नीक", "पसंद", "याद", "इयाद", "अफसोस", "अपसोस", "डर", "भूख", "प्यास", "नींद", "दुख", "तकलीफ", "जरूरत", "सुझाव"}
OBL_PRONS = {"हमरा", "हमनी", "तोहरा", "राउर", "रउआ", "ओकरा", "उनकरा", "एकरा", "केकरा", "जेकरा", "सेकरा", "अपना", "हमनियो"}
HINDI_CUE_WORDS = {"ने", "को", "की", "है", "हैं", "था", "थी", "थे", "किया", "गया", "गई", "गए", "मेरा", "मेरे", "मेरी", "आपका", "उनका", "उसके", "अपने", "नहीं", "करना", "रहा", "रही", "रहे", "हुआ", "हुई", "हुए", "होता", "होती", "होते"}
DITRANS_VERBS = {"देलस", "देलन", "देनी", "दिहलन", "दिहले", "दिहली", "दिहल", "दिहलस", "दीं", "दी", "सुनवनी", "बतवले", "बतवलन", "कहलसि", "कहलन", "कहले", "देखावत", "दे"}
FUSED_KE_RE = re.compile(r".{2,}के$")
INF_STEM_RE = re.compile(r"(?:वे|ये|ला|ए)$")
PUNCT_SET = {"।", ".", ",", ";", ":", "?", "!", "“", "”", "‘", "’", "'", '"', "-", "–", "—", "(", ")", "[", "]"}

FIELDS = [
    "evidence_id",
    "original_sentence",
    "source_corpus",
    "source_ref",
    "source_license",
    "dialect_info",
    "morph_or_pos_tags",
    "candidate_verb",
    "candidate_arguments",
    "target_postpositions",
    "candidate_ke_functions",
    "fused_ke_tokens",
    "plural_ke_order",
    "word_order_pattern",
    "existing_annotation",
    "hindi_cue_flag",
    "confidence_status",
    "epistemic_tier",
    "english_parallel",
]


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFC", s)
    for k, v in PRECOMP_NUKTA.items():
        s = s.replace(k, v)
    s = re.sub(r"[।.?!,\-–—'\"‘’“”()\[\]…]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def detect_plural_ke_order(tokens: list[str]) -> str:
    hits = []
    for i in range(len(tokens) - 1):
        if tokens[i] in PLURAL_CLITICS and tokens[i + 1] in ("के", "का", "क"):
            hits.append("PL_before_ke")
        elif tokens[i] in ("के", "का", "क") and tokens[i + 1] in PLURAL_CLITICS:
            hits.append("ke_before_PL")
    return ";".join(sorted(set(hits))) if hits else "none"


def classify_ke_occurrences(
    tokens: list[str],
    pos_tags: list[str] | None,
    verb_tok: str,
    ud_deprels: list[str] | None = None,
    ud_heads: list[int] | None = None,
    eng_gloss: str = "",
) -> tuple[list[str], list[str], str]:
    """
    Open-ended, non-forced heuristic classification of every 'के' (and fused '*के') occurrence.
    Returns (candidate_ke_functions, fused_ke_tokens, confidence_status).
    """
    funcs: list[str] = []
    fused: list[str] = []
    n = len(tokens)
    content_verb_area = verb_tok.split() if verb_tok else []

    for i, tok in enumerate(tokens):
        if tok != "के":
            if FUSED_KE_RE.match(tok) and tok not in ("नइखे", "बाके", "जाके", "लेके", "देके", "होके", "करके", "बनके", "उठके", "आके"):
                fused.append(tok)
                funcs.append("fused_ke_orthography")
            elif tok in ("जाके", "लेके", "देके", "होके", "करके", "बनके", "उठके", "आके", "खोलेके"):
                fused.append(tok)
                if tok == "खोलेके":
                    funcs.append("infinitival_modal_or_purpose")
                else:
                    funcs.append("conjunctive_participle_cp")
            continue

        prev_tok = tokens[i - 1] if i > 0 else ""
        next_tok = tokens[i + 1] if i + 1 < n else ""
        prev_pos = pos_tags[i - 1] if pos_tags and i > 0 else ""
        next_pos = pos_tags[i + 1] if pos_tags and i + 1 < n else ""
        prev_dep = ""
        if ud_deprels and ud_heads and i < len(ud_heads):
            hd = ud_heads[i] - 1
            if 0 <= hd < len(ud_deprels):
                prev_dep = ud_deprels[hd]

        # 1) Conjunctive participle: V_stem + के (e.g., लूटि के, मारि के, भेज के, बनठन के)
        if prev_pos.startswith(("VM", "VERB")) or prev_tok in ("लूटि", "मारि", "भेज", "दउरि", "उठ", "बनठन", "बेंचि", "ले", "दे", "हो", "कर", "जा", "आ", "बइठ", "छोड़ि", "छोड़ि", "पढ़", "लिख", "बनि", "बना", "तड़पा", "घींच", "घांच"):
            if prev_tok.endswith(("वे", "ये")) or (next_tok in ("चाहीं", "परल", "पड़ी", "पड़त", "बा", "रहे", "रहल", "लागल", "खातिर")):
                funcs.append("infinitival_modal_or_purpose")
            else:
                funcs.append("conjunctive_participle_cp")
            continue

        # 2) Infinitival / modal / obligative complement: V-वे / V-ए + के (+ चाहीं/पड़/होखे/खातिर)
        if prev_tok.endswith(("वे", "ये")) or (prev_tok.endswith("े") and next_tok in ("चाहीं", "चाहति", "परल", "पड़ी", "पड़त", "बा", "ह", "रहल", "खातिर", "बदे")):
            funcs.append("infinitival_modal_or_purpose")
            continue

        # 3) Relational postposition complement: NP + के + (लगे/आगे/बारे/ओर/अलावे/...)
        if next_tok in RELATIONAL_HEADS:
            funcs.append("relational_pp_complement")
            continue

        # 4) Copular origin / class / age predicate: NP + के + copula (मेरठ के हउंए, साल के रहलन)
        if next_tok in COPULA_TOKENS:
            # Check if oblique pronoun earlier + noun -> could be experiencer or dative-possessive
            if prev_tok in OBL_PRONS:
                funcs.append("dative_experiencer_or_poss")
            else:
                funcs.append("copular_pred_or_origin")
            continue

        # 5) Experiencer / modal subject / dative-possessive
        if any(w in tokens for w in EXP_PREDS) and (prev_tok in OBL_PRONS or prev_dep == "nsubj" or prev_tok in PLURAL_CLITICS):
            if any(w in tokens for w in ("बेटी", "पतोह", "लइका", "भाई", "बेटा", "घर")):
                funcs.append("dative_possessive")
            else:
                funcs.append("dative_experiencer_subj_or_modal")
            continue

        # 6) Explicit UD dependency signal when available
        if prev_dep == "iobj":
            funcs.append("ditrans_or_recipient")
            continue
        if prev_dep == "obj":
            funcs.append("dom_or_obj_candidate")
            continue
        if prev_dep == "nmod":
            funcs.append("adnominal_gen_or_rel")
            continue
        if prev_dep == "nsubj":
            funcs.append("ke_marked_nsubj_audit")
            continue

        # 7) Ditransitive recipient candidate
        if any(v in DITRANS_VERBS for v in content_verb_area) and (prev_tok in OBL_PRONS or next_pos.startswith(("NN", "JJ", "QT", "DET"))):
            funcs.append("ditrans_or_recipient_or_gen_ambig")
            continue

        # 8) Immediately before main finite verb (non-copular) -> DOM / object candidate
        if next_pos.startswith(("VM", "VERB")) or (i + 1 < n and next_tok in content_verb_area):
            funcs.append("dom_or_obj_candidate")
            continue

        # 9) Adnominal genitive candidate (N + के + N)
        if next_pos.startswith(("NN", "NNP", "NOUN", "PROPN")) or (prev_tok and next_tok and next_tok not in PUNCT_SET):
            funcs.append("adnominal_gen_or_rel")
            continue

        funcs.append("unclassified_ambiguous")

    # Also detect Hindi interrogative 'का' trap if English says "what"
    if "का" in tokens and eng_gloss and re.search(r"\bwhat\b", eng_gloss, re.I):
        funcs.append("ka_interrogative_what_note")

    uniq = sorted(set(funcs))
    if not uniq:
        conf = "na_no_ke"
    elif "unclassified_ambiguous" in uniq or "ditrans_or_recipient_or_gen_ambig" in uniq or "dative_experiencer_or_poss" in uniq:
        conf = "low_ambiguous"
    elif len(uniq) > 1:
        conf = "med_multifunctional"
    else:
        conf = "med_heuristic"
    return uniq, sorted(set(fused)), conf


def detect_word_order(tokens: list[str], verb_idx: int | None, ud_roles: list[tuple[int, str]] | None = None) -> str:
    if ud_roles and verb_idx is not None:
        seq = [(idx, role) for idx, role in ud_roles if role in ("nsubj", "obj", "iobj")]
        seq.append((verb_idx, "V"))
        seq.sort(key=lambda x: x[0])
        mp = {"nsubj": "S", "obj": "O", "iobj": "I", "V": "V"}
        pat = "".join(mp[r] for _, r in seq)
        return pat if pat else "unclear"
    if verb_idx is None:
        return "verbless_or_unclear"
    # Exclude trailing punctuation & common vocatives/clitics from postverbal test
    tail = [t for t in tokens[verb_idx + 1:] if t not in PUNCT_SET and t not in PLURAL_CLITICS]
    if not tail:
        return "V_final_or_SOV_cand"
    return f"postverbal({len(tail)}_toks)"


def check_hindi_cue(tokens: list[str]) -> str:
    hits = sorted({t for t in tokens if t in HINDI_CUE_WORDS})
    return ";".join(hits) if hits else "none"


def extract_ud_bhtb() -> tuple[list[dict], dict[str, list[str]]]:
    path = RAW / "ud_bhojpuri_bhtb" / "bho_bhtb-ud-test.conllu"
    rows: list[dict] = []
    norm_index: dict[str, list[str]] = defaultdict(list)
    seen: set[str] = set()
    cur_id, cur_txt, toks = None, None, []

    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("# sent_id"):
            cur_id = line.split("=", 1)[1].strip()
        elif line.startswith("# text ="):
            cur_txt = line.split("=", 1)[1].strip()
        elif line.startswith("#"):
            continue
        elif not line.strip():
            if cur_txt and toks:
                nt = norm_text(cur_txt)
                norm_index[nt].append(f"BHTB:{cur_id}")
                if nt not in seen:
                    seen.add(nt)
                    words = [p[1] for p in toks]
                    upos = [p[3] for p in toks]
                    feats = [p[5] for p in toks]
                    heads = [int(p[6]) if p[6].isdigit() else 0 for p in toks]
                    deps = [p[7] for p in toks]
                    # Root verb
                    root_idx = next((idx for idx, d in enumerate(deps) if d == "root"), None)
                    verb_tok = words[root_idx] if root_idx is not None else ""
                    ud_args = [(idx, d) for idx, d in enumerate(deps) if d in ("nsubj", "obj", "iobj", "obl")]
                    arg_str = "; ".join(f"{d}:{words[idx]}" for idx, d in ud_args)
                    tposts = sorted({w for w in words if w in TARGET_POST_SET})
                    ke_funcs, fused, conf = classify_ke_occurrences(words, upos, verb_tok, deps, heads)
                    wo = detect_word_order(words, root_idx, [(idx, d) for idx, d in ud_args])
                    eid = f"EV-BHTB-{len(rows) + 1:04d}"
                    existing = "; ".join(f"{w}/{u}/{d}" for w, u, d in zip(words, upos, deps))
                    erg_note = " | Case=Erg_present" if any("Case=Erg" in f for f in feats) else ""
                    rows.append({
                        "evidence_id": eid,
                        "original_sentence": cur_txt,
                        "source_corpus": "UD_Bhojpuri-BHTB",
                        "source_ref": f"bho_bhtb-ud-test.conllu sent_id={cur_id}",
                        "source_license": "CC BY-SA 4.0",
                        "dialect_info": "unspecified_in_source",
                        "morph_or_pos_tags": " ".join(f"{w}:{u}" for w, u in zip(words, upos)),
                        "candidate_verb": verb_tok,
                        "candidate_arguments": arg_str,
                        "target_postpositions": ";".join(tposts),
                        "candidate_ke_functions": ";".join(ke_funcs),
                        "fused_ke_tokens": ";".join(fused),
                        "plural_ke_order": detect_plural_ke_order(words),
                        "word_order_pattern": wo,
                        "existing_annotation": f"UD_tree:{existing[:220]}{erg_note}",
                        "hindi_cue_flag": check_hindi_cue(words),
                        "confidence_status": conf,
                        "epistemic_tier": "attested_corpus_heuristic_tagged",
                        "english_parallel": "",
                    })
            cur_id, cur_txt, toks = None, None, []
        else:
            ps = line.split("\t")
            if len(ps) >= 8 and ps[0].isdigit():
                toks.append(ps)
    return rows, norm_index


def extract_iitbhu() -> tuple[list[dict], dict[str, list[str]]]:
    path = RAW / "iitbhu_bhojpuri" / "bhojpuri-chunked-ver-1.3.txt"
    rows: list[dict] = []
    norm_index: dict[str, list[str]] = defaultdict(list)
    seen: set[str] = set()
    doc_seq = 0
    start_l = 0
    chunks: list[tuple[str, list[str]]] = []
    cur_cname = None
    cur_ctoks: list[str] = []
    words: list[str] = []
    pos_tags: list[str] = []

    for lno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.startswith("<document"):
            doc_seq += 1
        elif line.startswith("<Sentence"):
            start_l = lno
            chunks, words, pos_tags = [], [], []
            cur_cname, cur_ctoks = None, []
        elif line.startswith("</Sentence"):
            if words:
                txt = " ".join(words)
                nt = norm_text(txt)
                norm_index[nt].append(f"IITBHU:doc_seq={doc_seq}:L{start_l}-{lno}")
                # Exclude verbatim duplicates (including all 489 doc_18 dupes!)
                if nt not in seen and doc_seq != 18:
                    seen.add(nt)
                    tposts = sorted({w for w in words if w in TARGET_POST_SET})
                    ke_funcs, fused, conf = classify_ke_occurrences(words, pos_tags, "")
                    pl_ord = detect_plural_ke_order(words)
                    # Keep every sentence containing a target postposition, fused -ke, plural+ke, or >=2 NP chunks
                    np_chunks = [toks for cn, toks in chunks if cn == "NP"]
                    if tposts or fused or pl_ord != "none" or len(np_chunks) >= 2:
                        vgf_idx = next((idx for idx, p in enumerate(pos_tags) if p.startswith("VM")), None)
                        vgfs = [" ".join(toks) for cn, toks in chunks if cn == "VGF"]
                        verb_tok = vgfs[-1] if vgfs else (words[vgf_idx] if vgf_idx is not None else "")
                        # Re-run ke classifier with verb_tok
                        ke_funcs, fused, conf = classify_ke_occurrences(words, pos_tags, verb_tok)
                        wo = detect_word_order(words, max((i for i, p in enumerate(pos_tags) if p.startswith(("VM", "VAUX"))), default=None))
                        eid = f"EV-IIT-{len(rows) + 1:04d}"
                        chunk_seq = " ".join(cn for cn, _ in chunks)
                        rows.append({
                            "evidence_id": eid,
                            "original_sentence": txt,
                            "source_corpus": "IIT-BHU v1.3 (Project Varanasi)",
                            "source_ref": f"bhojpuri-chunked-ver-1.3.txt doc_seq={doc_seq} lines={start_l}-{lno}",
                            "source_license": "CC BY-NC-SA 4.0",
                            "dialect_info": "unspecified_in_source",
                            "morph_or_pos_tags": " ".join(f"{w}:{p}" for w, p in zip(words, pos_tags))[:300],
                            "candidate_verb": verb_tok,
                            "candidate_arguments": "; ".join(" ".join(t) for t in np_chunks)[:220],
                            "target_postpositions": ";".join(tposts),
                            "candidate_ke_functions": ";".join(ke_funcs),
                            "fused_ke_tokens": ";".join(fused),
                            "plural_ke_order": pl_ord,
                            "word_order_pattern": wo,
                            "existing_annotation": f"SSF_chunks:{chunk_seq}",
                            "hindi_cue_flag": check_hindi_cue(words),
                            "confidence_status": conf,
                            "epistemic_tier": "attested_corpus_heuristic_tagged",
                            "english_parallel": "",
                        })
        elif "((" in line:
            m = re.search(r"\(\(\s*([A-Z]+)", line)
            cur_cname = m.group(1) if m else "UNK"
            cur_ctoks = []
        elif "))" in line:
            if cur_cname is not None:
                chunks.append((cur_cname, cur_ctoks))
            cur_cname, cur_ctoks = None, []
        else:
            ps = line.strip().split("\t")
            if len(ps) >= 3 and ps[0].replace(".", "").isdigit():
                words.append(ps[1])
                pos_tags.append(ps[2])
                if cur_cname is not None:
                    cur_ctoks.append(ps[1])
    return rows, norm_index


def extract_bhltr() -> tuple[list[dict], dict[str, list[str]]]:
    pairs_files = [
        ("training", RAW / "bhltr_parallel" / "eng--bho.training.bho", RAW / "bhltr_parallel" / "eng--bho.training.eng"),
        ("development", RAW / "bhltr_parallel" / "eng--bho.development.bho", RAW / "bhltr_parallel" / "eng--bho.development.eng"),
        ("test", RAW / "bhltr_parallel" / "eng--bho.test.bho2eng.bho", RAW / "bhltr_parallel" / "eng--bho.test.eng2bho.eng"),
    ]
    rows: list[dict] = []
    norm_index: dict[str, list[str]] = defaultdict(list)
    seen: set[str] = set()

    for split_name, bho_p, eng_p in pairs_files:
        if not bho_p.exists() or not eng_p.exists():
            continue
        blines = bho_p.read_text(encoding="utf-8", errors="replace").splitlines()
        elines = eng_p.read_text(encoding="utf-8", errors="replace").splitlines()
        for lno, (btxt, etxt) in enumerate(zip(blines, elines), start=1):
            btxt = btxt.strip()
            etxt = etxt.strip()
            if not btxt:
                continue
            nt = norm_text(btxt)
            norm_index[nt].append(f"BHLTR:{split_name}:L{lno}")
            if nt in seen:
                continue
            seen.add(nt)
            words = btxt.split()
            tposts = sorted({w for w in words if w in TARGET_POST_SET})
            ke_funcs, fused, conf = classify_ke_occurrences(words, None, "", eng_gloss=etxt)
            pl_ord = detect_plural_ke_order(words)
            if tposts or fused or pl_ord != "none":
                eid = f"EV-BHLTR-{len(rows) + 1:05d}"
                rows.append({
                    "evidence_id": eid,
                    "original_sentence": btxt,
                    "source_corpus": f"BHLTR ({split_name})",
                    "source_ref": f"{bho_p.name} line={lno}",
                    "source_license": "CC BY-NC-SA 4.0",
                    "dialect_info": "unspecified_in_source",
                    "morph_or_pos_tags": "",
                    "candidate_verb": "",
                    "candidate_arguments": "",
                    "target_postpositions": ";".join(tposts),
                    "candidate_ke_functions": ";".join(ke_funcs),
                    "fused_ke_tokens": ";".join(fused),
                    "plural_ke_order": pl_ord,
                    "word_order_pattern": "unparsed_parallel",
                    "existing_annotation": "parallel_eng_alignment",
                    "hindi_cue_flag": check_hindi_cue(words),
                    "confidence_status": conf,
                    "epistemic_tier": "attested_corpus_heuristic_tagged",
                    "english_parallel": etxt[:240],
                })
    return rows, norm_index


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def summarize_corpus(rows: list[dict]) -> dict:
    post_counts = Counter()
    ke_func_counts = Counter()
    pl_ord_counts = Counter()
    wo_counts = Counter()
    conf_counts = Counter()
    hindi_flagged = 0
    fused_examples = Counter()
    for r in rows:
        for p in r["target_postpositions"].split(";"):
            if p:
                post_counts[p] += 1
        for kf in r["candidate_ke_functions"].split(";"):
            if kf:
                ke_func_counts[kf] += 1
        for po in r["plural_ke_order"].split(";"):
            if po and po != "none":
                pl_ord_counts[po] += 1
        wo_counts[r["word_order_pattern"]] += 1
        conf_counts[r["confidence_status"]] += 1
        if r["hindi_cue_flag"] != "none":
            hindi_flagged += 1
        for ft in r["fused_ke_tokens"].split(";"):
            if ft:
                fused_examples[ft] += 1
    return {
        "n_unique_extracted": len(rows),
        "hindi_cue_flagged": hindi_flagged,
        "hindi_cue_pct": round(100.0 * hindi_flagged / len(rows), 2) if rows else 0.0,
        "postposition_sentence_counts": dict(post_counts.most_common()),
        "candidate_ke_function_counts": dict(ke_func_counts.most_common()),
        "plural_ke_order_counts": dict(pl_ord_counts.most_common()),
        "top_word_orders": dict(wo_counts.most_common(12)),
        "confidence_counts": dict(conf_counts.most_common()),
        "top_fused_ke_tokens": dict(fused_examples.most_common(15)),
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    bhtb_rows, bhtb_idx = extract_ud_bhtb()
    iit_rows, iit_idx = extract_iitbhu()
    bhltr_rows, bhltr_idx = extract_bhltr()

    write_csv(OUT / "evidence_ud_bhtb.csv", bhtb_rows)
    write_csv(OUT / "evidence_iitbhu.csv", iit_rows)
    write_csv(OUT / "evidence_bhltr.csv", bhltr_rows)

    # Cross-corpus and intra-corpus duplicate audit
    all_keys = set(bhtb_idx) | set(iit_idx) | set(bhltr_idx)
    cross_dups = []
    for k in sorted(all_keys):
        if not k:
            continue
        present = []
        if k in bhtb_idx:
            present.append("BHTB")
        if k in iit_idx:
            present.append("IITBHU")
        if k in bhltr_idx:
            present.append("BHLTR")
        if len(present) >= 2:
            cross_dups.append({
                "normalized_text": k,
                "corpora": present,
                "bhtb_refs": bhtb_idx.get(k, [])[:3],
                "iitbhu_refs": iit_idx.get(k, [])[:3],
                "bhltr_refs": bhltr_idx.get(k, [])[:3],
            })

    intra_summary = {
        "bhtb_total_sents": sum(len(v) for v in bhtb_idx.values()),
        "bhtb_unique_sents": len(bhtb_idx),
        "bhtb_dup_groups": sum(1 for v in bhtb_idx.values() if len(v) > 1),
        "iitbhu_total_sents": sum(len(v) for v in iit_idx.values()),
        "iitbhu_unique_sents": len(iit_idx),
        "iitbhu_dup_groups": sum(1 for v in iit_idx.values() if len(v) > 1),
        "bhltr_total_sents": sum(len(v) for v in bhltr_idx.values()),
        "bhltr_unique_sents": len(bhltr_idx),
        "bhltr_dup_groups": sum(1 for v in bhltr_idx.values() if len(v) > 1),
        "cross_corpus_overlap_count": len(cross_dups),
        "cross_corpus_pair_counts": dict(Counter("+".join(x["corpora"]) for x in cross_dups)),
    }
    (OUT / "cross_corpus_duplicates.json").write_text(json.dumps({
        "summary": intra_summary,
        "overlaps_sample_top100": cross_dups[:100],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Collect curated attested examples per novel 'के' function from IIT-BHU + BHTB (cleanest, short)
    examples_by_func: dict[str, list[dict]] = defaultdict(list)
    for src_rows in (bhtb_rows, iit_rows):
        for r in src_rows:
            if r["hindi_cue_flag"] != "none":
                continue
            if len(r["original_sentence"].split()) > 12:
                continue
            for fn in r["candidate_ke_functions"].split(";"):
                if fn and len(examples_by_func[fn]) < 4:
                    examples_by_func[fn].append({
                        "id": r["evidence_id"],
                        "source": r["source_corpus"],
                        "ref": r["source_ref"],
                        "license": r["source_license"],
                        "sentence": r["original_sentence"],
                    })

    stats = {
        "duplicate_audit": intra_summary,
        "corpora": {
            "UD_Bhojpuri-BHTB": summarize_corpus(bhtb_rows),
            "IIT-BHU_v1.3": summarize_corpus(iit_rows),
            "BHLTR_parallel": summarize_corpus(bhltr_rows),
        },
        "attested_examples_by_ke_function": dict(examples_by_func),
    }
    (OUT / "evidence_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render concise Markdown summary
    md = [
        "# Stage Two Evidence Extraction Summary (`evidence_v3`)",
        "",
        "> **License separation:** Raw evidence CSVs are stored separately per license (`evidence_ud_bhtb.csv` = `CC BY-SA 4.0`; `evidence_iitbhu.csv` and `evidence_bhltr.csv` = `CC BY-NC-SA 4.0`). All tags carry `epistemic_tier = attested_corpus_heuristic_tagged`.",
        "",
        "## 1. Deduplication & Cross-Corpus Overlap",
        "",
        f"- **UD_Bhojpuri-BHTB:** `{intra_summary['bhtb_total_sents']}` total → `{intra_summary['bhtb_unique_sents']}` unique (`{intra_summary['bhtb_dup_groups']}` duplicate groups)",
        f"- **IIT-BHU v1.3:** `{intra_summary['iitbhu_total_sents']}` total → `{intra_summary['iitbhu_unique_sents']}` unique (`{intra_summary['iitbhu_dup_groups']}` duplicate groups; `doc_seq=18` excluded)",
        f"- **BHLTR parallel:** `{intra_summary['bhltr_total_sents']}` total → `{intra_summary['bhltr_unique_sents']}` unique (`{intra_summary['bhltr_dup_groups']}` duplicate groups)",
        f"- **Cross-corpus exact normalized overlaps:** **`{intra_summary['cross_corpus_overlap_count']}`** (`{intra_summary['cross_corpus_pair_counts']}`)",
        "",
        "## 2. Postposition Sentence Counts (Unique Extracted Rows)",
        "",
        "| Postposition | BHTB (`n=" + str(len(bhtb_rows)) + "`) | IIT-BHU (`n=" + str(len(iit_rows)) + "`) | BHLTR (`n=" + str(len(bhltr_rows)) + "`) |",
        "| --- | ---: | ---: | ---: |",
    ]
    bc = stats["corpora"]["UD_Bhojpuri-BHTB"]["postposition_sentence_counts"]
    ic = stats["corpora"]["IIT-BHU_v1.3"]["postposition_sentence_counts"]
    lc = stats["corpora"]["BHLTR_parallel"]["postposition_sentence_counts"]
    for p in TARGET_POSTS:
        md.append(f"| `{p}` | {bc.get(p, 0)} | {ic.get(p, 0)} | {lc.get(p, 0)} |")

    md += [
        "",
        "## 3. Open-Ended Candidate `के` Function Distribution (NOT Forced into 5 Labels)",
        "",
        "| Candidate `के` Function | BHTB | IIT-BHU | BHLTR |",
        "| --- | ---: | ---: | ---: |",
    ]
    bk = stats["corpora"]["UD_Bhojpuri-BHTB"]["candidate_ke_function_counts"]
    ik = stats["corpora"]["IIT-BHU_v1.3"]["candidate_ke_function_counts"]
    lk = stats["corpora"]["BHLTR_parallel"]["candidate_ke_function_counts"]
    all_kf = sorted(set(bk) | set(ik) | set(lk), key=lambda x: -(ik.get(x, 0) + bk.get(x, 0)))
    for kf in all_kf:
        md.append(f"| `{kf}` | {bk.get(kf, 0)} | {ik.get(kf, 0)} | {lk.get(kf, 0)} |")

    md += [
        "",
        "## 4. Plural Clitic Ordering (`लोग`/`सभ`/`सन`/`लो`/`स` vs. `के`/`का`/`क`)",
        "",
        f"- **BHTB:** `{stats['corpora']['UD_Bhojpuri-BHTB']['plural_ke_order_counts']}`",
        f"- **IIT-BHU:** `{stats['corpora']['IIT-BHU_v1.3']['plural_ke_order_counts']}`",
        f"- **BHLTR:** `{stats['corpora']['BHLTR_parallel']['plural_ke_order_counts']}`",
        "",
        "## 5. Hindi-Cue Flagged Rows & Top Fused `*के` Tokens",
        "",
        f"- **BHTB Hindi-cue:** `{stats['corpora']['UD_Bhojpuri-BHTB']['hindi_cue_flagged']}` (`{stats['corpora']['UD_Bhojpuri-BHTB']['hindi_cue_pct']}%`)",
        f"- **IIT-BHU Hindi-cue:** `{stats['corpora']['IIT-BHU_v1.3']['hindi_cue_flagged']}` (`{stats['corpora']['IIT-BHU_v1.3']['hindi_cue_pct']}%`)",
        f"- **BHLTR Hindi-cue:** `{stats['corpora']['BHLTR_parallel']['hindi_cue_flagged']}` (`{stats['corpora']['BHLTR_parallel']['hindi_cue_pct']}%` — *note: heuristic underestimates MT/Hindi contamination!*)",
        f"- **BHTB top fused `*के`:** `{stats['corpora']['UD_Bhojpuri-BHTB']['top_fused_ke_tokens']}`",
        f"- **IIT-BHU top fused `*के`:** `{stats['corpora']['IIT-BHU_v1.3']['top_fused_ke_tokens']}`",
    ]
    (OUT / "evidence_stats.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print("\nFile sizes:")
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name}: {f.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
