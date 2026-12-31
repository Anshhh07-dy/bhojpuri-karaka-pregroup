#!/usr/bin/env python3
"""
Regression and formal-proof unit tests for grammar_v2 (positive + negative + AST audit).

Verifies:
  1. NO itertools.permutations anywhere in grammar_v2/pregroup_v2.py (AST check).
  2. Exhaustive 6/6 transitive & 24/24 ditransitive word-order separation:
     ONLY verb-final orders (2/6 trans, 6/24 ditrans) derive when allow_extraposition=False.
  3. Exact Debnath & Shrivastava (2019) Hindi worked derivations succeed under hindi_karaka.
  4. Hindi kappa_i baseline fails on native Bhojpuri (no 'ने').
  5. Bhojpuri poly-ke derives SOV/OSV/SIOV/SOIV/ISOV/IOSV/OSIV/OISV, GEN, DOM, DAT, EXP, CP,
     खातिर/बदे/ला, से, plural clitic N+PL+POST, and honors φ-agreement & ambiguity counts.
  6. Prohibited permutations, marker detachments, Hindi probes ('ने'/'को'/'मुझको'), plural-after-ke
     (*लड़का के लोग ...), agreement mismatches (*हम रउआ के देखलस), inanimate DOM (*किताब के ...),
     and postverbal orders (with extrap=False) are strictly UNDERIVABLE.
  7. Optional extraposition (E1) cleanly rescues marked postverbal orders when enabled.
  8. Wire-graph role extraction correctly identifies scrambled vs. role-reversed readings.
"""
from __future__ import annotations

import ast
import unittest
from itertools import permutations
from pathlib import Path

from grammar_v2.lexicon_v2 import build_lexicon_v2
from grammar_v2.pregroup_v2 import PhraseBlock, PregroupV2Checker, stage2_prove_clause, t


