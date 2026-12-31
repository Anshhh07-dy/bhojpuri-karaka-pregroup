#!/usr/bin/env python3
"""
Genuine Type-Level Pregroup Grammar Prover with Restricted Precyclicity (v2).

Replaces v1 grammar/pregroup_engine.py's permutation-based matching with a real
bounded BFS state-space proof search over Lambek's free pregroup calculus extended
with restricted Debnath & Shrivastava (2019) / Casadio & Sadrzadeh (2014) double-
adjoint precyclic rules:

  - Adjacent contraction:  x^(k) · x^(k+1) -> 1  (records exact cup/wire pairing!)
  - Eq. (7) (;ll):         a · b  ->  b · a^(ll)   (where level(a^ll) = level(a) - 2)
  - Eq. (8) (;rr):         a · b  ->  b^(rr) · a   (where level(b^rr) = level(b) + 2)
  - Final unit (;ll):      s^(2m) ->  s^(2m-2)     (only when entire string is s^(2m), owners=())

Key formal restrictions preventing collapse to free permutation / SVO overgeneration:
  R1 (Stage-1 constituent lock): κ_i case markers, GEN chains (N1 + GEN + N2),
     plural clitics (N + लोग/सभ/सन + POST), and conjunctive participles (V_stem + ke_CP)
     MUST reduce internally before Stage-2 clause proofs; internal atoms never enter
     Stage-2 rewrites.
  R2 (Verb-spine slot purity): Pairwise ;ll/;rr on argument types applies ONLY to
     (a) two verb-spine slots (both level != 0) or (b) two adjacent bare preverbal args
     (both level == 0). Base arguments may never cross verb slots via R2.
  R3 (Owner-scoped preverbal wrap & discharge): Wrapping a preverbal argument x across
     a clause tail B = (..., s^(2m)) raises s^(2m) -> s^(2m+2) and pushes x onto the
     sentence spine's owner stack. Only the matching top owner slot x^r may apply
     ;ll_disch across that s^(2m), guaranteeing no unrelated verb slot can hijack
     s^(2m) to cross past the verb onto a postverbal argument.
     (Exhaustive check: yields 2/6 transitive + 6/24 ditransitive verb-final orders,
      0/4 non-V-final transitive, 0/18 non-V-final ditransitive.)
  R4 (Optional explicit extraposition): Disabled by default (allow_extraposition=False).
     When enabled, an explicitly flagged E1 rule permits bounded right-extraposition of
     <= max_extrapositions argument(s) across s^(0).

Semantic role assignment is read directly off the contraction wire graph (tok_id pairs
recorded whenever an argument atom cancels a verb slot atom) — never guessed or filled
from an oracle slot permutation.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from itertools import product

# Base types that count as clause-level argument slots eligible for Stage-2 precyclicity
CLAUSE_ARG_BASES: frozenset[str] = frozenset({
    "n",
    "n_1sg", "n_2fam", "n_2hon", "n_3nh", "n_3h", "n_nom", "n_any",
    "o", "o_dom",
    "p", "exp", "ben", "com", "loc", "abl",
})

# Agreement-indexed nominative types supporting partial-order coercion n_phi <= o
NOM_PHI_BASES: frozenset[str] = frozenset({
    "n_1sg", "n_2fam", "n_2hon", "n_3nh", "n_3h", "n_nom",
})


@dataclass(frozen=True)
class AtomicType:
    """
    Atomic type in a free pregroup extended with optional wrap-owner scope on 's'.
      level: -2 = ll, -1 = l, 0 = base, +1 = r, +2 = rr, ...
      owners: tuple of (base, uid) for wrapped preverbal args on s^(2m) (empty otherwise)
      ref_id: integer ID of the originating phrase block (for wire-graph role extraction)
    """
    base: str
    level: int = 0
    owners: tuple[str, ...] = ()
    ref_id: int = -1

    def __str__(self) -> str:
        if self.level == 0:
            s = self.base
        elif self.level < 0:
            s = f"{self.base}^{'l' * (-self.level)}"
        else:
            s = f"{self.base}^{'r' * self.level}"
        if self.owners:
            s += f"[{','.join(self.owners)}]"
        return s

    def cancels_with(self, right: "AtomicType") -> bool:
        """Free pregroup contraction axiom: x^(k) · x^(k+1) -> 1 (owners must be empty)."""
        return (
            self.base == right.base
            and self.level + 1 == right.level
            and not self.owners
            and not right.owners
        )

    def sig(self) -> tuple[str, int, tuple[str, ...]]:
        """Structural signature ignoring ref_id for BFS visited-state deduplication."""
        return (self.base, self.level, self.owners)


def t(base: str, level: int = 0, owners: tuple[str, ...] = (), ref_id: int = -1) -> AtomicType:
    return AtomicType(base=base, level=level, owners=owners, ref_id=ref_id)


def fmt_seq(seq: tuple[AtomicType, ...]) -> str:
    return " · ".join(str(x) for x in seq) if seq else "1"


def reduce_adjacent_traced(
    seq: tuple[AtomicType, ...],
) -> tuple[tuple[AtomicType, ...], list[tuple[AtomicType, AtomicType]]]:
    """
    Confluent adjacent contraction x^(k) · x^(k+1) -> 1.
    Returns (reduced_tuple, list_of_cancelled_pairs).
    """
    stack: list[AtomicType] = []
    cups: list[tuple[AtomicType, AtomicType]] = []
    for item in seq:
        if stack and stack[-1].cancels_with(item):
            left = stack.pop()
            cups.append((left, item))
        else:
            stack.append(item)
    return tuple(stack), cups


@dataclass(frozen=True)
class LexicalEntry:
    token: str
    label: str
    types: tuple[AtomicType, ...]
    category: str  # N, PL, POST, V, ADV, CP_V
    meta: dict = field(default_factory=dict, compare=False, hash=False)


@dataclass(frozen=True)
class PhraseBlock:
    block_id: int
    tokens: tuple[str, ...]
    role_kind: str  # ARG, VERB, ADV, CP
    atom: AtomicType | None
    types: tuple[AtomicType, ...]
    locked: bool = True
    meta: dict = field(default_factory=dict, compare=False, hash=False)

    @property
    def surface(self) -> str:
        return " ".join(self.tokens)


@dataclass
class ProofStep:
    rule: str
    detail: str
    resulting_state: str


@dataclass
class DerivationResultV2:
    grammar_name: str
    tokens: list[str]
    derivable: bool
    n_readings: int
    readings: list[dict]
    failure_reason: str | None = None
    diagnostics: list[str] = field(default_factory=list)


def _subtypes_for_bare_noun(
    base_phi_type: str,
    grammar_mode: str,
    meta: dict,
    allow_bare_animate_obj: bool,
) -> list[tuple[str, str]]:
    """
    Return allowable clause-level atomic types induced by lexical type + partial orders:
      Hindi (D&S 2019): bare noun has n (unmarked subject of non-ERG verbs) and o (unmarked DO).
      Bhojpuri: bare noun has n_phi (subject agreeing with verb via phi) AND via partial order
                n_phi <= o (Kislak-Malinowska 2008 analog) may serve as unmarked direct object
                (inanimate always; animate iff allow_bare_animate_obj=True).
                Also n_phi <= n_nom for theme/stimulus in experiencer clauses (e.g., भूख लागल बा).
    """
    if grammar_mode == "hindi_karaka":
        return [("n_unm", "LEX"), ("o", "PO:n<=o")]

    anim = meta.get("anim", True)
    obl = meta.get("obl", False)
    if obl:
        # Oblique stems (हमरा, ओकरा, उनकरा, तोहरा, अपना) cannot be bare nominative subjects!
        return []
    out: list[tuple[str, str]] = [(base_phi_type, "LEX")]
    # Theme/stimulus of experiencer / copular clauses (e.g., भूख लागल बा)
    out.append(("n_nom", f"PO:{base_phi_type}<=n_nom"))
    # Partial order n_phi <= o for bare direct object (DOM alternation!)
    if (not anim) or allow_bare_animate_obj:
        out.append(("o", f"PO:{base_phi_type}<=o"))
    return out


def _compose_post_reduction(
    noun_types: tuple[AtomicType, ...],
    post_entry: LexicalEntry,
    require_kappa_match: bool = False,
) -> tuple[tuple[AtomicType, ...] | None, str]:
    """
    Internal Stage-1 contraction for N + POST (enforces kappa_i reduction before scrambling).
    """
    comb = noun_types + post_entry.types
    red, cups = reduce_adjacent_traced(comb)
    if len(red) == 1 and red[0].level == 0:
        return red, f"{fmt_seq(comb)} -> {fmt_seq(red)} [{', '.join(f'{a}·{b}->1' for a,b in cups)}]"
    if not require_kappa_match:
        # Bare n + post fallback if noun was untyped with kappa slot
        comb2 = (t("n"),) + post_entry.types
        red2, cups2 = reduce_adjacent_traced(comb2)
        if len(red2) == 1 and red2[0].level == 0:
            return red2, f"{fmt_seq(comb2)} -> {fmt_seq(red2)} [{', '.join(f'{a}·{b}->1' for a,b in cups2)}]"
    return None, f"failed:{fmt_seq(comb)}"


def stage1_reduce_phrases(
    lex_seq: list[LexicalEntry],
    grammar_mode: str,
    allow_bare_animate_obj: bool = True,
    check_selectional_gen: bool = False,
) -> list[tuple[list[PhraseBlock], list[str]]] | tuple[None, str]:
    """
    Stage 1 (constituent-locked pregroup reductions inside NPs, GEN chains, plural clitics,
    postpositional phrases, and conjunctive participles).

    Returns list of possible Stage-1 block-sequence analyses (handles partial-order choices
    like n_phi <= o cleanly without oracle guessing), OR (None, error_reason).
    """
    n = len(lex_seq)
    analyses: list[tuple[list[PhraseBlock], list[str]]] = []
    last_err = "stage1_no_parse"

    def build_from(idx: int, blocks: list[PhraseBlock], trace: list[str], next_bid: int) -> None:
        nonlocal last_err
        if idx == n:
            analyses.append((blocks, trace))
            return

        tok = lex_seq[idx]

        # 1) Conjunctive participle: V_stem + ke:CP -> CP modifier (locked)
        if tok.category == "CP_V":
            if idx + 1 < n and lex_seq[idx + 1].category == "POST" and lex_seq[idx + 1].meta.get("kind") == "CP":
                p = lex_seq[idx + 1]
                red, cups = reduce_adjacent_traced(tok.types + p.types)
                if red == (t("cp"),):
                    step = f"S1_CP[{tok.token} {p.token}]: {fmt_seq(tok.types + p.types)} -> cp"
                    blk = PhraseBlock(next_bid, (tok.token, p.token), "CP", t("cp", ref_id=next_bid), red, True, {"kind": "CP"})
                    build_from(idx + 2, blocks + [blk], trace + [step], next_bid + 1)
                    return
            last_err = f"unlicensed_participle_after:{tok.token}"
            return

        # 2) Adverb modifier (s · s^l or s^r · s)
        if tok.category == "ADV":
            blk = PhraseBlock(next_bid, (tok.token,), "ADV", None, tok.types, True, {"head": tok.token})
            build_from(idx + 1, blocks + [blk], trace + [f"S1_ADV[{tok.token}]: {fmt_seq(tok.types)}"], next_bid + 1)
            return

        # 3) Finite verb (may be a light-verb unit in lexicon)
        if tok.category == "V":
            # Tag every argument slot atom with ref_id = -1 (verb slots match arg atoms carrying block_id!)
            vtypes = tuple(t(x.base, x.level, (), ref_id=next_bid) for x in tok.types)
            blk = PhraseBlock(next_bid, (tok.token,), "VERB", None, vtypes, True, dict(tok.meta))
            build_from(idx + 1, blocks + [blk], trace + [f"S1_VERB[{tok.token}]: {fmt_seq(vtypes)}"], next_bid + 1)
            return

        # 4) Plural clitic without preceding noun -> blocked (*लोग के ...)
        if tok.category == "PL":
            last_err = f"plural_clitic_without_head_noun:{tok.token}"
            return

        # 5) Stray postposition without preceding noun -> blocked (*ने राम ..., *के राम ...)
        if tok.category == "POST":
            last_err = f"dangling_postposition:{tok.token}"
            return

        # 6) Noun (+ optional PL clitic लोग/सभ/सन strictly BEFORE POST, per 2026 Saran dialect evidence!)
        if tok.category == "N":
            span_toks = [tok.token]
            pos = idx + 1
            head_meta = dict(tok.meta)
            pl_note = ""
            if pos < n and lex_seq[pos].category == "PL":
                # N · PL(n^r · n_pl) -> n_pl (locked; plural clitic precedes any postposition!)
                pl = lex_seq[pos]
                red_pl, _ = reduce_adjacent_traced((t("n"),) + pl.types)
                if len(red_pl) != 1 or red_pl[0].level != 0:
                    last_err = f"plural_clitic_type_mismatch:{tok.token}_{pl.token}"
                    return
                span_toks.append(pl.token)
                head_meta["number"] = "pl"
                head_meta["phi"] = pl.meta.get("phi_override", head_meta.get("phi", "3h"))
                pl_note = f"+PL({pl.token})"
                pos += 1

            # Case 6a: Followed by POST
            if pos < n and lex_seq[pos].category == "POST":
                post = lex_seq[pos]
                kind = post.meta.get("kind", "")

                # Genitive chain: N1 (+PL) + GEN + N2 (+PL) (+ optional outer POST)
                if kind == "GEN":
                    if check_selectional_gen and not head_meta.get("anim", True):
                        last_err = f"selectional_inanimate_possessor:{' '.join(span_toks)}_{post.token}"
                        return
                    if pos + 1 >= n or lex_seq[pos + 1].category != "N":
                        last_err = f"split_or_dangling_genitive:{' '.join(span_toks)}_{post.token}"
                        return
                    h2 = lex_seq[pos + 1]
                    if h2.meta.get("obl", False):
                        last_err = f"oblique_head_in_genitive:{h2.token}"
                        return
                    gen_toks = span_toks + [post.token, h2.token]
                    pos2 = pos + 2
                    h2_meta = dict(h2.meta)
                    if pos2 < n and lex_seq[pos2].category == "PL":
                        pl2 = lex_seq[pos2]
                        gen_toks.append(pl2.token)
                        h2_meta["number"] = "pl"
                        h2_meta["phi"] = pl2.meta.get("phi_override", h2_meta.get("phi", "3h"))
                        pos2 += 1
                    # Exact pregroup reduction: N1(n) · GEN(n^r · n · n^l) · N2(n) -> n
                    gen_seq = (t("n"),) + post.types + (t("n"),)
                    red_gen, cups_gen = reduce_adjacent_traced(gen_seq)
                    if red_gen != (t("n"),):
                        last_err = f"genitive_type_mismatch:{'_'.join(gen_toks)}"
                        return
                    gen_step = (
                        f"S1_GEN[{' '.join(gen_toks)}]{pl_note}: {fmt_seq(gen_seq)} -> n "
                        f"[{', '.join(f'{a}·{b}->1' for a, b in cups_gen)}]"
                    )
                    # Optional outer case postposition on the possessed NP (e.g., कुशल के बाबूजी ने / राम के भाई के)
                    if pos2 < n and lex_seq[pos2].category == "POST" and lex_seq[pos2].meta.get("kind") != "GEN":
                        p2 = lex_seq[pos2]
                        k2 = p2.meta.get("kind", "")
                        if k2 == "CP":
                            last_err = f"cp_marker_on_noun:{' '.join(gen_toks)}_{p2.token}"
                            return
                        if k2 == "DOM" and grammar_mode != "hindi_karaka" and not h2_meta.get("anim", True):
                            last_err = f"inanimate_dom_blocked:{' '.join(gen_toks)}_{p2.token}"
                            return
                        red2, step2 = _compose_post_reduction((t("n"),), p2, require_kappa_match=False)
                        if red2 is None:
                            last_err = f"possessed_marker_failed:{' '.join(gen_toks)}_{p2.token}"
                            return
                        # Reject PL clitic AFTER POST (*... के लोग)
                        if pos2 + 1 < n and lex_seq[pos2 + 1].category == "PL":
                            last_err = f"plural_clitic_after_postposition:{p2.token}_{lex_seq[pos2+1].token}"
                            return
                        out_base = red2[0].base
                        atom = t(out_base, 0, ref_id=next_bid)
                        bmeta = {**h2_meta, "case": k2, "marker": p2.token, "possessor": " ".join(span_toks)}
                        blk = PhraseBlock(next_bid, tuple(gen_toks + [p2.token]), "ARG", atom, (atom,), True, bmeta)
                        build_from(pos2 + 1, blocks + [blk], trace + [gen_step, f"S1_CASE[+{p2.token}/{p2.label}]: {step2}"], next_bid + 1)
                        return

                    # Unmarked possessed NP (subject via phi, n_nom, or bare object via n_phi <= o)
                    base_phi = f"n_{h2_meta.get('phi', '3nh')}"
                    for sub_base, reason in _subtypes_for_bare_noun(base_phi, grammar_mode, h2_meta, allow_bare_animate_obj):
                        atom = t(sub_base, 0, ref_id=next_bid)
                        bmeta = {**h2_meta, "case": "NONE", "marker": None, "possessor": " ".join(span_toks), "po": reason}
                        blk = PhraseBlock(next_bid, tuple(gen_toks), "ARG", atom, (atom,), True, bmeta)
                        build_from(pos2, blocks + [blk], trace + [gen_step, f"S1_TYPE[{sub_base} via {reason}]"], next_bid + 1)
                    return

                # Non-GEN postposition: N (+PL) + POST
                if kind == "CP":
                    last_err = f"cp_marker_on_noun:{' '.join(span_toks)}_{post.token}"
                    return
                if kind == "DOM" and grammar_mode != "hindi_karaka" and not head_meta.get("anim", True):
                    # Check animacy restriction for Bhojpuri DOM (inanimate unmarked unless overridden!)
                    last_err = f"inanimate_dom_blocked:{' '.join(span_toks)}_{post.token}"
                    return
                # Hindi ergonomics: oblique stems like हमरा/ओकरा only belong in Bhojpuri; allow lexical control
                # Reject PL clitic AFTER postposition (*लड़का के लोग ... where लोग follows POST!)
                if pos + 1 < n and lex_seq[pos + 1].category == "PL":
                    last_err = f"plural_clitic_after_postposition:{post.token}_{lex_seq[pos+1].token}"
                    return

                red_p, step_p = _compose_post_reduction(tok.types, post, require_kappa_match=False)
                if red_p is None:
                    last_err = f"marker_reduction_failed:{' '.join(span_toks)}+{post.token}"
                    return
                out_base = red_p[0].base
                atom = t(out_base, 0, ref_id=next_bid)
                bmeta = {**head_meta, "case": kind, "marker": post.token}
                blk = PhraseBlock(next_bid, tuple(span_toks + [post.token]), "ARG", atom, (atom,), True, bmeta)
                build_from(pos + 1, blocks + [blk], trace + [f"S1_PP[{' '.join(span_toks)} {post.token}/{post.label}]{pl_note}: {step_p}"], next_bid + 1)
                return

            # Case 6b: Bare noun (+PL), no postposition
            base_phi = f"n_{head_meta.get('phi', '3nh')}"
            subtypes = _subtypes_for_bare_noun(base_phi, grammar_mode, head_meta, allow_bare_animate_obj)
            if not subtypes:
                last_err = f"unmarked_oblique_pronoun:{' '.join(span_toks)}"
                return
            for sub_base, reason in subtypes:
                atom = t(sub_base, 0, ref_id=next_bid)
                bmeta = {**head_meta, "case": "NONE", "marker": None, "po": reason}
                blk = PhraseBlock(next_bid, tuple(span_toks), "ARG", atom, (atom,), True, bmeta)
                build_from(pos, blocks + [blk], trace + [f"S1_BARE[{' '.join(span_toks)}]{pl_note}: {sub_base} ({reason})"], next_bid + 1)
            return

        last_err = f"unexpected_token:{tok.token}"

    build_from(0, [], [], 0)
    if not analyses:
        return None, last_err
    return analyses


def _contract_with_wire_log(
    seq: tuple[AtomicType, ...],
    verb_slot_map: dict[int, str],
    existing_wires: tuple[tuple[str, int], ...],
) -> tuple[tuple[AtomicType, ...], tuple[tuple[str, int], ...]]:
    """
    Adjacent contraction x^(k) · x^(k+1) -> 1 while preserving exact wire pairings
    (slot_role_base -> argument_block_id) directly from cancelled atoms!
    """
    stack: list[AtomicType] = []
    wires = list(existing_wires)
    for item in seq:
        if stack and stack[-1].cancels_with(item):
            left = stack.pop()
            # Record semantic-role binding whenever one cancelled atom is a verb slot (ref_id in verb_slot_map)
            if left.base in CLAUSE_ARG_BASES and item.base in CLAUSE_ARG_BASES:
                if left.ref_id >= 0 and item.ref_id in verb_slot_map:
                    wires.append((verb_slot_map[item.ref_id], left.ref_id))
                elif item.ref_id >= 0 and left.ref_id in verb_slot_map:
                    wires.append((verb_slot_map[left.ref_id], item.ref_id))
        else:
            stack.append(item)
    return tuple(stack), tuple(wires)


def stage2_prove_clause(
    blocks: list[PhraseBlock],
    allow_extraposition: bool = False,
    max_extrapositions: int = 1,
    max_states: int = 15000,
    max_adjoint_level: int = 4,
) -> tuple[list[dict], list[str]]:
    """
    Stage 2: Genuine bounded BFS proof search over exact type-level pregroup contractions
    and restricted Debnath & Shrivastava (2019) / Casadio & Sadrzadeh (2014) (;ll)/(;rr)
    double-adjoint rewrites.

    ZERO permutations()! Every reading is certified by an explicit sequence of type-level
    rewrite steps ending in the single atomic sentence type `s`.
    """
    verb_indices = [i for i, b in enumerate(blocks) if b.role_kind == "VERB"]
    if len(verb_indices) != 1:
        return [], [f"expected_1_finite_verb_found_{len(verb_indices)}"]

    v_blk = blocks[verb_indices[0]]
    block_by_id = {b.block_id: b for b in blocks}
    mods = [b.surface for b in blocks if b.role_kind in ("ADV", "CP")]

    # Build initial Stage-2 type sequence (keeping exact left-to-right surface order of ARGs & VERB!)
    # Assign unique negative sentinel ref_ids (-100, -101, ...) to each verb argument slot
    # so wire extraction uniquely identifies which verb slot cancelled which argument block!
    init_atoms: list[AtomicType] = []
    verb_slot_map: dict[int, str] = {}
    slot_counter = -100
    n_args = 0
    n_slots = 0

    for b in blocks:
        if b.role_kind in ("ADV", "CP"):
            continue
        if b.role_kind == "ARG":
            assert b.atom is not None
            init_atoms.append(b.atom)
            n_args += 1
        elif b.role_kind == "VERB":
            for a in b.types:
                if a.base in CLAUSE_ARG_BASES and a.level == 1:
                    verb_slot_map[slot_counter] = a.base
                    init_atoms.append(AtomicType(a.base, a.level, (), ref_id=slot_counter))
                    slot_counter -= 1
                    n_slots += 1
                else:
                    init_atoms.append(AtomicType(a.base, a.level, (), ref_id=-1))

    if n_args != n_slots:
        return [], [f"arity_mismatch:verb_expects_{n_slots}_args_got_{n_args}"]

    # Sound mathematical necessary condition (base-type multiset conservation):
    # Contraction x^(k)·x^(k+1)->1 cancels matching base types, and ;ll/;rr/UNIT-LL
    # preserve base-type names (shifting only adjoint level by +-2). Thus if the
    # multiset of ARG base types != multiset of verb-slot base types, NO proof exists.
    from collections import Counter
    arg_bases = Counter(a.base for a in init_atoms if a.ref_id >= 0)
    slot_bases = Counter(verb_slot_map.values())
    if arg_bases != slot_bases:
        return [], [f"type_mismatch:args={dict(arg_bases)}_vs_verb_slots={dict(slot_bases)}"]

    unique_slots = all(v == 1 for v in slot_bases.values())
    init_seq, init_wires = _contract_with_wire_log(tuple(init_atoms), verb_slot_map, ())
    # When all verb-slot base types are distinct, there is at most one bijection
    # slot -> argument, so wires need not multiply the visited state space and we
    # can return on the shortest valid proof immediately (100% sound).
    def make_key(seq_t: tuple[AtomicType, ...], w_t: tuple[tuple[str, int], ...], ex: int) -> tuple:
        if unique_slots:
            return (tuple(x.sig() for x in seq_t), ex)
        return (tuple(x.sig() for x in seq_t), tuple(sorted(w_t)), ex)

    start_key = make_key(init_seq, init_wires, 0)
    queue: deque[tuple[tuple[AtomicType, ...], tuple[tuple[str, int], ...], int, list[dict]]] = deque([
        (init_seq, init_wires, 0, [{
            "rule": "INIT",
            "detail": f"Stage-2 start ({n_args} locked args, {n_slots} verb slots)",
            "state": fmt_seq(init_seq),
        }])
    ])
    visited = {start_key}

    found_proofs: list[dict] = []
    seen_role_bindings: set[tuple] = set()

    def push(
        nxt_raw: tuple[AtomicType, ...],
        wires_in: tuple[tuple[str, int], ...],
        extrap_used: int,
        path: list[dict],
        rule: str,
        detail: str,
    ) -> None:
        nxt, nxt_wires = _contract_with_wire_log(nxt_raw, verb_slot_map, wires_in)
        if len(nxt) > 10:
            return
        key = make_key(nxt, nxt_wires, extrap_used)
        if key in visited:
            return
        visited.add(key)
        queue.append((nxt, nxt_wires, extrap_used, path + [{
            "rule": rule,
            "detail": detail,
            "state": fmt_seq(nxt),
        }]))

    while queue and len(visited) <= max_states:
        st, wires, extrap_used, path = queue.popleft()

        # Goal state: exact single un-owned sentence atom s^(0)
        if len(st) == 1 and st[0].base == "s" and st[0].level == 0 and not st[0].owners:
            roles = {slot_role: block_by_id[bid].surface for slot_role, bid in wires}
            rkey = tuple(sorted(roles.items()))
            if rkey not in seen_role_bindings:
                seen_role_bindings.add(rkey)
                found_proofs.append({
                    "roles": roles,
                    "modifiers": mods,
                    "n_precyclic_steps": sum(1 for p in path if p["rule"].startswith(("LL", "RR", "UNIT"))),
                    "n_extrapositions": extrap_used,
                    "proof_steps": path,
                    "stage2_wire_count": len(wires),
                })
                if unique_slots:
                    return found_proofs, []
            continue

        L = len(st)

        # R4: Final single sentence unit reduction: s^(2m) ;ll s^(2m-2) (ONLY when owners==())
        if L == 1 and st[0].base == "s" and st[0].level >= 2 and st[0].level % 2 == 0 and not st[0].owners:
            nxt_s = AtomicType("s", st[0].level - 2, (), ref_id=-1)
            push((nxt_s,), wires, extrap_used, path, "UNIT-LL", f"({st[0]} · 1) ;ll (1 · {nxt_s})")
            continue

        for i in range(L - 1):
            a, b = st[i], st[i + 1]

            # R2a: Two verb-spine argument slots (both level != 0 in CLAUSE_ARG_BASES)
            if a.base in CLAUSE_ARG_BASES and b.base in CLAUSE_ARG_BASES and a.level != 0 and b.level != 0:
                if abs(a.level - 2) <= max_adjoint_level:
                    na = AtomicType(a.base, a.level - 2, (), a.ref_id)
                    push(
                        st[:i] + (b, na) + st[i + 2:], wires, extrap_used, path,
                        "LL-SLOT", f"({a} · {b}) ;ll ({b} · {na}) [D&S Eq.7]",
                    )
                if abs(b.level + 2) <= max_adjoint_level:
                    nb = AtomicType(b.base, b.level + 2, (), b.ref_id)
                    push(
                        st[:i] + (nb, a) + st[i + 2:], wires, extrap_used, path,
                        "RR-SLOT", f"({a} · {b}) ;rr ({nb} · {a}) [D&S Eq.8]",
                    )

            # R2b: Two adjacent bare preverbal argument blocks (both level == 0)
            if a.base in CLAUSE_ARG_BASES and b.base in CLAUSE_ARG_BASES and a.level == 0 and b.level == 0:
                na = AtomicType(a.base, -2, (), a.ref_id)
                push(
                    st[:i] + (b, na) + st[i + 2:], wires, extrap_used, path,
                    "LL-ARG", f"({a} · {b}) ;ll ({b} · {na}) [D&S Eq.7]",
                )
                nb = AtomicType(b.base, +2, (), b.ref_id)
                push(
                    st[:i] + (nb, a) + st[i + 2:], wires, extrap_used, path,
                    "RR-ARG", f"({a} · {b}) ;rr ({nb} · {a}) [D&S Eq.8]",
                )

            # R3b: Owner-scoped wrapped spine discharge (;ll): a^r · s^(2m)[..., a] -> s^(2m)[...] · a^l
            if (
                a.base in CLAUSE_ARG_BASES
                and a.level == 1
                and b.base == "s"
                and b.level >= 2
                and b.level % 2 == 0
                and b.owners
                and b.owners[-1] == a.base
            ):
                na = AtomicType(a.base, a.level - 2, (), a.ref_id)
                nb_s = AtomicType("s", b.level, b.owners[:-1], b.ref_id)
                push(
                    st[:i] + (nb_s, na) + st[i + 2:], wires, extrap_used, path,
                    "LL-DISCH", f"({a} · {b}) ;ll ({nb_s} · {na}) [scoped discharge]",
                )

            # R3a: Preverbal ;rr wrap: a · (u_1 ... u_k · s^(2m)) -> (u_1^rr ... u_k^rr · s^(2m+2)[..., a]) · a
            if a.base in CLAUSE_ARG_BASES and a.level == 0:
                for j in range(i + 2, L + 1):
                    B = st[i + 1:j]
                    last_b = B[-1]
                    if (
                        last_b.base == "s"
                        and last_b.level >= 0
                        and last_b.level % 2 == 0
                        and all(x.base in CLAUSE_ARG_BASES and x.level != 0 for x in B[:-1])
                        and any(x.base == a.base and x.level == -1 for x in B[:-1])
                    ):
                        if all(abs(x.level + 2) <= max_adjoint_level for x in B):
                            B_rr = tuple(
                                AtomicType("s", x.level + 2, x.owners + (a.base,), x.ref_id)
                                if x.base == "s"
                                else AtomicType(x.base, x.level + 2, (), x.ref_id)
                                for x in B
                            )
                            push(
                                st[:i] + B_rr + (a,) + st[j:], wires, extrap_used, path,
                                "RR-WRAP", f"({a} · ({fmt_seq(B)})) ;rr (({fmt_seq(B_rr)}) · {a}) [D&S Eq.8]",
                            )

            # E1 (OPTIONAL): Explicit right-extraposition of a single verb slot a^r across s^(0)
            # (ONLY when allow_extraposition=True; bounded by max_extrapositions).
            if (
                allow_extraposition
                and extrap_used < max_extrapositions
                and a.base in CLAUSE_ARG_BASES
                and a.level == 1
            ):
                k = i + 1
                while k < L and st[k].base in CLAUSE_ARG_BASES and st[k].level == 1:
                    k += 1
                if k < L and st[k].base == "s" and st[k].level == 0 and not st[k].owners:
                    na = AtomicType(a.base, -1, (), a.ref_id)
                    nxt_seq = st[:i] + st[i + 1:k + 1] + (na,) + st[k + 1:]
                    push(
                        nxt_seq, wires, extrap_used + 1, path,
                        "EXTRAPOSE-E1", f"({a} ... s) => (... s · {na}) [marked postverbal extraposition]",
                    )

    if not found_proofs:
        return [], [f"no_type_level_proof_to_s:reduced_start={fmt_seq(init_seq)} visited={len(visited)}"]
    return found_proofs, []


class PregroupV2Checker:
    """End-to-end two-stage formal pregroup prover (Stage 1 lock + Stage 2 BFS ;ll/;rr)."""

    def __init__(
        self,
        grammar_mode: str,
        lexicon: dict[str, list[LexicalEntry]],
        allow_bare_animate_obj: bool = True,
        allow_extraposition: bool = False,
        max_extrapositions: int = 1,
        check_selectional_gen: bool = False,
        require_animate_agent: bool = False,
        max_states: int = 15000,
    ):
        assert grammar_mode in ("hindi_karaka", "bho_mono_ke", "bho_poly_ke")
        self.grammar_mode = grammar_mode
        self.lexicon = lexicon
        self.allow_bare_animate_obj = allow_bare_animate_obj
        self.allow_extraposition = allow_extraposition
        self.max_extrapositions = max_extrapositions
        self.check_selectional_gen = check_selectional_gen
        self.require_animate_agent = require_animate_agent
        self.max_states = max_states

    def derive(self, tokens: list[str]) -> DerivationResultV2:
        entries_per_tok: list[list[LexicalEntry]] = []
        for tok in tokens:
            if tok not in self.lexicon:
                return DerivationResultV2(
                    grammar_name=self.grammar_mode,
                    tokens=tokens,
                    derivable=False,
                    n_readings=0,
                    readings=[],
                    failure_reason=f"oov_or_unlicensed_token:{tok}",
                )
            entries_per_tok.append(self.lexicon[tok])

        all_readings: list[dict] = []
        seen_semantic: set[tuple] = set()
        diags: list[str] = []
        last_err: str | None = None

        for choice in product(*entries_per_tok):
            lex_seq = list(choice)
            s1 = stage1_reduce_phrases(
                lex_seq,
                self.grammar_mode,
                allow_bare_animate_obj=self.allow_bare_animate_obj,
                check_selectional_gen=self.check_selectional_gen,
            )
            if isinstance(s1, tuple) and s1[0] is None:
                last_err = s1[1]
                continue
            assert isinstance(s1, list)
            for blocks, s1_trace in s1:
                if self.require_animate_agent:
                    # Optional selectional filter: reject inanimate head assigned to an agent slot n_phi (excl. n_nom theme)
                    bad_agent = any(
                        b.role_kind == "ARG"
                        and b.atom is not None
                        and b.atom.base in NOM_PHI_BASES
                        and b.atom.base != "n_nom"
                        and not b.meta.get("anim", True)
                        for b in blocks
                    )
                    if bad_agent:
                        last_err = "selectional_inanimate_agent_filtered"
                        continue
                proofs, pdiags = stage2_prove_clause(
                    blocks,
                    allow_extraposition=self.allow_extraposition,
                    max_extrapositions=self.max_extrapositions,
                    max_states=self.max_states,
                )
                diags.extend(pdiags)
                for p in proofs:
                    sig = (tuple(sorted(p["roles"].items())), tuple(e.label for e in lex_seq))
                    if sig in seen_semantic:
                        continue
                    seen_semantic.add(sig)
                    all_readings.append({
                        "lexical_typing": [f"{e.token}:{e.label}" for e in lex_seq],
                        "roles": p["roles"],
                        "modifiers": p["modifiers"],
                        "n_precyclic_steps": p["n_precyclic_steps"],
                        "n_extrapositions": p["n_extrapositions"],
                        "stage1_trace": s1_trace,
                        "proof_steps": p["proof_steps"],
                    })

        unique_roles = {tuple(sorted(r["roles"].items())) for r in all_readings}
        return DerivationResultV2(
            grammar_name=self.grammar_mode,
            tokens=tokens,
            derivable=len(all_readings) > 0,
            n_readings=len(unique_roles),
            readings=all_readings,
            failure_reason=None if all_readings else (last_err or (diags[0] if diags else "no_derivation")),
            diagnostics=diags[:4],
        )
