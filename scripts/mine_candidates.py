#!/usr/bin/env python3
"""
Mine 148 clean real Bhojpuri candidate sentences from IIT-BHU Project Varanasi
(bhojpuri-chunked-ver-1.3.txt) + build 48 corpus-anchored minimal-pair rows
(12 sets x 4 conditions) = 196 rows total.

Outputs:
  - data/annotation_sheet_master.csv   (full provenance, heuristic parses, uncertainty flags)
  - data/annotator_1_sheet.csv         (blind independent sheet for native checker 1)
  - data/annotator_2_sheet.csv         (blind independent sheet for native checker 2)

Zero external dependencies (Python 3.12 stdlib only).
License note: Derived from IIT-BHU Project Varanasi data (CC BY-NC-SA 4.0).
"""
from __future__ import annotations

import csv
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_corpus_artifacts as aca

ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("BHO_DATA_ROOT", ROOT.parent / "bhojpuri_public_data"))
OUT_DIR = ROOT / "data"
IIT_PATH = DATA_ROOT / "iitbhu_bhojpuri" / "bhojpuri-chunked-ver-1.3.txt"

ATTRIBUTION = (
    "Project Varanasi, NLPRL, IIT (BHU), Varanasi "
    "(github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources)"
)
LICENSE = "CC BY-NC-SA 4.0"

# Strict Hindi / code-switching filter (deliberately conservative)
EXTRA_HINDI = {
    "की", "किंतु", "परंतु", "लेकिन", "इसलिए", "क्योंकि", "ने", "को",
    "मुझ", "तुझ", "इसने", "उसने", "मैं", "मेरा", "मेरी", "मेरे",
    "तुम्हारा", "तुम्हारी", "तुम्हारे", "तुम", "तुमने", "आपको", "आपके",
    "आपकी", "आपका", "उनके", "उनकी", "उनका", "इसके", "इसकी", "इसका",
    "उसके", "उसकी", "उसका", "यह", "वह", "ये", "वे", "करने", "करना",
    "दिये", "दिए", "हुई", "हुए", "हुआ", "होगी", "होगा", "होंगे", "जाएगा",
    "जाएगी", "क्यों", "क्या", "अभी", "कहाँ", "मुझे", "तुझे", "उसे", "उन्हें",
    "न", "नहीं", "और", "कि", "जो", "जब", "तो",
}
BAD_TOKENS = aca.HINDI_DIAG | EXTRA_HINDI
BAD_SUBSTRINGS = ("“", "”", "‘", "’", '"', "'", "--", "…", "(", ")", "[", "]", ";", "*", "_", "/", "@", "http")
ASTRO_NOISE = {"राशि", "गोचर", "वृहस्पति", "शनि", "मंगल", "राहु", "केतु", "लग्न", "कुण्डली", "नक्षत्र", "ज्योतिष"}
PUNCT_ONLY = set("।,!?;:()[]{}'\"“”‘’-–—…॰.|")

# Bhojpuri verb cues (avoid 'दे' matching 'देख' = see!)
RECIP_EXACT_PREFIXES = (
    "देल", "देह", "दिह", "देत", "देला", "देली", "देब", "देनी", "दें", "दे ", "द ", "दऽ",
    "कहल", "कहत", "कहनी", "सुना", "सुनव", "बता", "बतव", "भेज", "पूछ",
    "समुझा", "समझा", "दिखा", "माँग", "मांग", "थम्ह", "थमा", "सौंप", "लउटा", "लौटा",
)
COPULAR_OR_INTRANS = {
    "बा", "बाटे", "बाड़े", "बाड़ें", "बांड़न", "बाड़ऽ", "बानी", "बाड़ी", "हवे", "हवें", "हऽ", "हउए",
    "रहल", "रहले", "रहलन", "रहली", "रहीं", "भइल", "गइल", "होला", "होखे", "होखेला", "होई", "नइखे",
    "आइल", "गइलन", "फइल", "बइठल", "चलल", "पड़ल", "उठल", "सुतल",
}
POSTPOSITIONS = {"के", "क", "कर", "का", "की", "से", "में", "मे", "पर", "प", "खातिर", "बदे", "ला", "ले", "लेके", "संगे", "साथे", "लगे", "ओर", "द्वारा", "तक"}

# Simple orthographic Devanagari -> ISO-15919-style transliteration (deterministic)
INDEP_VOWELS = {
    "अ": "a", "आ": "ā", "इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū", "ऋ": "r̥",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ॲ": "ê", "ऑ": "ô",
}
MATRAS = {
    "ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū", "ृ": "r̥",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॅ": "ê", "ॉ": "ô",
}
CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ṅ",
    "च": "c", "छ": "ch", "ज": "j", "झ": "jh", "ञ": "ñ",
    "ट": "ṭ", "ठ": "ṭh", "ड": "ḍ", "ढ": "ḍh", "ण": "ṇ",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "ś", "ष": "ṣ", "स": "s", "ह": "h",
    # Decomposed nukta forms
    "ड\u093c": "ṛ", "ढ\u093c": "ṛh", "क\u093c": "q", "ख\u093c": "x", "ग\u093c": "ġ", "ज\u093c": "z", "फ\u093c": "f",
    # Precomposed nukta code points (common in IIT-BHU corpus!)
    "\u095c": "ṛ", "\u095d": "ṛh", "\u0958": "q", "\u0959": "x", "\u095a": "ġ", "\u095b": "z", "\u095e": "f", "\u095f": "ẏ",
}
PRECOMP_NUKTA_MAP = str.maketrans({
    "\u095c": "ड\u093c", "\u095d": "ढ\u093c", "\u0958": "क\u093c",
    "\u0959": "ख\u093c", "\u095a": "ग\u093c", "\u095b": "ज\u093c", "\u095e": "फ\u093c",
})
MISC_SIGNS = {
    "ं": "ṃ", "ँ": "m̐", "ः": "ḥ", "ऽ": "'", "।": ".", "॥": "||", "॰": ".",
    "०": "0", "१": "1", "२": "2", "३": "3", "४": "4", "५": "5", "६": "6", "७": "7", "८": "8", "९": "9",
}
VIRAMA = "्"
NUKTA = "़"


