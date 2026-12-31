#!/usr/bin/env python3
"""
Mentor-auditable lexicons for v2 formal pregroup evaluation:
  - hindi_karaka: Debnath & Shrivastava (2019) Hindi kappa_i baseline
                  (includes D&S 2019 worked examples: गाना टीना ने गाया, किताब सीता को राम ने दी)
  - bho_mono_ke:  Naive Bhojpuri swap (drop 'ने', single-role 'के' = DOM/DAT only)
  - bho_poly_ke:  Bhojpuri-adapted NOM-ACC + phi-agreement + 5-way polymorphic 'के'
                  (GEN, DOM, DAT, EXP, CP) + plural clitics (लोग/सभ/सन) pre-POST + खातिर/बदे/ला + से

NOTE ON UNVALIDATED LEXICAL FEATURES:
  Agreement features on verbs like डंटनी (assigned phi="3h") and देखनीं (assigned phi="2hon")
  reflect provisional hypotheses pending native-speaker dialect adjudication across >=2 regions.
  No corpus test sentences were used to hand-tune held-out lexical entries.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

from grammar_v2.pregroup_v2 import LexicalEntry, t

# Core dev noun inventory (shared across grammars for fair controlled comparison)
CORE_NOUNS: dict[str, dict] = {
    "राम": {"phi": "3nh", "anim": True},
    "सीता": {"phi": "3nh", "anim": True},
    "टीना": {"phi": "3nh", "anim": True},
    "मोहन": {"phi": "3nh", "anim": True},
    "सोहन": {"phi": "3nh", "anim": True},
    "कुशल": {"phi": "3nh", "anim": True},
    "सरिता": {"phi": "3nh", "anim": True},
    "बाबूजी": {"phi": "3h", "anim": True},
    "बाप": {"phi": "3h", "anim": True},
    "भाई": {"phi": "3nh", "anim": True},
    "लड़का": {"phi": "3nh", "anim": True},
    "सुकन्या": {"phi": "3nh", "anim": True},
    "बच्चा": {"phi": "3nh", "anim": True},
    "गाना": {"phi": "3nh", "anim": False},
    "किताब": {"phi": "3nh", "anim": False},
    "चिट्ठी": {"phi": "3nh", "anim": False},
    "दूध": {"phi": "3nh", "anim": False},
    "पान": {"phi": "3nh", "anim": False},
    "बीड़ा": {"phi": "3nh", "anim": False},
    "भूख": {"phi": "3nh", "anim": False},
    "बात": {"phi": "3nh", "anim": False},
    "कंगाल": {"phi": "3nh", "anim": False},
    # Direct vs. oblique pronouns
    "हम": {"phi": "1sg", "anim": True},
    "हमरा": {"phi": "1sg", "anim": True, "obl": True},
    "हमनी": {"phi": "1pl", "anim": True, "obl": True},
    "ऊ": {"phi": "3h", "anim": True},
    "ओकरा": {"phi": "3nh", "anim": True, "obl": True},
    "उनकरा": {"phi": "3h", "anim": True, "obl": True},
    "रउआ": {"phi": "2hon", "anim": True},
    "मुझको": {"phi": "1sg", "anim": True, "obl": True},  # Hindi fused control (not in native Bho)
}

PLURAL_CLITICS: dict[str, dict] = {
    "लोग": {"phi_override": "3h"},
    "सभ": {"phi_override": "3h"},
    "सन": {"phi_override": "3h"},
}

ADVERBS = {"कल", "काल्हि", "आज", "आजु", "अब"}
CP_VERBS = {"लूटि", "बनठन", "भेज", "उठ"}


def build_lexicon_v2(grammar_mode: str, include_hindi_fused_pron: bool = False) -> dict[str, list[LexicalEntry]]:
    """Build transparent, strictly separated lexicons for each grammar variant."""
    lex: dict[str, list[LexicalEntry]] = {}

    def add(tok: str, entry: LexicalEntry) -> None:
        lex.setdefault(tok, []).append(entry)

    for w, meta in CORE_NOUNS.items():
        if w == "मुझको" and not (grammar_mode == "hindi_karaka" or include_hindi_fused_pron):
            continue
        if grammar_mode == "hindi_karaka":
            # Hindi nouns carry plain n (or n + kappa slots via postposition)
            add(w, LexicalEntry(w, "N", (t("n"),), "N", meta))
        else:
            add(w, LexicalEntry(w, f"N({meta['phi']})", (t("n"),), "N", meta))

    for adv in ADVERBS:
        add(adv, LexicalEntry(adv, "ADV(s·s^l)", (t("s"), t("s", -1)), "ADV", {}))
    for cv in CP_VERBS:
        add(cv, LexicalEntry(cv, "V_stem", (t("v_stem"),), "CP_V", {}))

    if grammar_mode == "hindi_karaka":
        # Debnath & Shrivastava (2019): 1-to-1 karaka markers using kappa_i
        # N(n) · ne(n^r · n_erg) -> n_erg;  Note: in D&S p.129 N is (n · kappa_1^l) and ne is (kappa_1).
        # Here we preserve kappa_1 explicitly via (n) · (n^r · n_erg) for uniform Stage-1 locking.
        add("ने", LexicalEntry("ने", "ne:κ1(ERG)", (t("n", 1), t("n")), "POST", {"kind": "ERG"}))
        add("को", LexicalEntry("को", "ko:κ4(DAT)", (t("n", 1), t("p")), "POST", {"kind": "DAT"}))
        add("को", LexicalEntry("को", "ko:κ2(DOM)", (t("n", 1), t("o")), "POST", {"kind": "DOM"}))
        add("का", LexicalEntry("का", "kā:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("के", LexicalEntry("के", "ke:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("की", LexicalEntry("की", "kī:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("से", LexicalEntry("से", "se:κ3(COM)", (t("n", 1), t("com")), "POST", {"kind": "COM"}))
        add("खातिर", LexicalEntry("खातिर", "khātir:κ4(BEN)", (t("n", 1), t("ben")), "POST", {"kind": "BEN"}))
        # D&S (2019) ERG2/DAT verb frames: require ergative 'n' (from 'ने')!
        for v in ("गाया", "देखा", "देखलस", "पढ़ा", "पढ़लस", "डंटनी", "थम्हवलन", "लेलस", "देखनी", "देखनीं"):
            add(v, LexicalEntry(v, "V_erg_trans", (t("o", 1), t("n", 1), t("s")), "V", {"frame": "ERG_TRANS"}))
        for v in ("दी", "दिया", "देलस", "देलन", "देनी"):
            add(v, LexicalEntry(v, "V_erg_ditrans", (t("o", 1), t("p", 1), t("n", 1), t("s")), "V", {"frame": "ERG_DITRANS"}))
        add("लागल_बा", LexicalEntry("लागल_बा", "V_exp", (t("n_unm", 1), t("p", 1), t("s")), "V", {"frame": "EXP"}))
        add("बात_कइलस", LexicalEntry("बात_कइलस", "V_com", (t("com", 1), t("n", 1), t("s")), "V", {"frame": "COM"}))
        add("बना_दिहलन_सऽ", LexicalEntry("बना_दिहलन_सऽ", "V_res_erg", (t("o", 1), t("n", 1), t("s")), "V", {"frame": "ERG_TRANS"}))
        return lex

    # --- Bhojpuri-adapted lexicons (NO 'ने', NO 'को', NO 'मुझको'!) ---
    for pl, pmeta in PLURAL_CLITICS.items():
        # Strictly selects bare n on left, yields n_pl before any postposition (2026 Saran dialect!)
        add(pl, LexicalEntry(pl, "PL(n^r·n)", (t("n", 1), t("n")), "PL", pmeta))

    add("से", LexicalEntry("से", "se:κ3(COM/INST/ABL)", (t("n", 1), t("com")), "POST", {"kind": "COM"}))
    for ben in ("खातिर", "बदे", "ला"):
        add(ben, LexicalEntry(ben, f"{ben}:BEN", (t("n", 1), t("ben")), "POST", {"kind": "BEN"}))

    if grammar_mode == "bho_mono_ke":
        # Naive adaptation: drop 'ने', map Hindi 'को' -> single-role 'के' (DOM/DAT only; NO GEN/EXP/CP!)
        add("के", LexicalEntry("के", "ke:DAT_ONLY", (t("n", 1), t("p")), "POST", {"kind": "DAT"}))
        add("के", LexicalEntry("के", "ke:DOM_ONLY", (t("n", 1), t("o")), "POST", {"kind": "DOM"}))
    else:
        # Bounded 5-way polymorphic Bhojpuri 'के' (GEN, DOM, DAT, EXP, CP)
        add("के", LexicalEntry("के", "ke:DOM(κ2)", (t("n", 1), t("o")), "POST", {"kind": "DOM"}))
        add("के", LexicalEntry("के", "ke:DAT(κ4)", (t("n", 1), t("p")), "POST", {"kind": "DAT"}))
        add("के", LexicalEntry("के", "ke:GEN(κ6)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("के", LexicalEntry("के", "ke:EXP", (t("n", 1), t("exp")), "POST", {"kind": "EXP"}))
        add("के", LexicalEntry("के", "ke:CP", (t("v_stem", 1), t("cp")), "POST", {"kind": "CP"}))

    # Bhojpuri finite verbs indexed by subject agreement phi (NO 'ने'!)
    add("पढ़लस", LexicalEntry("पढ़लस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देखलस", LexicalEntry("देखलस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देखलन", LexicalEntry("देखलन", "V_3h_trans", (t("o", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    # Provisional phi assignments flagged for native-speaker verification:
    add("देखनी", LexicalEntry("देखनी", "V_1sg_trans_dom", (t("o", 1), t("n_1sg", 1), t("s")), "V", {"phi": "1sg"}))
    add("देखनीं", LexicalEntry("देखनीं", "V_2hon_trans_dom", (t("o", 1), t("n_2hon", 1), t("s")), "V", {"phi": "2hon"}))
    add("डंटनी", LexicalEntry("डंटनी", "V_3h_trans_dom[prov]", (t("o", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h", "provisional": True}))
    add("थम्हवलन", LexicalEntry("थम्हवलन", "V_3h_trans", (t("o", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    # लेलस: plain transitive OR benefactive
    add("लेलस", LexicalEntry("लेलस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("लेलस", LexicalEntry("लेलस", "V_3nh_ben", (t("o", 1), t("ben", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    # Ditransitive 'give'
    add("देलस", LexicalEntry("देलस", "V_3nh_ditrans", (t("o", 1), t("p", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देलन", LexicalEntry("देलन", "V_3h_ditrans", (t("o", 1), t("p", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    add("देनी", LexicalEntry("देनी", "V_1sg_ditrans", (t("o", 1), t("p", 1), t("n_1sg", 1), t("s")), "V", {"phi": "1sg"}))
    # Experiencer predicate: भूख + हमरा के + लागल_बा (accepts either order via precyclicity!)
    add("लागल_बा", LexicalEntry("लागल_बा", "V_exp", (t("n_nom", 1), t("exp", 1), t("s")), "V", {"frame": "EXP"}))
    # Comitative light verb
    add("बात_कइलस", LexicalEntry("बात_कइलस", "V_3nh_com", (t("com", 1), t("n_3nh", 1), t("s")), "V", {"frame": "COM"}))
    # Pro-drop / 3pl resultative (e.g., MP-11a: हमरा के लूटि के कंगाल बना दिहलन सऽ)
    add("बना_दिहलन_सऽ", LexicalEntry("बना_दिहलन_सऽ", "V_3pl_res_prodrop", (t("o", 1), t("o", 1), t("s")), "V", {"frame": "RES_PRODROP"}))
    return lex
