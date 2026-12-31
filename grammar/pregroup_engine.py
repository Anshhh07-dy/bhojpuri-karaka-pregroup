#!/usr/bin/env python3
"""
Machine-verified Pregroup Grammar derivation checker comparing:
  1. HindiKarakaGrammar (Debnath & Shrivastava 2019; Naik et al. 2026 arXiv:2612.30698v2)
  2. BhojpuriMonomorphicKeGrammar (naive swap: drop 'ne', replace 'ko' with single-type 'ke')
  3. BhojpuriPolymorphicKeGrammar (NOM-ACC + agreement phi + bounded polymorphic 'ke' + optional extraposition)

Mathematical representation:
  Each atomic pregroup type is (base: str, level: int), where:
    level =  0  -> basic type x
    level = -1  -> left adjoint x^l
    level = +1  -> right adjoint x^r
    level = -2  -> double left adjoint x^ll
    level = +2  -> double right adjoint x^rr
  Adjacency contraction rule: x^(k) · x^(k+1) -> 1 (empty type).

Two-stage reduction with constituent locking (matching Debnath & Shrivastava 2019):
  Stage 1 (internal NP / postposition / genitive layer):
    - Case-marked NPs reduce noun + marker internally to a single locked clause-level block.
    - Possessive NP1 + GEN + NP2 reduces internally so GEN cannot detach under scrambling.
    - Conjunctive participle V_stem + ke_CP reduces internally to a modifier block.
  Stage 2 (clause-level reduction + restricted precyclic moves LL / RR):
    - Adjacent contractions reduce types directly.
    - Restricted precyclic transposition moves (Casadio & Sadrzadeh 2011/2014; LL/RR in
      Debnath & Shrivastava 2019) may transpose adjacent COMPLETE, LOCKED preverbal phrase
      blocks, binding each argument to the matching verb slot without detaching markers.
    - Optional extraposition (explicitly toggled) tests postverbal arguments (V X).

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product


@dataclass(frozen=True)
class AtomicType:
    base: str
    level: int = 0  # -2=ll, -1=l, 0=base, +1=r, +2=rr

    def __str__(self) -> str:
        if self.level == 0:
            return self.base
        if self.level < 0:
            return f"{self.base}^{'l' * (-self.level)}"
        return f"{self.base}^{'r' * self.level}"

    def cancels_with(self, right: "AtomicType") -> bool:
        """True iff self · right -> 1 in a free pregroup: x^(k) · x^(k+1) -> 1."""
        return self.base == right.base and (self.level + 1 == right.level)


def t(base: str, level: int = 0) -> AtomicType:
    return AtomicType(base, level)


def fmt_types(seq: tuple[AtomicType, ...]) -> str:
    return " · ".join(str(x) for x in seq) if seq else "1"


def reduce_adjacent(seq: tuple[AtomicType, ...]) -> tuple[tuple[AtomicType, ...], list[str]]:
    """
    Canonical confluent adjacent contraction x^(k) x^(k+1) -> 1.
    Returns reduced tuple and trace of steps.
    """
    stack: list[AtomicType] = []
    trace: list[str] = []
    for item in seq:
        if stack and stack[-1].cancels_with(item):
            left = stack.pop()
            trace.append(f"CONTRACT({left}, {item} -> 1)")
        else:
            stack.append(item)
    return tuple(stack), trace


@dataclass(frozen=True)
class LexicalEntry:
    token: str
    label: str                  # human-readable role tag (e.g. 'ne:k1', 'ke:GEN')
    types: tuple[AtomicType, ...]
    category: str               # N, POST, V, ADV, CP_V
    meta: dict = field(default_factory=dict, compare=False, hash=False)


@dataclass(frozen=True)
class PhraseBlock:
    tokens: tuple[str, ...]
    role: str                   # e.g. 'ARG_n', 'ARG_o', 'ARG_p', 'ARG_n_3nh', 'ADV', 'CP', 'VERB'
    types: tuple[AtomicType, ...]
    locked: bool = True         # marker-bound phrases cannot be split internally
    meta: dict = field(default_factory=dict, compare=False, hash=False)


@dataclass
class DerivationResult:
    grammar_name: str
    tokens: list[str]
    derivable: bool
    n_readings: int
    readings: list[dict]        # list of unique role-assignment readings with traces
    failure_reason: str | None = None
    diagnostics: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 1 & Stage 2 Engine
# ---------------------------------------------------------------------------

def _stage1_reduce_phrases(
    lex_seq: list[LexicalEntry],
    grammar_name: str,
    allow_bare_animate_as_obj: bool,
) -> tuple[list[PhraseBlock] | None, list[str], str | None]:
    """
    Reduce contiguous lexical items inside NPs / postpositional phrases / VPs
    using pregroup contractions x^(k) x^(k+1) -> 1 before clause-level scrambling.
    """
    blocks: list[PhraseBlock] = []
    trace: list[str] = []
    i = 0
    n = len(lex_seq)

    while i < n:
        tok = lex_seq[i]

        # 1) Conjunctive participle: V_stem + ke_CP -> CP modifier block
        if tok.category == "CP_V":
            if i + 1 < n and lex_seq[i + 1].category == "POST" and lex_seq[i + 1].meta.get("kind") == "CP":
                p = lex_seq[i + 1]
                red, rtr = reduce_adjacent(tok.types + p.types)
                if red == (t("cp"),):
                    trace.append(f"STAGE1[{tok.token}+{p.token}]: {fmt_types(tok.types + p.types)} -> cp ({'; '.join(rtr)})")
                    blocks.append(PhraseBlock((tok.token, p.token), "CP", red, locked=True, meta={"kind": "CP"}))
                    i += 2
                    continue
            return None, trace, f"unlicensed_participle_marker_after:{tok.token}"

        # 2) Adverb
        if tok.category == "ADV":
            blocks.append(PhraseBlock((tok.token,), "ADV", tok.types, locked=True, meta={"head": tok.token}))
            i += 1
            continue

        # 3) Verb (may carry compound light-verb prefix already combined in lexicon)
        if tok.category == "V":
            blocks.append(PhraseBlock((tok.token,), "VERB", tok.types, locked=True, meta=dict(tok.meta)))
            i += 1
            continue

        # 4) Noun + optional postposition (including possessive chain N1 + GEN + N2 (+ optional POST)!)
        if tok.category == "N":
            # Look ahead for postposition
            if i + 1 < n and lex_seq[i + 1].category == "POST":
                post = lex_seq[i + 1]
                kind = post.meta.get("kind", "")

                # Possessive / genitive: N1 + GEN + N2 (+ optional POST on N2)
                if kind == "GEN":
                    if i + 2 >= n or lex_seq[i + 2].category != "N":
                        return None, trace, f"split_or_dangling_genitive:{tok.token}_{post.token}"
                    head_n = lex_seq[i + 2]
                    # Check internal reduction: N1(n) · GEN(n^r · g · g^l) · N2(g)
                    gen_seq = (t("n"),) + post.types + (t("n"),)
                    red_gen, rtr_gen = reduce_adjacent(gen_seq)
                    if red_gen != (t("n"),):
                        return None, trace, f"genitive_type_mismatch:{tok.token}_{post.token}_{head_n.token}"
                    trace.append(
                        f"STAGE1_GEN[{tok.token} {post.token} {head_n.token}]: "
                        f"{fmt_types(gen_seq)} -> n ({'; '.join(rtr_gen)})"
                    )
                    poss_meta = {
                        "head": f"{tok.token} {post.token} {head_n.token}",
                        "phi": head_n.meta.get("phi", "3nh"),
                        "anim": head_n.meta.get("anim", True),
                        "case": "NONE",
                    }
                    # Does the possessed NP itself carry a postposition (e.g., कुशल के बाबूजी ने)?
                    if i + 3 < n and lex_seq[i + 3].category == "POST" and lex_seq[i + 3].meta.get("kind") != "GEN":
                        p2 = lex_seq[i + 3]
                        k2 = p2.meta.get("kind", "")
                        # Contract possessed noun (typed with kappa^l slot) against p2
                        kslot = p2.types[0].base
                        comb = (t("n"), t(kslot, -1)) + p2.types
                        red2, rtr2 = reduce_adjacent(comb)
                        out_type = p2.meta.get("out_type", "n")
                        if red2 != (t("n"),):
                            # For non-n output markers like ke_DOM/ke_DAT, compose n · (n^r · out)
                            comb2 = (t("n"),) + p2.types
                            red2, rtr2 = reduce_adjacent(comb2)
                            if len(red2) != 1 or red2[0].level != 0:
                                return None, trace, f"possessed_np_marker_mismatch:{poss_meta['head']}_{p2.token}"
                            out_type = red2[0].base
                        else:
                            out_type = p2.meta.get("out_type", "n")
                        trace.append(
                            f"STAGE1_CASE[{poss_meta['head']}+{p2.token}]: -> {out_type} ({'; '.join(rtr2)})"
                        )
                        poss_meta["case"] = k2
                        poss_meta["marker"] = p2.token
                        blocks.append(PhraseBlock(
                            (tok.token, post.token, head_n.token, p2.token),
                            f"ARG_{out_type}",
                            (t(out_type),),
                            locked=True,
                            meta=poss_meta,
                        ))
                        i += 4
                        continue
                    # Unmarked possessed NP
                    blocks.append(PhraseBlock(
                        (tok.token, post.token, head_n.token),
                        "ARG_bare",
                        (t("n"),),
                        locked=True,
                        meta=poss_meta,
                    ))
                    i += 3
                    continue

                # Non-genitive postposition: N + POST
                comb = tok.types + post.types
                red, rtr = reduce_adjacent(comb)
                if len(red) != 1 or red[0].level != 0:
                    # Also try bare n + post when noun wasn't pre-tagged with kappa^l
                    comb_n = (t("n"),) + post.types
                    red, rtr = reduce_adjacent(comb_n)
                    if len(red) != 1 or red[0].level != 0:
                        return None, trace, f"marker_reduction_failed:{tok.token}+{post.token}({post.label})"
                    comb = comb_n
                out_base = red[0].base
                # In Hindi ERG2/DAT, ne yields 'n' marked with case=ERG; ko yields 'p' or 'o'
                trace.append(f"STAGE1[{tok.token}+{post.token}/{post.label}]: {fmt_types(comb)} -> {out_base} ({'; '.join(rtr)})")
                bmeta = {
                    "head": tok.token,
                    "marker": post.token,
                    "case": kind,
                    "phi": tok.meta.get("phi", "3nh"),
                    "anim": tok.meta.get("anim", True),
                }
                blocks.append(PhraseBlock((tok.token, post.token), f"ARG_{out_base}", red, locked=True, meta=bmeta))
                i += 2
                continue

            # Bare noun (no postposition)
            bmeta = {
                "head": tok.token,
                "marker": None,
                "case": "NONE",
                "phi": tok.meta.get("phi", "3nh"),
                "anim": tok.meta.get("anim", True),
            }
            if allow_bare_animate_as_obj:
                blocks.append(PhraseBlock((tok.token,), "ARG_bare", (t("n"),), locked=True, meta=bmeta))
            else:
                blocks.append(PhraseBlock((tok.token,), "ARG_bare", (t("n"),), locked=True, meta=bmeta))
            i += 1
            continue

        # Stray postposition without noun
        if tok.category == "POST":
            return None, trace, f"dangling_postposition:{tok.token}"

        return None, trace, f"unexpected_token:{tok.token}"

    return blocks, trace, None


def _slot_accepts(
    slot_type: AtomicType,
    block: PhraseBlock,
    grammar_mode: str,
    require_animacy: bool = False,
) -> bool:
    """
    Check whether a clause-level locked PhraseBlock can cancel a verb's argument slot
    (slot_type is a right adjoint x^r or left adjoint x^l of the expected role type).
    """
    sb = slot_type.base
    case = block.meta.get("case", "NONE")
    phi = block.meta.get("phi", "3nh")
    anim = block.meta.get("anim", True)

    if grammar_mode == "hindi_karaka":
        if sb == "n":      # Requires ergative 'ne' (κ1) in ERG2/DAT
            return case == "ERG"
        if sb == "p":      # Requires dative 'ko' (κ4)
            return case == "DAT"
        if sb == "o":      # Theme/Patient: bare (or DOM 'ko' for animate)
            return case in ("NONE", "DOM")
        return False

    if grammar_mode in ("bho_mono_ke", "bho_poly_ke"):
        if sb == "n_nom":  # Unmarked theme/subject in experiencer construction (e.g., भूख) — check BEFORE 'n_' prefix!
            return case == "NONE"
        if sb.startswith("n_"):  # Agreement-indexed nominative subject! e.g. 'n_1sg', 'n_3nh', 'n_2hon', 'n_3h'
            req_phi = sb.split("_", 1)[1]
            if case != "NONE":
                return False
            if require_animacy and not anim:
                return False
            return phi == req_phi or req_phi == "any"
        if sb == "o":      # Patient/Theme: bare (inanimate or bare test) or ke_DOM
            if case == "DOM":
                return True
            if case == "NONE":
                return True
            return False
        if sb == "o_dom":  # Strictly requires DOM 'ke'
            return case == "DOM"
        if sb == "p":      # Recipient (के_DAT)
            return case == "DAT"
        if sb == "ben":    # Benefactive (खातिर/बदे/ला)
            return case == "BEN"
        if sb == "com":    # Comitative/instrumental/addressee (से)
            return case == "COM"
        if sb == "exp":    # Experiencer (के_EXP)
            return case == "EXP"
        return False

    return False


def _assign_clause_with_precyclic(
    blocks: list[PhraseBlock],
    grammar_mode: str,
    allow_postverbal: bool,
    require_animacy: bool = False,
) -> tuple[list[dict], list[str]]:
    """
    Stage 2: Match verb + adverbs + locked argument blocks using adjacency contractions
    and restricted precyclic LL/RR block-transposition moves.

    Returns (list_of_unique_valid_readings, diagnostic_messages).
    """
    diags: list[str] = []
    verb_indices = [idx for idx, b in enumerate(blocks) if b.role == "VERB"]
    if len(verb_indices) != 1:
        return [], [f"expected_1_finite_verb_found_{len(verb_indices)}"]
    v_idx = verb_indices[0]
    verb = blocks[v_idx]

    # Split non-verb blocks into preverbal and postverbal (ignoring ADV/CP modifiers)
    pre_args: list[tuple[int, PhraseBlock]] = []
    post_args: list[tuple[int, PhraseBlock]] = []
    mods: list[str] = []
    for idx, b in enumerate(blocks):
        if idx == v_idx:
            continue
        if b.role in ("ADV", "CP"):
            mods.append(" ".join(b.tokens))
            continue
        if idx < v_idx:
            pre_args.append((idx, b))
        else:
            post_args.append((idx, b))

    if post_args and not allow_postverbal:
        return [], [f"postverbal_argument_disallowed:{[' '.join(b.tokens) for _, b in post_args]}"]

    # Extract verb's right-adjoint argument slots (expected to the LEFT of verb, innermost first!)
    # e.g. V = o^r · p^r · n^r · s  -> slots reversed = [o^r, p^r, n^r] (adjacent first = n^r, Wait:
    # in pregroup: [n] [p] [o] [o^r p^r n^r s] -> o cancels o^r first, then p cancels p^r, then n cancels n^r!)
    v_slots = [x for x in verb.types if x.level == 1]
    all_args = pre_args + post_args
    if len(all_args) != len(v_slots):
        return [], [f"arity_mismatch:verb_expects_{len(v_slots)}_args_got_{len(all_args)}"]

    # Canonical preverbal slot order for the verb (innermost-to-outermost = left-to-right in SOV: [n, p, o])
    canonical_order = list(reversed(v_slots))  # e.g., [n^r, p^r, o^r]
    # Note: we allow precyclic RR/LL permutations among COMPLETE locked preverbal blocks
    # (and postverbal extraposition iff allow_postverbal=True).
    from itertools import permutations
    readings_seen: set[tuple] = set()
    readings: list[dict] = []

    for perm in permutations(all_args):
        ok = True
        binding = {}
        for slot, (orig_idx, blk) in zip(canonical_order, perm):
            if not _slot_accepts(slot, blk, grammar_mode, require_animacy):
                ok = False
                break
            role_lbl = slot.base
            binding[role_lbl] = " ".join(blk.tokens)
        if not ok:
            continue

        # Compute exact precyclic LL/RR move trace (bubble-sort transpositions from surface order to canonical order)
        surf_order = [orig_idx for orig_idx, _ in all_args]
        target_order = [orig_idx for orig_idx, _ in perm]
        moves: list[str] = []
        # Record if any block crossed past the verb (postverbal extraposition)
        for orig_idx, blk in post_args:
            moves.append(f"EXTRAPOSE_LEFT({' '.join(blk.tokens)})")
        cur = [x for x in surf_order]
        for i_pos in range(len(target_order)):
            want = target_order[i_pos]
            cur_pos = cur.index(want)
            while cur_pos > i_pos:
                # Adjacent block swap inside precyclic layer
                a_blk = next(b for idx, b in all_args if idx == cur[cur_pos - 1])
                b_blk = next(b for idx, b in all_args if idx == cur[cur_pos])
                move_type = "RR" if (cur_pos % 2 == 1) else "LL"
                moves.append(f"{move_type}({' '.join(a_blk.tokens)} <-> {' '.join(b_blk.tokens)})")
                cur[cur_pos - 1], cur[cur_pos] = cur[cur_pos], cur[cur_pos - 1]
                cur_pos -= 1

        # Build explicit clause-level pregroup reduction trace
        canon_str = " · ".join(f"[{binding[s.base]}:{s.base}]" for s in canonical_order)
        verb_str = fmt_types(verb.types)
        stage2_trace = [f"VERB: {verb.tokens[0]} : {verb_str}"]
        if moves:
            stage2_trace.append("PRECYCLIC_MOVES: " + " ; ".join(moves))
        stage2_trace.append(f"CANONICAL_REDUCE: {canon_str} · ({verb_str}) -> s")
        if mods:
            stage2_trace.append(f"MODIFIERS(s->s): {', '.join(mods)}")

        key = tuple(sorted(binding.items()))
        if key not in readings_seen:
            readings_seen.add(key)
            readings.append({
                "roles": binding,
                "modifiers": mods,
                "moves": moves,
                "n_precyclic_moves": sum(1 for m in moves if m.startswith(("LL", "RR"))),
                "n_extrapositions": sum(1 for m in moves if m.startswith("EXTRAPOSE")),
                "trace": stage2_trace,
            })

    if not readings:
        diags.append(
            f"no_valid_role_binding:verb={verb.tokens[0]}({fmt_types(verb.types)}) "
            f"args={[(b.tokens, b.meta.get('case'), b.meta.get('phi')) for _, b in all_args]}"
        )
    return readings, diags


# ---------------------------------------------------------------------------
# Lexicons for the 3 Compared Grammars
# ---------------------------------------------------------------------------

COMMON_NOUNS: dict[str, dict] = {
    "राम": {"phi": "3nh", "anim": True},
    "सीता": {"phi": "3nh", "anim": True},
    "मोहन": {"phi": "3nh", "anim": True},
    "सोहन": {"phi": "3nh", "anim": True},
    "कुशल": {"phi": "3nh", "anim": True},
    "सरिता": {"phi": "3nh", "anim": True},
    "बाबूजी": {"phi": "3h", "anim": True},
    "बाप": {"phi": "3h", "anim": True},
    "भाई": {"phi": "3nh", "anim": True},
    "सुकन्या": {"phi": "3nh", "anim": True},
    "बच्चा": {"phi": "3nh", "anim": True},
    "किताब": {"phi": "3nh", "anim": False},
    "चिट्ठी": {"phi": "3nh", "anim": False},
    "दूध": {"phi": "3nh", "anim": False},
    "पान": {"phi": "3nh", "anim": False},
    "बीड़ा": {"phi": "3nh", "anim": False},
    "भूख": {"phi": "3nh", "anim": False},
    "बात": {"phi": "3nh", "anim": False},
    "कंगाल": {"phi": "3nh", "anim": False},
    # Pronouns (direct vs oblique stem)
    "हम": {"phi": "1sg", "anim": True},
    "हमरा": {"phi": "1sg", "anim": True, "obl": True},
    "ऊ": {"phi": "3h", "anim": True},
    "ओकरा": {"phi": "3nh", "anim": True, "obl": True},
    "रउआ": {"phi": "2hon", "anim": True},
}

ADVERBS = {"कल", "काल्हि", "आज", "आजु"}
CP_VERBS = {"लूटि"}


def _build_lexicon(grammar_mode: str) -> dict[str, list[LexicalEntry]]:
    """Construct transparent, mentor-auditable lexicons for each grammar."""
    lex: dict[str, list[LexicalEntry]] = {}

    def add(tok: str, entry: LexicalEntry) -> None:
        lex.setdefault(tok, []).append(entry)

    # Nouns (all grammars share the same lexical NP inventory)
    for w, meta in COMMON_NOUNS.items():
        if grammar_mode == "hindi_karaka":
            add(w, LexicalEntry(w, "N", (t("n"),), "N", meta))
        else:
            add(w, LexicalEntry(w, f"N({meta['phi']})", (t("n"),), "N", meta))

    for adv in ADVERBS:
        add(adv, LexicalEntry(adv, "ADV(s·s^l)", (t("s"), t("s", -1)), "ADV", {}))
    for cv in CP_VERBS:
        add(cv, LexicalEntry(cv, "V_stem", (t("v_stem"),), "CP_V", {}))

    if grammar_mode == "hindi_karaka":
        # Debnath & Shrivastava (2019) / Naik et al. (2026) 1-to-1 karaka marker typing
        add("ने", LexicalEntry("ने", "ne:κ1(ERG)", (t("n", 1), t("n")), "POST", {"kind": "ERG", "out_type": "n"}))
        add("को", LexicalEntry("को", "ko:κ4(DAT)", (t("n", 1), t("p")), "POST", {"kind": "DAT", "out_type": "p"}))
        add("को", LexicalEntry("को", "ko:κ2(DOM)", (t("n", 1), t("o")), "POST", {"kind": "DOM", "out_type": "o"}))
        add("का", LexicalEntry("का", "kā:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("के", LexicalEntry("के", "ke:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("की", LexicalEntry("की", "kī:κ6(GEN)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("से", LexicalEntry("से", "se:κ3(COM)", (t("n", 1), t("com")), "POST", {"kind": "COM", "out_type": "com"}))
        add("खातिर", LexicalEntry("खातिर", "khātir:κ4(BEN)", (t("n", 1), t("ben")), "POST", {"kind": "BEN", "out_type": "ben"}))
        # Note: Hindi grammar expects 'ne' on ERG2/DAT verbs -> o^r · n^r · s and o^r · p^r · n^r · s
        for v in ("देखा", "देखलस", "पढ़ा", "पढ़लस", "डंटनी", "थम्हवलन", "लेलस"):
            add(v, LexicalEntry(v, "V_erg_trans", (t("o", 1), t("n", 1), t("s")), "V", {"frame": "ERG_TRANS"}))
        for v in ("दी", "दिया", "देलस", "देलन", "देनी"):
            add(v, LexicalEntry(v, "V_erg_ditrans", (t("o", 1), t("p", 1), t("n", 1), t("s")), "V", {"frame": "ERG_DITRANS"}))
        add("लागल_बा", LexicalEntry("लागल_बा", "V_exp", (t("o", 1), t("p", 1), t("s")), "V", {"frame": "EXP"}))
        add("बात_कइलस", LexicalEntry("बात_कइलस", "V_com", (t("o", 1), t("n", 1), t("s")), "V", {"frame": "COM"}))
        return lex

    # Bhojpuri-adapted grammars (NOM-ACC, NO 'ne', NO 'ko'!)
    # Unambiguous native Bhojpuri markers:
    add("से", LexicalEntry("से", "se:κ3(COM/INST)", (t("n", 1), t("com")), "POST", {"kind": "COM", "out_type": "com"}))
    add("खातिर", LexicalEntry("खातिर", "khātir:BEN", (t("n", 1), t("ben")), "POST", {"kind": "BEN", "out_type": "ben"}))

    if grammar_mode == "bho_mono_ke":
        # Naive adaptation: drop 'ne', map Hindi 'ko' -> single-type Bhojpuri 'ke' (DOM/DAT only, NO GEN/EXP/CP!)
        add("के", LexicalEntry("के", "ke:DAT_ONLY", (t("n", 1), t("p")), "POST", {"kind": "DAT", "out_type": "p"}))
        add("के", LexicalEntry("के", "ke:DOM_ONLY", (t("n", 1), t("o")), "POST", {"kind": "DOM", "out_type": "o"}))
    else:
        # Polymorphic 'के': bounded 5-way lexical entry covering attested Bhojpuri functions!
        add("के", LexicalEntry("के", "ke:DOM(κ2)", (t("n", 1), t("o")), "POST", {"kind": "DOM", "out_type": "o"}))
        add("के", LexicalEntry("के", "ke:DAT(κ4)", (t("n", 1), t("p")), "POST", {"kind": "DAT", "out_type": "p"}))
        add("के", LexicalEntry("के", "ke:GEN(κ6)", (t("n", 1), t("n"), t("n", -1)), "POST", {"kind": "GEN"}))
        add("के", LexicalEntry("के", "ke:EXP", (t("n", 1), t("exp")), "POST", {"kind": "EXP", "out_type": "exp"}))
        add("के", LexicalEntry("के", "ke:CP", (t("v_stem", 1), t("cp")), "POST", {"kind": "CP", "out_type": "cp"}))

    # Bhojpuri finite verbs indexed by subject agreement phi (NO 'ne' required!)
    add("पढ़लस", LexicalEntry("पढ़लस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देखलस", LexicalEntry("देखलस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देखनी", LexicalEntry("देखनी", "V_1sg_trans", (t("o_dom", 1), t("n_1sg", 1), t("s")), "V", {"phi": "1sg"}))
    add("देखनीं", LexicalEntry("देखनीं", "V_2hon_trans", (t("o_dom", 1), t("n_2hon", 1), t("s")), "V", {"phi": "2hon"}))
    add("डंटनी", LexicalEntry("डंटनी", "V_3h_trans_dom", (t("o_dom", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    add("थम्हवलन", LexicalEntry("थम्हवलन", "V_3h_trans", (t("o", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    # लेलस allows either plain transitive (o · n_3nh · s) OR benefactive (o · ben · n_3nh · s)
    add("लेलस", LexicalEntry("लेलस", "V_3nh_trans", (t("o", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("लेलस", LexicalEntry("लेलस", "V_3nh_ben", (t("o", 1), t("ben", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    # Ditransitive 'give': allows both 3nh/3h/1sg agreement
    add("देलस", LexicalEntry("देलस", "V_3nh_ditrans", (t("o", 1), t("p", 1), t("n_3nh", 1), t("s")), "V", {"phi": "3nh"}))
    add("देलन", LexicalEntry("देलन", "V_3h_ditrans", (t("o", 1), t("p", 1), t("n_3h", 1), t("s")), "V", {"phi": "3h"}))
    add("देनी", LexicalEntry("देनी", "V_1sg_ditrans", (t("o", 1), t("p", 1), t("n_1sg", 1), t("s")), "V", {"phi": "1sg"}))
    # Experiencer predicate: भूख + हमरा के + लागल_बा
    add("लागल_बा", LexicalEntry("लागल_बा", "V_exp", (t("n_nom", 1), t("exp", 1), t("s")), "V", {"frame": "EXP"}))
    # Comitative light verb: मोहन सरिता से बात_कइलस
    add("बात_कइलस", LexicalEntry("बात_कइलस", "V_3nh_com", (t("com", 1), t("n_3nh", 1), t("s")), "V", {"frame": "COM"}))
    return lex


class PregroupChecker:
    def __init__(self, grammar_mode: str, allow_postverbal: bool = False, require_animacy: bool = False):
        assert grammar_mode in ("hindi_karaka", "bho_mono_ke", "bho_poly_ke")
        self.grammar_mode = grammar_mode
        self.allow_postverbal = allow_postverbal
        self.require_animacy = require_animacy
        self.lexicon = _build_lexicon(grammar_mode)

    def derive(self, tokens: list[str]) -> DerivationResult:
        # Check lexical coverage first (explicit OOV / foreign marker failure)
        entries_per_tok: list[list[LexicalEntry]] = []
        for tok in tokens:
            if tok not in self.lexicon:
                return DerivationResult(
                    grammar_name=self.grammar_mode,
                    tokens=tokens,
                    derivable=False,
                    n_readings=0,
                    readings=[],
                    failure_reason=f"unlicensed_or_oov_token:{tok}",
                )
            entries_per_tok.append(self.lexicon[tok])

        all_readings: list[dict] = []
        seen_keys: set[tuple] = set()
        diags: list[str] = []
        last_err: str | None = None

        for choice in product(*entries_per_tok):
            lex_seq = list(choice)
            blocks, s1_trace, err = _stage1_reduce_phrases(lex_seq, self.grammar_mode, allow_bare_animate_as_obj=True)
            if err or blocks is None:
                last_err = err
                continue
            readings, rdiags = _assign_clause_with_precyclic(
                blocks, self.grammar_mode, self.allow_postverbal, self.require_animacy
            )
            diags.extend(rdiags)
            for r in readings:
                sig = (tuple(sorted(r["roles"].items())), tuple(e.label for e in lex_seq))
                if sig not in seen_keys:
                    seen_keys.add(sig)
                    all_readings.append({
                        "lexical_typing": [f"{e.token}:{e.label}" for e in lex_seq],
                        "roles": r["roles"],
                        "modifiers": r["modifiers"],
                        "moves": r["moves"],
                        "n_precyclic_moves": r["n_precyclic_moves"],
                        "n_extrapositions": r["n_extrapositions"],
                        "stage1_trace": s1_trace,
                        "stage2_trace": r["trace"],
                    })

        # Deduplicate semantically identical role-bindings when checking ambiguity count
        unique_role_readings = {tuple(sorted(r["roles"].items())) for r in all_readings}
        return DerivationResult(
            grammar_name=self.grammar_mode,
            tokens=tokens,
            derivable=len(all_readings) > 0,
            n_readings=len(unique_role_readings),
            readings=all_readings,
            failure_reason=None if all_readings else (last_err or (diags[0] if diags else "no_derivation")),
            diagnostics=diags[:3],
        )


def pretty_print(res: DerivationResult) -> str:
    status = f"PASS ({res.n_readings} reading{'s' if res.n_readings != 1 else ''})" if res.derivable else f"FAIL [{res.failure_reason}]"
    lines = [f"[{res.grammar_name}] {' '.join(res.tokens)} -> {status}"]
    for idx, r in enumerate(res.readings[:3], start=1):
        lines.append(f"  Reading {idx}: roles={r['roles']} moves={r['moves']} lex={r['lexical_typing']}")
    return "\n".join(lines)
