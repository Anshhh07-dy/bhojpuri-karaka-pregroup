# Classical & Quantum-Simulated Results: Hindi vs. Bhojpuri

Generated reproducibly by `qnlp/classical_and_sim_check.py` (6 seeds per family; pure-Python statevector simulator).

## 1. Classical Models (`ROLE_GT_ALL_INV` & `RSS`)

| Family | Case-aware | Bag-bind | Bag-add | Seq-RNN |
| --- | :---: | :---: | :---: | :---: |
| **HI-DAT** | 6/6 (RSS 0.8775) | 6/6 (RSS 0.2191) | 0/6 (RSS 0.0) | 1/6 (RSS -0.2081) |
| **BHO-DAT** | 6/6 (RSS 0.668) | 6/6 (RSS 0.4487) | 0/6 (RSS 0.0) | 0/6 (RSS -0.378) |
| **BHO-DUAL-KE** | 6/6 (RSS 0.8221) | 0/6 (RSS -0.0) | 0/6 (RSS 0.0) | 0/6 (RSS -0.1926) |
| **BHO-BARE-ANIM** | 6/6 (RSS 0.8596) | 0/6 (RSS 0.0) | 0/6 (RSS 0.0) | 1/6 (RSS -0.2175) |

> **Critical finding vs. Hindi preprint (arXiv:2612.30698v2):** In Hindi `HI-DAT`, `Bag-bind` passes `6/6` (matching the preprint's `48/48` claim). **In Bhojpuri `BHO-DUAL-KE` (`राम के भाई सोहन के किताब देलस` vs `सोहन के भाई राम के किताब देलस`) and `BHO-BARE-ANIM` (`मोहन सोहन देखलस`), `Bag-bind` collapses to `0/6` (exact tie, RSS = 0.0)!** Because both `राम` and `सोहन` bind to the *identical* token `के` (or zero marker), marker-bound bags lose who possesses `भाई` vs. who receives `किताब`. **Thus in Bhojpuri, unlike the Hindi benchmark, case-marker binding alone is insufficient — phrase structure / pregroup constituency IS needed!**

## 2. Simulated 4-Qubit Statevector Circuits (Exact & Finite-Shot)

| Family | Exact Pass | F(R,C) mean (range) | 512 shots (full/6; R/M/NR) | 1024 shots (full/6; R/M/NR) | 4096 shots (full/6; R/M/NR) |
| --- | :---: | :---: | :---: | :---: | :---: |
| **HI-DAT** | 6/6 | 0.5697 (0.0723–0.959826) | 6/6; 6/0/0 | 6/6; 6/0/0 | 6/6; 6/0/0 |
| **BHO-DAT** | 6/6 | 0.5697 (0.0723–0.959826) | 6/6; 6/0/0 | 6/6; 6/0/0 | 6/6; 6/0/0 |
| **BHO-DUAL-KE** | 6/6 | 0.2883 (0.0489–0.602443) | 6/6; 6/0/0 | 6/6; 6/0/0 | 6/6; 6/0/0 |
| **BHO-BARE-ANIM** | 6/6 | 0.2596 (0.0052–0.783711) | 6/6; 6/0/0 | 6/6; 6/0/0 | 6/6; 6/0/0 |

*Note:* No claim of quantum advantage is made. Untrained circuits inherit exact scrambling invariance from the pregroup derivation engine; finite-shot counts measure detection cost (`R`=Robust `D/SE>3`, `M`=Marginal `1–3`, `NR`=Not resolved `<1`). Note also that `BHO-BARE-ANIM` assumes an oracle role binding (`agent=मोहन`); without external disambiguation, the pregroup engine outputs 2 valid derivations rather than uniquely picking one.