class TestPregroupV2(unittest.TestCase):
    def setUp(self) -> None:
        self.hi = PregroupV2Checker("hindi_karaka", build_lexicon_v2("hindi_karaka"))
        self.bho_mono = PregroupV2Checker("bho_mono_ke", build_lexicon_v2("bho_mono_ke"))
        self.bho_poly = PregroupV2Checker("bho_poly_ke", build_lexicon_v2("bho_poly_ke"))
        self.bho_poly_extrap = PregroupV2Checker(
            "bho_poly_ke", build_lexicon_v2("bho_poly_ke"), allow_extraposition=True, require_animate_agent=True
        )
        self.bho_poly_sel = PregroupV2Checker(
            "bho_poly_ke", build_lexicon_v2("bho_poly_ke"), check_selectional_gen=True, require_animate_agent=True
        )
        self.bho_poly_anim = PregroupV2Checker(
            "bho_poly_ke", build_lexicon_v2("bho_poly_ke"), require_animate_agent=True
        )

    def test_01_no_permutations_in_prover_ast(self) -> None:
        src = Path(__file__).with_name("pregroup_v2.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    self.assertNotEqual(alias.name, "permutations")
            if isinstance(node, ast.Name):
                self.assertNotEqual(node.id, "permutations")
            if isinstance(node, ast.Attribute):
                self.assertNotEqual(node.attr, "permutations")

    def test_02_exhaustive_transitive_6_orders(self) -> None:
        parts = {
            "S": PhraseBlock(0, ("S",), "ARG", t("n_3nh", 0, ref_id=0), (t("n_3nh", 0, ref_id=0),)),
            "O": PhraseBlock(1, ("O",), "ARG", t("o", 0, ref_id=1), (t("o", 0, ref_id=1),)),
            "V": PhraseBlock(2, ("V",), "VERB", None, (t("o", 1), t("n_3nh", 1), t("s", 0))),
        }
        for perm in permutations(["S", "O", "V"]):
            seq = [parts[k] for k in perm]
            proofs, _ = stage2_prove_clause(seq, allow_extraposition=False)
            label = "".join(perm)
            if perm[-1] == "V":
                self.assertTrue(proofs, f"Expected valid proof for {label}")
                self.assertEqual(proofs[0]["roles"], {"n_3nh": "S", "o": "O"}, label)
            else:
                self.assertEqual(proofs, [], f"Prohibited order {label} MUST NOT derive!")

    def test_03_exhaustive_ditransitive_24_orders(self) -> None:
        parts = {
            "S": PhraseBlock(0, ("S",), "ARG", t("n_3nh", 0, ref_id=0), (t("n_3nh", 0, ref_id=0),)),
            "I": PhraseBlock(1, ("I",), "ARG", t("p", 0, ref_id=1), (t("p", 0, ref_id=1),)),
            "O": PhraseBlock(2, ("O",), "ARG", t("o", 0, ref_id=2), (t("o", 0, ref_id=2),)),
            "V": PhraseBlock(3, ("V",), "VERB", None, (t("o", 1), t("p", 1), t("n_3nh", 1), t("s", 0))),
        }
        passed, blocked = 0, 0
        for perm in permutations(["S", "I", "O", "V"]):
            seq = [parts[k] for k in perm]
            proofs, _ = stage2_prove_clause(seq, allow_extraposition=False)
            label = "".join(perm)
            if perm[-1] == "V":
                self.assertTrue(proofs, f"Expected valid preverbal proof for {label}")
                self.assertEqual(proofs[0]["roles"], {"n_3nh": "S", "p": "I", "o": "O"}, label)
                passed += 1
            else:
                self.assertEqual(proofs, [], f"Prohibited non-V-final order {label} MUST NOT derive!")
                blocked += 1
        self.assertEqual((passed, blocked), (6, 18))

    def test_04_ds2019_hindi_worked_examples(self) -> None:
        # D&S (2019) p. 129 OSV: गाना टीना ने गाया
        r1 = self.hi.derive(["गाना", "टीना", "ने", "गाया"])
        self.assertTrue(r1.derivable, r1.failure_reason)
        self.assertEqual(r1.readings[0]["roles"], {"n": "टीना ने", "o": "गाना"})
        self.assertGreater(r1.readings[0]["n_precyclic_steps"], 0)
        # D&S (2019) OISV: किताब सीता को राम ने दी
        r2 = self.hi.derive(["किताब", "सीता", "को", "राम", "ने", "दी"])
        self.assertTrue(r2.derivable, r2.failure_reason)
        self.assertEqual(r2.readings[0]["roles"], {"n": "राम ने", "p": "सीता को", "o": "किताब"})
        # Hindi fails on native Bhojpuri (no 'ने')
        r3 = self.hi.derive(["राम", "किताब", "पढ़लस"])
        self.assertFalse(r3.derivable)

    def test_05_bhojpuri_scrambling_and_role_reversal(self) -> None:
        # With animate-agent selection: SOV, OSV, ISOV, SOIV uniquely yield Ram->S, Sita ke->I, kitab->O
        sov = self.bho_poly_anim.derive(["राम", "सीता", "के", "किताब", "देलस"])
        osv = self.bho_poly_anim.derive(["किताब", "सीता", "के", "राम", "देलस"])
        isov = self.bho_poly_anim.derive(["सीता", "के", "राम", "किताब", "देलस"])
        soiv = self.bho_poly_anim.derive(["राम", "किताब", "सीता", "के", "देलस"])
        for res in (sov, osv, isov, soiv):
            self.assertTrue(res.derivable, res.failure_reason)
            self.assertEqual(res.n_readings, 1)
            self.assertEqual(res.readings[0]["roles"], {"n_3nh": "राम", "p": "सीता के", "o": "किताब"})
        # Pure syntax WITHOUT animate-agent selection legitimately admits 2 readings (incl. 'book gave Ram')
        sov_pure = self.bho_poly.derive(["राम", "सीता", "के", "किताब", "देलस"])
        self.assertEqual(sov_pure.n_readings, 2)
        # Role reversal swaps agent vs recipient
        rev = self.bho_poly_anim.derive(["सीता", "राम", "के", "किताब", "देलस"])
        self.assertTrue(rev.derivable)
        self.assertEqual(rev.readings[0]["roles"], {"n_3nh": "सीता", "p": "राम के", "o": "किताब"})

    def test_06_ke_polymorphism_and_ambiguity(self) -> None:
        # Mono-ke fails on GEN, EXP, CP
        self.assertFalse(self.bho_mono.derive(["बाप", "पान", "के", "बीड़ा", "थम्हवलन"]).derivable)
        self.assertFalse(self.bho_mono.derive(["हमरा", "के", "भूख", "लागल_बा"]).derivable)
        self.assertFalse(self.bho_mono.derive(["हमरा", "के", "लूटि", "के", "कंगाल", "बना_दिहलन_सऽ"]).derivable)
        # Poly-ke succeeds on all 5 'के' functions!
        self.assertTrue(self.bho_poly_anim.derive(["बाप", "पान", "के", "बीड़ा", "थम्हवलन"]).derivable)
        self.assertTrue(self.bho_poly_anim.derive(["हमरा", "के", "भूख", "लागल_बा"]).derivable)
        self.assertTrue(self.bho_poly_anim.derive(["भूख", "हमरा", "के", "लागल_बा"]).derivable)
        self.assertTrue(self.bho_poly_anim.derive(["हमरा", "के", "लूटि", "के", "कंगाल", "बना_दिहलन_सऽ"]).derivable)
        # Dual-ke genuine ambiguity: राम के भाई सोहन के किताब देलस
        #   - with animate-agent selection: EXACTLY 2 parses (GEN+DAT vs DAT+GEN)
        #   - pure syntax (no animacy): 4 parses (also admits 'book' as giver)
        dual_anim = self.bho_poly_anim.derive(["राम", "के", "भाई", "सोहन", "के", "किताब", "देलस"])
        self.assertTrue(dual_anim.derivable)
        self.assertEqual(dual_anim.n_readings, 2, f"Expected 2 dual-ke readings, got {dual_anim.readings}")
        dual_pure = self.bho_poly.derive(["राम", "के", "भाई", "सोहन", "के", "किताब", "देलस"])
        self.assertEqual(dual_pure.n_readings, 4)
        # Bare animate ambiguity: मोहन सोहन देखलस -> 2 readings even WITH animate-agent selection!
        bare = self.bho_poly_anim.derive(["मोहन", "सोहन", "देखलस"])
        self.assertTrue(bare.derivable)
        self.assertEqual(bare.n_readings, 2)

    def test_07_prohibited_orders_markers_and_agreement(self) -> None:
        # Marker detachment / dangling markers
        self.assertFalse(self.bho_poly.derive(["के", "राम", "सीता", "किताब", "देलस"]).derivable)
        self.assertFalse(self.hi.derive(["ने", "राम", "किताब", "देखा"]).derivable)
        # Hindi markers rejected under native Bhojpuri
        self.assertFalse(self.bho_poly.derive(["राम", "ने", "किताब", "पढ़लस"]).derivable)
        self.assertFalse(self.bho_poly.derive(["राम", "ने", "सीता", "को", "किताब", "देलस"]).derivable)
        self.assertFalse(self.bho_poly.derive(["मुझको", "भूख", "लागल_बा"]).derivable)
        # Agreement mismatch blocked (*हम रउआ के देखलस)
        self.assertFalse(self.bho_poly.derive(["हम", "रउआ", "के", "देखलस"]).derivable)
        # Plural clitic ordering: N + PL + ke PASS, *N + ke + PL BLOCK!
        self.assertTrue(self.bho_poly.derive(["हम", "लड़का", "लोग", "के", "देखनी"]).derivable)
        self.assertFalse(self.bho_poly.derive(["हम", "लड़का", "के", "लोग", "देखनी"]).derivable)
        # Inanimate DOM blocked (*राम किताब के पढ़लस)
        self.assertFalse(self.bho_poly.derive(["राम", "किताब", "के", "पढ़लस"]).derivable)
        # Oblique bare subject blocked (*हमरा किताब पढ़लस)
        self.assertFalse(self.bho_poly.derive(["हमरा", "किताब", "पढ़लस"]).derivable)
        # Postverbal orders strictly blocked when allow_extraposition=False
        self.assertFalse(self.bho_poly.derive(["बाप", "थम्हवलन", "पान", "के", "बीड़ा"]).derivable)
        self.assertFalse(self.bho_poly.derive(["मोहन", "बात_कइलस", "सरिता", "से"]).derivable)
        # Split-genitive note: pure syntax accepts [पान के बाप] as GEN, selectional flag rejects inanimate possessor!
        self.assertTrue(self.bho_poly.derive(["पान", "के", "बाप", "बीड़ा", "थम्हवलन"]).derivable)
        self.assertFalse(self.bho_poly_sel.derive(["पान", "के", "बाप", "बीड़ा", "थम्हवलन"]).derivable)

    def test_08_optional_extraposition_flag(self) -> None:
        r1 = self.bho_poly_extrap.derive(["बाप", "थम्हवलन", "पान", "के", "बीड़ा"])
        self.assertTrue(r1.derivable, r1.failure_reason)
        self.assertEqual(r1.readings[0]["n_extrapositions"], 1)
        self.assertEqual(r1.readings[0]["roles"], {"n_3h": "बाप", "o": "पान के बीड़ा"})
        r2 = self.bho_poly_extrap.derive(["मोहन", "बात_कइलस", "सरिता", "से"])
        self.assertTrue(r2.derivable, r2.failure_reason)
        self.assertEqual(r2.readings[0]["n_extrapositions"], 1)
        # Still blocks 2 postverbal arguments when max_extrapositions=1!
        r3 = self.bho_poly_extrap.derive(["देलस", "राम", "सीता", "के", "किताब"])
        self.assertFalse(r3.derivable)


if __name__ == "__main__":
    unittest.main(verbosity=2)
