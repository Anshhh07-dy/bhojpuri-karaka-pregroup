#!/usr/bin/env python3
"""
Unit/regression tests for Hindi vs. Bhojpuri pregroup grammar checkers.
Verifies:
  - Debnath & Shrivastava (2019) / Naik et al. (2026) Hindi ERG2 & DAT worked examples
  - Ungrammatical / split-constituent rejections
  - Exact failure modes when Hindi κ_i typing is transferred to Bhojpuri
  - Exact failure modes of naive monomorphic-ke Bhojpuri adaptation
  - Agreement enforcement, dual-ke resolution, and HONEST ambiguity reporting in polymorphic-ke Bhojpuri
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pregroup_engine import PregroupChecker


class TestPregroupGrammars(unittest.TestCase):
    def setUp(self) -> None:
        self.hi = PregroupChecker("hindi_karaka", allow_postverbal=False)
        self.bho_mono = PregroupChecker("bho_mono_ke", allow_postverbal=False)
        self.bho_poly = PregroupChecker("bho_poly_ke", allow_postverbal=False, require_animacy=False)
        self.bho_poly_anim = PregroupChecker("bho_poly_ke", allow_postverbal=False, require_animacy=True)
        self.bho_poly_ext = PregroupChecker("bho_poly_ke", allow_postverbal=True, require_animacy=True)

    # --- Hindi baseline (Debnath & Shrivastava 2019 / Naik et al. 2026) ---
    def test_hindi_erg2_and_scrambles(self) -> None:
        r_ref = self.hi.derive(["राम", "ने", "कल", "किताब", "देखा"])
        r_scr = self.hi.derive(["किताब", "कल", "राम", "ने", "देखा"])
        r_rev = self.hi.derive(["किताब", "ने", "कल", "राम", "देखा"])
        self.assertTrue(r_ref.derivable and r_ref.n_readings == 1)
        self.assertTrue(r_scr.derivable and r_scr.n_readings == 1)
        self.assertEqual(r_ref.readings[0]["roles"], r_scr.readings[0]["roles"])
        self.assertNotEqual(r_ref.readings[0]["roles"], r_rev.readings[0]["roles"])

    def test_hindi_dat_and_scrambles(self) -> None:
        r_ref = self.hi.derive(["राम", "ने", "सीता", "को", "किताब", "दी"])
        r_v3 = self.hi.derive(["किताब", "सीता", "को", "राम", "ने", "दी"])
        r_rev = self.hi.derive(["सीता", "ने", "राम", "को", "किताब", "दी"])
        self.assertTrue(r_ref.derivable and r_ref.n_readings == 1)
        self.assertTrue(r_v3.derivable and r_v3.n_readings == 1)
        self.assertEqual(r_ref.readings[0]["roles"], r_v3.readings[0]["roles"])
        self.assertNotEqual(r_ref.readings[0]["roles"], r_rev.readings[0]["roles"])
        self.assertGreater(r_v3.readings[0]["n_precyclic_moves"], 0)

    def test_hindi_rejects_detached_marker_and_split_genitive(self) -> None:
        self.assertFalse(self.hi.derive(["ने", "राम", "किताब", "देखा"]).derivable)
        self.assertFalse(self.hi.derive(["पान", "के", "बाप", "बीड़ा", "थम्हवलन"]).derivable)

    # --- Where Hindi κ_i FAILS on Bhojpuri ---
    def test_hindi_fails_on_native_bhojpuri(self) -> None:
        self.assertFalse(self.hi.derive(["राम", "किताब", "पढ़लस"]).derivable)
        self.assertFalse(self.hi.derive(["मोहन", "सोहन", "के", "देखलस"]).derivable)
        self.assertFalse(self.hi.derive(["राम", "सीता", "के", "किताब", "देलस"]).derivable)
        self.assertFalse(self.hi.derive(["कुशल", "के", "बाबूजी", "सरिता", "के", "डंटनी"]).derivable)

    # --- Monomorphic-ke fails on dual-ke, and misparses possessive-only sentence as DAT ---
    def test_mono_ke_fails_on_dual_ke_and_reinterprets_gen(self) -> None:
        self.assertTrue(self.bho_mono.derive(["राम", "सीता", "के", "किताब", "देलस"]).derivable)
        # Dual-ke (GEN + DOM) MUST fail without GEN type!
        self.assertFalse(self.bho_mono.derive(["कुशल", "के", "बाबूजी", "सरिता", "के", "डंटनी"]).derivable)
        # 'राम के भाई किताब देलस' passes mono-ke ONLY as scrambled DAT ('brother gave book to Ram')!
        r_m = self.bho_mono.derive(["राम", "के", "भाई", "किताब", "देलस"])
        self.assertTrue(r_m.derivable)
        self.assertEqual(r_m.readings[0]["roles"]["p"], "राम के")

    # --- Polymorphic-ke Bhojpuri: ambiguity WITHOUT animacy vs disambiguation WITH animacy ---
    def test_bho_poly_core_scrambling_and_role_reversal(self) -> None:
        # Without animacy, bare book & bare Ram both pass Agent slot -> 2 readings!
        r_no_anim = self.bho_poly.derive(["राम", "सीता", "के", "किताब", "देलस"])
        self.assertTrue(r_no_anim.derivable and r_no_anim.n_readings == 2)
        # With animacy selection on Agent, uniquely resolves to 1 reading!
        r_ref = self.bho_poly_anim.derive(["राम", "सीता", "के", "किताब", "देलस"])
        r_scr = self.bho_poly_anim.derive(["किताब", "सीता", "के", "राम", "देलस"])
        r_rev = self.bho_poly_anim.derive(["सीता", "राम", "के", "किताब", "देलस"])
        self.assertTrue(r_ref.derivable and r_ref.n_readings == 1)
        self.assertTrue(r_scr.derivable and r_scr.n_readings == 1)
        self.assertEqual(r_ref.readings[0]["roles"], r_scr.readings[0]["roles"])
        self.assertNotEqual(r_ref.readings[0]["roles"], r_rev.readings[0]["roles"])

    def test_bho_poly_dual_ke_and_marker_lock(self) -> None:
        r = self.bho_poly_anim.derive(["कुशल", "के", "बाबूजी", "सरिता", "के", "डंटनी"])
        self.assertTrue(r.derivable and r_ref_ok(r))
        self.assertEqual(r.readings[0]["roles"]["n_3h"], "कुशल के बाबूजी")
        self.assertEqual(r.readings[0]["roles"]["o_dom"], "सरिता के")
        # Detached postposition MUST fail
        self.assertFalse(self.bho_poly_anim.derive(["के", "बाप", "पान", "बीड़ा", "थम्हवलन"]).derivable)
        # Surprising discovery: 'पान के बाप बीड़ा थम्हवलन' is SYNTACTICALLY derivable as "[paan's father] handed over [paan-leaf]"!
        r_syn = self.bho_poly_anim.derive(["पान", "के", "बाप", "बीड़ा", "थम्हवलन"])
        self.assertTrue(r_syn.derivable)
        self.assertEqual(r_syn.readings[0]["roles"]["n_3h"], "पान के बाप")

    def test_bho_poly_rejects_hindi_ne_ko_and_agr_mismatch(self) -> None:
        self.assertFalse(self.bho_poly_anim.derive(["राम", "ने", "सीता", "को", "किताब", "देलस"]).derivable)
        self.assertFalse(self.bho_poly_anim.derive(["राम", "ने", "किताब", "पढ़लस"]).derivable)
        # Agreement mismatch: 1sg हम + 3nh देखलस
        self.assertFalse(self.bho_poly_anim.derive(["हम", "रउआ", "के", "देखलस"]).derivable)
        # Agreement match: 1sg हम + 1sg देखनी & 2hon रउआ + 2hon देखनीं
        self.assertTrue(self.bho_poly_anim.derive(["हम", "रउआ", "के", "देखनी"]).derivable)
        self.assertTrue(self.bho_poly_anim.derive(["रउआ", "हमरा", "के", "देखनीं"]).derivable)

    def test_bho_poly_exposes_honest_ambiguities(self) -> None:
        # Two unmarked animates remain ambiguous EVEN WITH animacy constraint!
        r_unm = self.bho_poly_anim.derive(["मोहन", "सोहन", "देखलस"])
        self.assertTrue(r_unm.derivable)
        self.assertEqual(r_unm.n_readings, 2)
        # 'राम के भाई किताब देलस' with strictly ditransitive देलस forces scrambled DAT reading ('brother gave book to Ram')
        r_dat = self.bho_poly_anim.derive(["राम", "के", "भाई", "किताब", "देलस"])
        self.assertTrue(r_dat.derivable and r_dat.n_readings == 1)
        self.assertEqual(r_dat.readings[0]["roles"]["p"], "राम के")
        self.assertEqual(r_dat.readings[0]["roles"]["n_3nh"], "भाई")

    def test_postverbal_requires_extraposition(self) -> None:
        sent = ["बाप", "थम्हवलन", "पान", "के", "बीड़ा"]
        self.assertFalse(self.bho_poly_anim.derive(sent).derivable)
        r_ext = self.bho_poly_ext.derive(sent)
        self.assertTrue(r_ext.derivable)
        self.assertGreater(r_ext.readings[0]["n_extrapositions"], 0)


def r_ref_ok(r) -> bool:
    return r.n_readings == 1


if __name__ == "__main__":
    unittest.main(verbosity=2)