def transliterate_dev(text: str) -> str:
    """Strict orthographic Devanagari -> ISO-15919 transliteration (retains inherent 'a')."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        # Handle nukta digraphs first (NFC or decomposed)
        if i + 1 < n and text[i + 1] == NUKTA and (ch + NUKTA) in CONSONANTS:
            cons = CONSONANTS[ch + NUKTA]
            i += 2
            if i < n and text[i] == VIRAMA:
                out.append(cons)
                i += 1
            elif i < n and text[i] in MATRAS:
                out.append(cons + MATRAS[text[i]])
                i += 1
            else:
                out.append(cons + "a")
            continue
        if ch in CONSONANTS:
            cons = CONSONANTS[ch]
            if i + 1 < n and text[i + 1] == VIRAMA:
                out.append(cons)
                i += 2
            elif i + 1 < n and text[i + 1] in MATRAS:
                out.append(cons + MATRAS[text[i + 1]])
                i += 2
            else:
                out.append(cons + "a")
                i += 1
        elif ch in INDEP_VOWELS:
            out.append(INDEP_VOWELS[ch])
            i += 1
        elif ch in MATRAS:
            out.append(MATRAS[ch])
            i += 1
        elif ch in MISC_SIGNS:
            out.append(MISC_SIGNS[ch])
            i += 1
        elif ch in (VIRAMA, NUKTA, "\ufeff", "\u200d", "\u200c"):
            i += 1
        else:
            out.append(ch)
            i += 1
    return re.sub(r"\s+", " ", "".join(out)).strip()


def normalize_key(text: str) -> str:
    text = text.translate(PRECOMP_NUKTA_MAP)
    return re.sub(r"[\s।,!?;:\-–—]+", "", text)


def chunk_text(chunk: dict) -> str:
    return " ".join(w for w, _ in chunk["toks"] if w not in PUNCT_ONLY).strip()


def extract_heuristics(sent: dict) -> dict:
    chunks = sent["chunks"]
    ctags = [c["tag"] for c in chunks]
    nps = [(ci, c) for ci, c in enumerate(chunks) if c["tag"] == "NP"]
    vgfs = [(ci, c) for ci, c in enumerate(chunks) if c["tag"] == "VGF"]
    verb_txt = chunk_text(vgfs[0][1]) if vgfs else ""
    vgf_idx = vgfs[0][0] if vgfs else -1

    markers = []
    ke_contexts = []
    for ci, c in enumerate(chunks):
        for ti, (w, p) in enumerate(c["toks"]):
            if p == "PSP" or w in ("खातिर", "बदे", "ला"):
                markers.append(w)
            if w == "के" and p == "PSP":
                prev = c["toks"][ti - 1][0] if ti > 0 else ""
                nxt = chunks[ci + 1]["tag"] if ci + 1 < len(chunks) else "END"
                if c["tag"].startswith("VG"):
                    ke_contexts.append("conj_participle")
                elif prev in aca.OBLIQUE_PRON:
                    ke_contexts.append("obl_pron+ke")
                elif nxt == "NP":
                    ke_contexts.append("NP_ke_before_NP(gen_or_obj?)")
                elif nxt.startswith("VG"):
                    ke_contexts.append("NP_ke_before_VG(dom_or_dat?)")
                else:
                    ke_contexts.append(f"other({nxt})")

    pre_nps = [chunk_text(c) for ci, c in nps if ci < vgf_idx]
    post_nps = [chunk_text(c) for ci, c in nps if ci > vgf_idx]

    # Deliberately conservative role guesses — mark uncertain rather than inventing!
    subj = "UNCERTAIN"
    obj = "UNCERTAIN"
    recip = "NONE_OR_UNCERTAIN"
    word_order = "UNCERTAIN"
    uncertain = True
    notes = []

    if post_nps:
        word_order = f"postverbal_NP({len(pre_nps)}V{len(post_nps)})"
        notes.append("Contains postverbal NP; check if scrambling/extraposition, vocative, or question")
        if pre_nps:
            subj = f"CANDIDATE:{pre_nps[0]}"
    elif len(pre_nps) == 2 and vgf_idx > 0:
        subj = f"CANDIDATE:{pre_nps[0]}"
        obj = f"CANDIDATE:{pre_nps[1]}"
        word_order = "SOV_candidate"
        notes.append("Heuristic assumes unmarked preverbal order; verify whether OSV or NP_ke NP possessive")
        # If first NP ends with के, it may be a possessor attached to NP2 rather than subject!
        if pre_nps[0].endswith(" के") or pre_nps[0].endswith(" क"):
            subj = "UNCERTAIN(NP1_has_ke_possessor_or_DOM)"
            obj = f"CANDIDATE:{pre_nps[1]}"
            notes.append("NP1 ends in के/क — likely genitive modifier of NP2, scrambled object, or experiencer")
    elif len(pre_nps) == 3 and vgf_idx > 0:
        subj = f"CANDIDATE:{pre_nps[0]}"
        if any(p.endswith(" के") for p in pre_nps[1:2]):
            recip = f"CANDIDATE:{pre_nps[1]}"
            obj = f"CANDIDATE:{pre_nps[2]}"
            word_order = "SIOV_or_NPgen_candidate"
            notes.append("Verify whether NP2-के is recipient (k4), DOM (k2), or possessor (r6) of NP3")
        else:
            obj = f"CANDIDATE:{pre_nps[2]}"
            word_order = "3NP+V_candidate"
            notes.append("Three preverbal NPs; distinguish adjunct/locative/possessor vs. ditransitive arguments")
    else:
        notes.append("Complex or ambiguous argument structure; native-speaker labeling required")

    if "के" in markers:
        notes.append("Contains multifunctional 'के' — annotate exact role independently")

    return {
        "suspected_verb": verb_txt or "UNCERTAIN",
        "suspected_subject": subj,
        "suspected_object": obj,
        "suspected_recipient": recip,
        "case_markers_found": ";".join(dict.fromkeys(markers)) if markers else "NONE",
        "ke_context_heuristic": ";".join(dict.fromkeys(ke_contexts)) if ke_contexts else "NONE",
        "suspected_word_order": word_order,
        "chunk_sequence": " ".join(ctags),
        "uncertainty_flag": "YES" if uncertain else "NO",
        "uncertainty_notes": " | ".join(notes),
    }


def is_clean_candidate(s: dict) -> tuple[bool, list[tuple[str, str]], str]:
    toks = [(w, p) for c in s["chunks"] for (w, p) in c["toks"]]
    forms = [w for w, _ in toks]
    text = re.sub(r"\s+", " ", " ".join(forms)).strip()
    if any(b in text for b in BAD_SUBSTRINGS):
        return False, toks, text
    if re.search(r"[A-Za-z0-9]", text):
        return False, toks, text
    if any(w in BAD_TOKENS or w in ASTRO_NOISE for w in forms):
        return False, toks, text
    if not forms or forms[-1] not in ("।", "?"):
        return False, toks, text
    content = [(w, p) for w, p in toks if w not in PUNCT_ONLY]
    if not (4 <= len(content) <= 12):
        return False, toks, text
    ctags = [c["tag"] for c in s["chunks"]]
    if ctags.count("VGF") != 1:
        return False, toks, text
    if "CCP" in ctags or "BLK" in ctags:
        return False, toks, text
    nps = [c for c in s["chunks"] if c["tag"] == "NP"]
    if len(nps) < 2:
        return False, toks, text
    # Avoid lone punctuation inside tokens
    if any(len(w) > 25 for w, _ in content):
        return False, toks, text
    return True, toks, text


def build_minimal_pairs() -> list[dict]:
    """
    12 controlled minimal-pair families (4 conditions each = 48 rows) anchored to
    real IIT-BHU lexical items / sentences (clearly labeled as proposed probes!).
    All glosses & acceptability require independent native Bhojpuri verification.
    """
    # Fields: pair_id, family, anchor_ref, anchor_note, variants[(cond, sent, gloss_draft, struct, verb, subj, obj, recip, markers, wo, unc_note)]
    families = [
        {
            "pair_id": "MP-01",
            "category": "mp_ke_dom_and_poss",
            "anchor_ref": "IIT-BHU doc4:L29275 ('कुशल के बाबूजी सरिता के डंटनी ।')",
            "variants": [
                ("original_corpus_seed", "कुशल के बाबूजी सरिता के डंटनी ।",
                 "Draft: Kushal's father scolded Sarita. (Verify tense/person ending -नी vs -लन)",
                 "POSS_KE + DOM_KE + PAST_TRANS_NO_NE", "डंटनी", "कुशल के बाबूजी", "सरिता", "NONE",
                 "के(poss);के(dom?)", "SOV", "Uses REAL IIT-BHU sentence verbatim; verify verb ending डंटनी in speaker dialect"),
                ("scrambled_OSV", "सरिता के कुशल के बाबूजी डंटनी ।",
                 "Draft: [Sarita-DOM] [Kushal's father] scolded.",
                 "SCRAMBLED_OSV (same roles?)", "डंटनी", "कुशल के बाबूजी (verify)", "सरिता (verify)", "NONE",
                 "के(dom?);के(poss)", "OSV", "PROPOSED scramble: check if ke-ke adjacency causes garden-path or role confusion"),
                ("role_reversed", "सरिता के बाबूजी कुशल के डंटनी ।",
                 "Draft: Sarita's father scolded Kushal. (Roles swapped)",
                 "ROLE_REVERSAL (POSS/DOM swap)", "डंटनी", "सरिता के बाबूजी (verify)", "कुशल (verify)", "NONE",
                 "के(poss);के(dom?)", "SOV", "PROPOSED role reversal: swaps the two proper names across identical के markers"),
                ("hindi_ne_probe", "कुशल के बाबूजी ने सरिता के डंटनी ।",
                 "Draft: Hindi-ergative 'ने' inserted on Bhojpuri past transitive clause",
                 "HINDI_ERG_PROBE (ne)", "डंटनी", "कुशल के बाबूजी", "सरिता", "NONE",
                 "के;ने(probe);के", "SOV", "PROPOSED grammaticality probe: tests whether speakers reject Hindi 'ने'"),
            ],
        },
        {
            "pair_id": "MP-02",
            "category": "mp_ke_dom_role_rev",
            "anchor_ref": "Lexical frame anchored to IIT-BHU doc4:L29275 / doc1:L120",
            "variants": [
                ("original_proposed", "मोहन सोहन के देखलस ।",
                 "Draft: Mohan saw Sohan.",
                 "TRANS_DOM_KE_NO_NE", "देखलस", "मोहन", "सोहन", "NONE",
                 "के(dom)", "SOV", "PROPOSED controlled minimal pair using attested Bhojpuri verb देखलस"),
                ("scrambled_OSV", "सोहन के मोहन देखलस ।",
                 "Draft: [Sohan-DOM] Mohan saw.",
                 "SCRAMBLED_OSV_DOM_KE", "देखलस", "मोहन (verify)", "सोहन (verify)", "NONE",
                 "के(dom)", "OSV", "PROPOSED scramble: test if 'के' uniquely preserves object reading"),
                ("role_reversed", "सोहन मोहन के देखलस ।",
                 "Draft: Sohan saw Mohan.",
                 "ROLE_REVERSAL_DOM_KE", "देखलस", "सोहन (verify)", "मोहन (verify)", "NONE",
                 "के(dom)", "SOV", "PROPOSED role reversal: same words, 'के' shifted to मोहन"),
                ("hindi_ne_ko_probe", "मोहन ने सोहन को देखलस ।",
                 "Draft: Hindi 'ने'/'को' probe on Bhojpuri verb देखलस",
                 "HINDI_NE_KO_PROBE", "देखलस", "मोहन", "सोहन", "NONE",
                 "ने(probe);को(probe)", "SOV", "PROPOSED probe: tests rejection/tolerance of Hindi markers on Bhojpuri verb"),
            ],
        },
        {
            "pair_id": "MP-03",
            "category": "mp_bare_obj_no_ke",
            "anchor_ref": "Anchored to IIT-BHU doc6:L62496 / doc1:L1619 (unmarked object + past trans)",
            "variants": [
                ("original_proposed", "राम किताब पढ़लस ।",
                 "Draft: Ram read a/the book.",
                 "BARE_OBJ_PAST_TRANS_NO_NE", "पढ़लस", "राम", "किताब", "NONE",
                 "NONE", "SOV", "PROPOSED minimal pair: unmarked subject & unmarked inanimate object"),
                ("scrambled_OSV", "किताब राम पढ़लस ।",
                 "Draft: [Book] Ram read.",
                 "SCRAMBLED_OSV_BARE", "पढ़लस", "राम (verify)", "किताब (verify)", "NONE",
                 "NONE", "OSV", "PROPOSED scramble: relies on animacy rather than case markers"),
                ("unmarked_anim_test", "मोहन सोहन देखलस ।",
                 "Draft: [Unmarked animate pair — potentially ungrammatical or ambiguous!]",
                 "AMBIGUOUS_ZERO_MARK_TEST", "देखलस", "UNCERTAIN", "UNCERTAIN", "NONE",
                 "NONE", "SOV?", "PROPOSED failure-mode test: when BOTH animates lack के, does order decide or fail?"),
                ("hindi_ne_probe", "राम ने किताब पढ़लस ।",
                 "Draft: Hindi 'ने' probe on unmarked-object Bhojpuri clause",
                 "HINDI_ERG_PROBE (ne)", "पढ़लस", "राम", "किताब", "NONE",
                 "ने(probe)", "SOV", "PROPOSED ergative probe matching preprint ERG2 construction"),
            ],
        },
        {
            "pair_id": "MP-04",
            "category": "mp_ditrans_recip",
            "anchor_ref": "Anchored to IIT-BHU ditransitive 'दे' + pronoun/name frames (cf. doc4:L29326)",
            "variants": [
                ("original_proposed", "राम सीता के किताब देलस ।",
                 "Draft: Ram gave a book to Sita.",
                 "DITRANS_DAT_KE_NO_NE", "देलस", "राम", "किताब", "सीता",
                 "के(dat/recip)", "SIOV", "PROPOSED Bhojpuri parallel of preprint DAT construction (no ne, ke for ko)"),
                ("scrambled_OSIV", "किताब सीता के राम देलस ।",
                 "Draft: [Book] [to Sita] Ram gave.",
                 "SCRAMBLED_OSIV_DAT_KE", "देलस", "राम (verify)", "किताब (verify)", "सीता (verify)",
                 "के(dat/recip)", "OISV", "PROPOSED scramble matching preprint DAT V3 order"),
                ("role_reversed", "सीता राम के किताब देलस ।",
                 "Draft: Sita gave a book to Ram.",
                 "ROLE_REVERSAL_DAT_KE", "देलस", "सीता (verify)", "किताब (verify)", "राम (verify)",
                 "के(dat/recip)", "SIOV", "PROPOSED role reversal: swaps Agent & Recipient"),
                ("hindi_ne_ko_probe", "राम ने सीता को किताब देलस ।",
                 "Draft: Hindi 'ने'/'को' probe on Bhojpuri ditransitive",
                 "HINDI_NE_KO_PROBE", "देलस", "राम", "किताब", "सीता",
                 "ने(probe);को(probe)", "SIOV", "PROPOSED probe comparing preprint Hindi DAT markers vs Bhojpuri"),
            ],
        },
        {
            "pair_id": "MP-05",
            "category": "mp_ditrans_pronoun_hon",
            "anchor_ref": "Anchored to Bhojpuri oblique pronoun हमरा/ओकरा + के (cf. doc4:L29326, doc1:L998)",
            "variants": [
                ("original_proposed", "ऊ हमरा के चिट्ठी देलन ।",
                 "Draft: He/she (hon.) gave me a letter.",
                 "DITRANS_PRON_HON_DAT_KE", "देलन", "ऊ", "चिट्ठी", "हमरा",
                 "के(dat/recip)", "SIOV", "PROPOSED: tests honorific agreement -लन + oblique pronoun हमरा के"),
                ("scrambled_IOV", "हमरा के ऊ चिट्ठी देलन ।",
                 "Draft: To me, he/she (hon.) gave a letter.",
                 "SCRAMBLED_ISOV_DAT_KE", "देलन", "ऊ (verify)", "चिट्ठी (verify)", "हमरा (verify)",
                 "के(dat/recip)", "ISOV", "PROPOSED scramble: fronted recipient pronoun"),
                ("scrambled_OISV", "चिट्ठी हमरा के ऊ देलन ।",
                 "Draft: A letter, to me, he/she (hon.) gave.",
                 "SCRAMBLED_OISV_DAT_KE", "देलन", "ऊ (verify)", "चिट्ठी (verify)", "हमरा (verify)",
                 "के(dat/recip)", "OISV", "PROPOSED double scramble"),
                ("role_reversed", "हम ओकरा के चिट्ठी देनी ।",
                 "Draft: I gave him/her a letter.",
                 "ROLE_REVERSAL_WITH_AGR", "देनी", "हम", "चिट्ठी", "ओकरा",
                 "के(dat/recip)", "SIOV", "PROPOSED: verb agreement changes (-लन -> -नी) with 1st-person subject!"),
            ],
        },
        {
            "pair_id": "MP-06",
            "category": "mp_ke_gen_vs_dat_ambiguity",
            "anchor_ref": "Tests syncretism of 'के' (possessive vs. recipient/object) directly",
            "variants": [
                ("possessive_frame", "राम के भाई किताब देलस ।",
                 "Draft: Ram's brother gave a book.",
                 "KE_AS_POSSESSIVE", "देलस", "राम के भाई", "किताब", "NONE",
                 "के(gen)", "SOV", "PROPOSED: 'राम के' modifies 'भाई' (genitive, Hindi 'का')"),
                ("recipient_frame", "भाई राम के किताब देलस ।",
                 "Draft: Brother gave Ram a book.",
                 "KE_AS_RECIPIENT", "देलस", "भाई", "किताब", "राम",
                 "के(dat)", "SIOV", "PROPOSED: same words reordered; 'राम के' shifts to RECIPIENT (Hindi 'को')!"),
                ("double_ke_frame", "राम के भाई सोहन के किताब देलस ।",
                 "Draft: Ram's brother gave Sohan a book.",
                 "DUAL_KE_GEN_AND_DAT", "देलस", "राम के भाई", "किताब", "सोहन",
                 "के(gen);के(dat)", "SIOV", "PROPOSED: TWO identical 'के' markers with DIFFERENT kārakas (r6 vs k4)"),
                ("double_ke_scrambled", "सोहन के राम के भाई किताब देलस ।",
                 "Draft: To Sohan, Ram's brother gave a book.",
                 "DUAL_KE_SCRAMBLED_OSV", "देलस", "राम के भाई (verify)", "किताब (verify)", "सोहन (verify)",
                 "के(dat);के(gen)", "ISOV", "PROPOSED: critical test for monomorphic 'के' pregroup failure!"),
            ],
        },
        {
            "pair_id": "MP-07",
            "category": "mp_benefactive_khatir",
            "anchor_ref": "Contrasts Bhojpuri benefactive 'खातिर' (355 PSPs in IIT-BHU) vs 'के'",
            "variants": [
                ("original_khatir", "सुकन्या बच्चा खातिर दूध लेलस ।",
                 "Draft: Sukanya bought/took milk for the child.",
                 "BEN_KHATIR", "लेलस", "सुकन्या", "दूध", "बच्चा (ben)",
                 "खातिर(ben)", "SIOV", "PROPOSED: unambiguous Bhojpuri benefactive postposition खातिर"),
                ("scrambled_khatir", "बच्चा खातिर सुकन्या दूध लेलस ।",
                 "Draft: For the child, Sukanya bought/took milk.",
                 "SCRAMBLED_BEN_KHATIR", "लेलस", "सुकन्या (verify)", "दूध (verify)", "बच्चा (ben)",
                 "खातिर(ben)", "ISOV", "PROPOSED scramble: unambiguous because खातिर != के"),
                ("ke_substitution", "सुकन्या बच्चा के दूध देलस ।",
                 "Draft: Sukanya gave milk to the child.",
                 "RECIP_KE_SUBST", "देलस", "सुकन्या", "दूध", "बच्चा (recip)",
                 "के(dat)", "SIOV", "PROPOSED: contrasts 'के' (recipient with दे) vs 'खातिर' (benefactive)"),
                ("ke_gen_reading", "सुकन्या बच्चा के दूध लेलस ।",
                 "Draft: Ambiguous — Sukanya took the child's milk OR took milk for the child?",
                 "KE_AMBIGUITY_GEN_VS_BEN", "लेलस", "सुकन्या", "दूध (or बच्चा के दूध)", "UNCERTAIN",
                 "के(ambig)", "SOV/SIOV", "PROPOSED ambiguity test: native speakers pick possessive vs benefactive reading!"),
            ],
        },
        {
            "pair_id": "MP-08",
            "category": "mp_instrument_se",
            "anchor_ref": "Anchored to IIT-BHU 'से' (1,661 PSPs — instrument/source/addressee)",
            "variants": [
                ("original_se_addr", "मोहन सरिता से बात कइलस ।",
                 "Draft: Mohan spoke with Sarita.",
                 "COMITATIVE_SE", "बात कइलस", "मोहन", "बात", "सरिता (with)",
                 "से(com)", "SIOV", "PROPOSED: light verb 'बात कइलस' + 'से'"),
                ("scrambled_se", "सरिता से मोहन बात कइलस ।",
                 "Draft: With Sarita, Mohan spoke.",
                 "SCRAMBLED_SE", "बात कइलस", "मोहन (verify)", "बात (verify)", "सरिता (with)",
                 "से(com)", "ISOV", "PROPOSED scramble"),
                ("role_reversed_se", "सरिता मोहन से बात कइलस ।",
                 "Draft: Sarita spoke with Mohan.",
                 "ROLE_REVERSAL_SE", "बात कइलस", "सरिता (verify)", "बात (verify)", "मोहन (with)",
                 "से(com)", "SIOV", "PROPOSED role reversal (verify if gender/verb ending changes for सरिता in dialect!)"),
                ("postverbal_se", "मोहन बात कइलस सरिता से ।",
                 "Draft: Mohan spoke — with Sarita (postverbal/afterthought).",
                 "POSTVERBAL_OBL_SE", "बात कइलस", "मोहन (verify)", "बात", "सरिता (with)",
                 "से(com)", "SVO/extraposed", "PROPOSED postverbal scrambling test (unaddressed in preprint!)"),
            ],
        },
        {
            "pair_id": "MP-09",
            "category": "mp_corpus_poss_trans",
            "anchor_ref": "IIT-BHU doc1:L1619 ('बाप पान के बीड़ा थम्हवलन ।')",
            "variants": [
                ("original_corpus_seed", "बाप पान के बीड़ा थम्हवलन ।",
                 "Draft: Father handed over a folded betel leaf (paan).",
                 "KE_POSS + PAST_TRANS_NO_NE", "थम्हवलन", "बाप", "पान के बीड़ा", "NONE",
                 "के(gen)", "SOV", "REAL IIT-BHU sentence verbatim; verify exact verb sense/spelling"),
                ("scrambled_OSV", "पान के बीड़ा बाप थम्हवलन ।",
                 "Draft: The paan, father handed over.",
                 "SCRAMBLED_OSV_POSS", "थम्हवलन", "बाप (verify)", "पान के बीड़ा (verify)", "NONE",
                 "के(gen)", "OSV", "PROPOSED scramble keeping 'पान के बीड़ा' intact"),
                ("split_ke_ungramm", "पान के बाप बीड़ा थम्हवलन ।",
                 "Draft: [Ungrammatical split-genitive control?]",
                 "SPLIT_POSS_CONTROL", "थम्हवलन", "बाप?", "बीड़ा?", "NONE",
                 "के(detached)", "DISCONTINUOUS", "PROPOSED ungrammaticality test: tests pregroup constituent-locking"),
                ("postverbal_O", "बाप थम्हवलन पान के बीड़ा ।",
                 "Draft: Father handed over — the paan.",
                 "POSTVERBAL_OBJ", "थम्हवलन", "बाप (verify)", "पान के बीड़ा", "NONE",
                 "के(gen)", "SVO/extraposed", "PROPOSED postverbal object test"),
            ],
        },
        {
            "pair_id": "MP-10",
            "category": "mp_experiencer_ke",
            "anchor_ref": "Tests dative/experiencer 'के' (mirrors BHTB f2-59 'पढाई हमनी के अतना भावल')",
            "variants": [
                ("original_exp", "हमरा के भूख लागल बा ।",
                 "Draft: I feel hungry (lit. 'to me hunger has struck').",
                 "EXP_DAT_SUBJ_KE", "लागल बा", "भूख (theme) / हमरा (exp)", "UNCERTAIN", "हमरा (exp)",
                 "के(exp_dat)", "Exp-S-V", "PROPOSED: tests kāraka mismatch between Hindi 'को' and Bhojpuri 'के' experiencer"),
                ("scrambled_exp", "भूख हमरा के लागल बा ।",
                 "Draft: Hunger has struck me.",
                 "SCRAMBLED_EXP_S", "लागल बा", "भूख (theme) / हमरा (exp)", "UNCERTAIN", "हमरा (exp)",
                 "के(exp_dat)", "S-Exp-V", "PROPOSED scramble"),
                ("poss_reading_contrast", "हमरा भाई के भूख लागल बा ।",
                 "Draft: My brother is hungry.",
                 "GEN_PLUS_EXP_KE", "लागल बा", "हमरा भाई (exp) / भूख", "UNCERTAIN", "हमरा भाई (exp)",
                 "के(exp_dat)", "Exp-S-V", "PROPOSED: oblique possessor हमरा + भाई + के experiencer"),
                ("hindi_ko_probe", "मुझको भूख लागल बा ।",
                 "Draft: Hindi 'मुझको' mixed onto Bhojpuri predicate",
                 "HINDI_KO_PROBE", "लागल बा", "भूख / मुझको", "UNCERTAIN", "मुझको (probe)",
                 "को(probe)", "Exp-S-V", "PROPOSED Hindi-marker probe"),
            ],
        },
        {
            "pair_id": "MP-11",
            "category": "mp_ke_conj_participle",
            "anchor_ref": "IIT-BHU doc1:L998 ('हमरा के लूटि के कंगाल बना दिहलन सऽ ।')",
            "variants": [
                ("original_corpus_seed", "हमरा के लूटि के कंगाल बना दिहलन सऽ ।",
                 "Draft: Having looted/robbed me, they made (me) penniless.",
                 "DUAL_KE_DOM_AND_CP", "बना दिहलन सऽ", "PRO_DROP (they)", "हमरा", "NONE",
                 "के(dom);के(cp)", "O-VGNF-V", "REAL IIT-BHU sentence verbatim; tests TWO 'के' tokens: DOM vs participle!"),
                ("without_dom_ke", "हमरा लूटि के कंगाल बना दिहलन सऽ ।",
                 "Draft: Check if DOM 'के' is optional here.",
                 "DROP_DOM_KE_TEST", "बना दिहलन सऽ", "PRO_DROP (they)", "हमरा (verify)", "NONE",
                 "के(cp)", "O-VGNF-V", "PROPOSED omission test: checks optionality of DOM 'के' on pronouns"),
                ("hindi_ko_kar_probe", "हमरा को लूटि कर कंगाल बना दिहलन सऽ ।",
                 "Draft: Hindi 'को' + 'कर' substitution test",
                 "HINDI_KO_KAR_PROBE", "बना दिहलन सऽ", "PRO_DROP", "हमरा", "NONE",
                 "को(probe);कर(cp_probe)", "O-VGNF-V", "PROPOSED probe replacing both 'के' tokens with Hindi equivalents"),
                ("postverbal_dom", "लूटि के कंगाल बना दिहलन सऽ हमरा के ।",
                 "Draft: Having robbed, they made penniless — me.",
                 "POSTVERBAL_PRON_DOM", "बना दिहलन सऽ", "PRO_DROP", "हमरा (verify)", "NONE",
                 "के(cp);के(dom)", "VGNF-V-O", "PROPOSED postverbal scrambling of DOM pronoun"),
            ],
        },
        {
            "pair_id": "MP-12",
            "category": "mp_verb_agr_no_ne",
            "anchor_ref": "Tests verbal person/number/honorificity marking as role cue when 'ने' is absent",
            "variants": [
                ("1sg_subj", "हम रउआ के देखनी ।",
                 "Draft: I saw you (respectful).",
                 "TRANS_1SG_HON_OBJ", "देखनी", "हम (1sg)", "रउआ (2hon)", "NONE",
                 "के(dom)", "SOV", "PROPOSED: 1sg ending -नी agrees with subject हम (unlike Hindi ergative!)"),
                ("scrambled_1sg", "रउआ के हम देखनी ।",
                 "Draft: You (resp.), I saw.",
                 "SCRAMBLED_OSV_1SG", "देखनी", "हम (1sg)", "रउआ (2hon)", "NONE",
                 "के(dom)", "OSV", "PROPOSED scramble preserving -नी subject agreement"),
                ("role_rev_agr_match", "रउआ हमरा के देखनीं ।",
                 "Draft: You (resp.) saw me. (Verify if देखनीं/देखलें is used in dialect!)",
                 "ROLE_REV_HON_SUBJ", "देखनीं", "रउआ (2hon)", "हमरा (1sg)", "NONE",
                 "के(dom)", "SOV", "PROPOSED role reversal: note oblique stem change हम -> हमरा before के!"),
                ("agr_mismatch_ctrl", "हम रउआ के देखलस ।",
                 "Draft: [Subject-verb agreement mismatch control: 1sg 'हम' + 3sg.NH '-लस']",
                 "AGR_MISMATCH_CONTROL", "देखलस", "हम (mismatch?)", "रउआ", "NONE",
                 "के(dom)", "SOV", "PROPOSED control testing whether Hindi-style non-agreement breaks Bhojpuri"),
            ],
        },
    ]

    rows = []
    for fam in families:
        pid = fam["pair_id"]
        for ci, (cond, sent, gloss, struct, verb, subj, obj, recip, markers, wo, note) in enumerate(fam["variants"]):
            letter = chr(ord("a") + ci)
            sid = f"{pid}{letter}"
            is_real = cond == "original_corpus_seed"
            rows.append({
                "sentence_id": sid,
                "pair_id": pid,
                "condition": cond,
                "section": "part2_minimal_pairs",
                "category": fam["category"],
                "source_type": "iitbhu_corpus" if is_real else "minimal_pair_proposed",
                "source_corpus": "IIT-BHU v1.3" if is_real else "IIT-BHU-anchored_probe",
                "source_location": fam["anchor_ref"],
                "original_sentence": sent,
                "transliteration": transliterate_dev(sent),
                "english_gloss": gloss,
                "gloss_status": "draft_needs_native_verification",
                "suspected_structure": struct,
                "suspected_verb": verb,
                "suspected_subject": subj,
                "suspected_object": obj,
                "suspected_recipient": recip,
                "case_markers_found": markers,
                "ke_context_heuristic": markers if "के" in markers else "NONE",
                "suspected_word_order": wo,
                "chunk_sequence": "NA(probe)" if not is_real else "see_part1_or_source",
                "uncertainty_flag": "YES",
                "uncertainty_notes": note,
                "license": LICENSE,
                "attribution": ATTRIBUTION,
            })
    return rows


def main() -> None:
    rng = random.Random(42)
    sents = aca.parse_iitbhu_chunked(IIT_PATH)
    # Track exact seed texts from MP verbatim corpus rows so Part 1 doesn't duplicate them
    mp_rows = build_minimal_pairs()
    mp_seed_keys = {normalize_key(r["original_sentence"]) for r in mp_rows if r["source_type"] == "iitbhu_corpus"}

    seen = set(mp_seed_keys)
    pools: dict[str, list[dict]] = {
        "ditrans_recip": [],
        "ke_obj_trans": [],
        "perf_trans_no_ne": [],
        "ke_poss": [],
        "bare_obj_trans": [],
        "non_sov_or_front": [],
    }

    for s in sents:
        ok, toks, text = is_clean_candidate(s)
        if not ok:
            continue
        k = normalize_key(text)
        if k in seen:
            continue
        seen.add(k)

        ctags = [c["tag"] for c in s["chunks"]]
        nps = [c for c in s["chunks"] if c["tag"] == "NP"]
        vgf = [c for c in s["chunks"] if c["tag"] == "VGF"][0]
        vgf_idx = ctags.index("VGF")
        vgf_txt = chunk_text(vgf)
        content = [(w, p) for w, p in toks if w not in PUNCT_ONLY]
        has_ke_np = any(any(w == "के" and p == "PSP" for w, p in c["toks"]) for c in nps)
        has_bare_np = any(not any(p == "PSP" for _, p in c["toks"]) for c in nps)
        has_perf_trans = any(w in aca.BHO_PERF_TRANS for w, _ in vgf["toks"])
        has_recip_verb = any(vgf_txt.startswith(rv) for rv in RECIP_EXACT_PREFIXES)
        is_cop_or_intrans = any(w in COPULAR_OR_INTRANS for w, _ in vgf["toks"][:1])
        has_obl_ke = any(
            c["toks"][i][0] == "के" and i > 0 and c["toks"][i - 1][0] in aca.OBLIQUE_PRON
            for c in nps for i in range(len(c["toks"]))
        )
        np_ke_before_vg = any(
            c["tag"] == "NP" and any(w == "के" and p == "PSP" for w, p in c["toks"]) and ci + 1 == vgf_idx
            for ci, c in enumerate(s["chunks"])
        )

        # Assign bucket by priority
        cat = None
        if vgf_idx < len(ctags) - 1 and ctags[vgf_idx + 1] == "NP":
            cat = "non_sov_or_front"
        elif len(nps) >= 3 and has_ke_np and has_recip_verb:
            cat = "ditrans_recip"
        elif has_perf_trans and len(nps) >= 2:
            cat = "perf_trans_no_ne"
        elif has_ke_np and (np_ke_before_vg or has_obl_ke):
            cat = "ke_obj_trans"
        elif has_ke_np and has_bare_np:
            cat = "ke_poss"
        elif not has_ke_np and has_bare_np and len(nps) >= 2 and not is_cop_or_intrans:
            cat = "bare_obj_trans"

        if cat:
            pools[cat].append({"sent": s, "text": text, "toks": toks})

    print("Available clean deduplicated pools in IIT-BHU:")
    for cat, items in pools.items():
        print(f"  {cat}: {len(items)}")

    # Quotas summing to 148 (+ 48 minimal-pair rows = 196 total, inside 150-200)
    quotas = {
        "ditrans_recip": 14,
        "ke_obj_trans": 32,
        "perf_trans_no_ne": 24,
        "ke_poss": 30,
        "bare_obj_trans": 28,
        "non_sov_or_front": 20,
    }

    selected_corpus = []
    # Doc-diversified selection: round-robin by shuffled doc ID after deterministic shuffle
    for cat, q in quotas.items():
        items = pools[cat][:]
        rng.shuffle(items)
        by_doc: dict[int, list[dict]] = {}
        for it in items:
            by_doc.setdefault(it["sent"]["doc"], []).append(it)
        picked = []
        docs = sorted(by_doc.keys())
        rng.shuffle(docs)
        while len(picked) < q and any(by_doc.values()):
            for d in docs:
                if by_doc[d] and len(picked) < q:
                    picked.append(by_doc[d].pop(0))
        for it in picked:
            selected_corpus.append((cat, it))

    # Build Part 1 rows
    part1_rows = []
    for idx, (cat, it) in enumerate(selected_corpus, start=1):
        s = it["sent"]
        h = extract_heuristics(s)
        sid = f"BHO-{idx:03d}"
        part1_rows.append({
            "sentence_id": sid,
            "pair_id": "",
            "condition": "corpus_original",
            "section": "part1_corpus_sentences",
            "category": cat,
            "source_type": "iitbhu_corpus",
            "source_corpus": "IIT-BHU v1.3",
            "source_location": f"bhojpuri-chunked-ver-1.3.txt doc={s['doc']} sent={s['sent_in_doc']} lines={s['start_line']}-{s['end_line']}",
            "original_sentence": it["text"],
            "transliteration": transliterate_dev(it["text"]),
            "english_gloss": "NEEDS_NATIVE_GLOSS",
            "gloss_status": "untranslated_needs_native_speaker",
            "suspected_structure": cat,
            "suspected_verb": h["suspected_verb"],
            "suspected_subject": h["suspected_subject"],
            "suspected_object": h["suspected_object"],
            "suspected_recipient": h["suspected_recipient"],
            "case_markers_found": h["case_markers_found"],
            "ke_context_heuristic": h["ke_context_heuristic"],
            "suspected_word_order": h["suspected_word_order"],
            "chunk_sequence": h["chunk_sequence"],
            "uncertainty_flag": h["uncertainty_flag"],
            "uncertainty_notes": h["uncertainty_notes"],
            "license": LICENSE,
            "attribution": ATTRIBUTION,
        })

    master_rows = part1_rows + mp_rows
    master_fields = list(master_rows[0].keys())

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    master_path = OUT_DIR / "annotation_sheet_master.csv"
    with master_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=master_fields)
        w.writeheader()
        w.writerows(master_rows)

    # Create blind annotator sheets (shuffled Part 1, grouped Part 2 so minimal-pair comparisons work)
    blind_fields = [
        "sentence_id", "pair_id", "section", "original_sentence", "transliteration",
        "source_type", "source_location", "task_prompt",
        # Blank native-speaker judgment columns:
        "is_natural_bhojpuri_1to5",
        "is_hindi_influenced_yes_no_unsure",
        "agent_who_does_action",
        "patient_what_is_affected",
        "recipient_or_beneficiary",
        "ke_function",
        "word_order_label",
        "same_core_meaning_as_pair_a",
        "english_translation",
        "annotator_confidence",
        "comments_or_dialect_note",
    ]

    p1_shuffled = part1_rows[:]
    rng.shuffle(p1_shuffled)

    def make_blind(rows_ordered: list[dict]) -> list[dict]:
        out = []
        for r in rows_ordered:
            if r["section"] == "part1_corpus_sentences":
                prompt = "Judge naturalness, translate, identify agent/patient/recipient, ke function, and word order."
            else:
                prompt = f"Minimal pair {r['pair_id']} ({r['condition']}): judge naturalness, role assignment, and compare core meaning to {r['pair_id']}a."
            out.append({
                "sentence_id": r["sentence_id"],
                "pair_id": r["pair_id"],
                "section": r["section"],
                "original_sentence": r["original_sentence"],
                "transliteration": r["transliteration"],
                "source_type": r["source_type"],
                "source_location": r["source_location"],
                "task_prompt": prompt,
                "is_natural_bhojpuri_1to5": "",
                "is_hindi_influenced_yes_no_unsure": "",
                "agent_who_does_action": "",
                "patient_what_is_affected": "",
                "recipient_or_beneficiary": "",
                "ke_function": "",
                "word_order_label": "",
                "same_core_meaning_as_pair_a": "",
                "english_translation": "",
                "annotator_confidence": "",
                "comments_or_dialect_note": "",
            })
        return out

    # Give annotator 2 a different shuffle order of Part 1 to reduce order/fatigue bias
    p1_shuffled_2 = part1_rows[:]
    random.Random(99).shuffle(p1_shuffled_2)

    for fname, p1_ord in [("annotator_1_sheet.csv", p1_shuffled), ("annotator_2_sheet.csv", p1_shuffled_2)]:
        outp = OUT_DIR / fname
        with outp.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=blind_fields)
            w.writeheader()
            w.writerows(make_blind(p1_ord + mp_rows))

    # Summary stats
    cat_counts = Counter(r["category"] for r in master_rows)
    doc_counts = Counter(
        re.search(r"doc=(\d+)", r["source_location"]).group(1)
        for r in part1_rows
    )
    print(f"\nWrote {len(master_rows)} total rows ({len(part1_rows)} mined IIT-BHU + {len(mp_rows)} minimal-pair rows)")
    print("Category counts:", dict(cat_counts))
    print("IIT-BHU docs represented in Part 1:", len(doc_counts), dict(sorted(doc_counts.items(), key=lambda x: int(x[0]))))
    # Verify 0 exact duplicates in master
    dup_check = len(master_rows) - len({normalize_key(r["original_sentence"]) for r in master_rows})
    print("Exact normalized duplicates in master:", dup_check)
    print("\nSample mined rows (2 per category):")
    for cat in quotas:
        hits = [r for r in part1_rows if r["category"] == cat][:2]
        for h in hits:
            print(f"  [{h['sentence_id']} | {cat} | {h['source_location']}] {h['original_sentence']}  //  {h['transliteration']}")


if __name__ == "__main__":
    main()
