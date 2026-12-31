#!/usr/bin/env python3
"""
Inter-annotator agreement (IAA) calculator for two completed Bhojpuri annotation CSVs.

Computes:
  - Observed percent agreement (P_o)
  - Unweighted Cohen's kappa (categorical columns)
  - Quadratic weighted Cohen's kappa + MAE + within-1 agreement (1-5 ordinal column)
  - PABAK (Prevalence-Adjusted Bias-Adjusted Kappa) to guard against skewed-prevalence paradox
  - Overall and stratified breakdowns (part1_corpus_sentences vs part2_minimal_pairs)
  - Disagreement CSV for post-annotation adjudication

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

CATEGORICAL_COLS = [
    "is_hindi_influenced_yes_no_unsure",
    "ke_function",
    "word_order_label",
    "same_core_meaning_as_pair_a",
    "agent_who_does_action",
    "patient_what_is_affected",
    "recipient_or_beneficiary",
    "annotator_confidence",
]
ORDINAL_COL = "is_natural_bhojpuri_1to5"


def norm_label(val: str | None) -> str:
    if val is None:
        return ""
    s = re.sub(r"\s+", " ", val.strip().lower())
    return s


def cohens_kappa(y1: list[str], y2: list[str]) -> dict:
    assert len(y1) == len(y2)
    pairs = [(a, b) for a, b in zip(y1, y2) if a != "" and b != ""]
    n = len(pairs)
    if n == 0:
        return {"n": 0, "po": None, "pe": None, "kappa": None, "pabak": None, "n_labels": 0}
    c1 = Counter(a for a, _ in pairs)
    c2 = Counter(b for _, b in pairs)
    labels = sorted(set(c1.keys()) | set(c2.keys()))
    k = len(labels)
    agree = sum(1 for a, b in pairs if a == b)
    po = agree / n
    pe = sum((c1[l] / n) * (c2[l] / n) for l in labels)
    if abs(1.0 - pe) < 1e-12:
        kappa = 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    else:
        kappa = (po - pe) / (1.0 - pe)
    # Generalized k-category PABAK (Byrt et al. 1993 binary; Brennan-Prediger for k>=2)
    pabak = ((k * po) - 1.0) / (k - 1.0) if k >= 2 else 1.0
    return {
        "n": n,
        "po": round(po, 4),
        "pe": round(pe, 4),
        "kappa": round(kappa, 4),
        "pabak_or_bp": round(pabak, 4),
        "n_labels": k,
    }


def quadratic_weighted_kappa(y1: list[str], y2: list[str], min_val: int = 1, max_val: int = 5) -> dict:
    pairs = []
    for a, b in zip(y1, y2):
        try:
            ia, ib = int(float(a)), int(float(b))
            if min_val <= ia <= max_val and min_val <= ib <= max_val:
                pairs.append((ia, ib))
        except (ValueError, TypeError):
            continue
    n = len(pairs)
    if n == 0:
        return {"n": 0, "exact_po": None, "within_1": None, "mae": None, "qwk": None}
    k = max_val - min_val + 1
    obs = [[0.0] * k for _ in range(k)]
    h1 = [0.0] * k
    h2 = [0.0] * k
    for a, b in pairs:
        i, j = a - min_val, b - min_val
        obs[i][j] += 1.0
        h1[i] += 1.0
        h2[j] += 1.0
    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            w = ((i - j) ** 2) / ((k - 1) ** 2)
            exp_ij = (h1[i] * h2[j]) / n
            num += w * obs[i][j]
            den += w * exp_ij
    qwk = 1.0 if abs(den) < 1e-12 else (1.0 - num / den)
    exact = sum(1 for a, b in pairs if a == b) / n
    within1 = sum(1 for a, b in pairs if abs(a - b) <= 1) / n
    mae = sum(abs(a - b) for a, b in pairs) / n
    return {
        "n": n,
        "exact_po": round(exact, 4),
        "within_1": round(within1, 4),
        "mae": round(mae, 4),
        "qwk": round(qwk, 4),
    }


def load_csv(path: Path) -> dict[str, dict]:
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            sid = r["sentence_id"].strip()
            if sid:
                rows[sid] = r
    return rows


def run_report(a1_path: Path, a2_path: Path, out_dir: Path) -> dict:
    r1 = load_csv(a1_path)
    r2 = load_csv(a2_path)
    common = sorted(set(r1.keys()) & set(r2.keys()))
    if not common:
        raise ValueError("No overlapping sentence_id values found between CSVs.")

    sections = ["ALL", "part1_corpus_sentences", "part2_minimal_pairs"]
    results: dict = {"n_common": len(common), "sections": {}}

    for sec in sections:
        ids = [i for i in common if sec == "ALL" or r1[i].get("section", "") == sec]
        sec_res: dict = {"n_rows": len(ids), "categorical": {}, "ordinal": {}}
        for col in CATEGORICAL_COLS:
            y1 = [norm_label(r1[i].get(col, "")) for i in ids]
            y2 = [norm_label(r2[i].get(col, "")) for i in ids]
            sec_res["categorical"][col] = cohens_kappa(y1, y2)
        oy1 = [r1[i].get(ORDINAL_COL, "").strip() for i in ids]
        oy2 = [r2[i].get(ORDINAL_COL, "").strip() for i in ids]
        sec_res["ordinal"][ORDINAL_COL] = quadratic_weighted_kappa(oy1, oy2)
        results["sections"][sec] = sec_res

    # Collect disagreements for adjudication
    disagreements = []
    check_cols = [ORDINAL_COL] + CATEGORICAL_COLS
    for sid in common:
        diffs = []
        for col in check_cols:
            v1 = norm_label(r1[sid].get(col, ""))
            v2 = norm_label(r2[sid].get(col, ""))
            if v1 != "" and v2 != "" and v1 != v2:
                diffs.append(f"{col}: A1={v1} vs A2={v2}")
        if diffs:
            disagreements.append({
                "sentence_id": sid,
                "section": r1[sid].get("section", ""),
                "original_sentence": r1[sid].get("original_sentence", ""),
                "n_disagreements": len(diffs),
                "details": " | ".join(diffs),
                "adjudicated_note": "",
            })

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "iaa_report.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out_dir / "disagreements.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sentence_id", "section", "original_sentence", "n_disagreements", "details", "adjudicated_note"])
        w.writeheader()
        w.writerows(disagreements)

    # Render concise Markdown table
    md = ["# Inter-Annotator Agreement Report", "", f"Overlapping items: **{len(common)}** | Items with >=1 disagreement: **{len(disagreements)}**", ""]
    for sec in sections:
        sr = results["sections"][sec]
        md += [f"## Section: `{sec}` (n={sr['n_rows']})", ""]
        ord_m = sr["ordinal"][ORDINAL_COL]
        md += [
            f"- **`{ORDINAL_COL}`**: n={ord_m['n']}, QWK={ord_m['qwk']}, exact={ord_m['exact_po']}, within±1={ord_m['within_1']}, MAE={ord_m['mae']}",
            "",
            "| Field | n | Observed P_o | Chance P_e | Cohen's κ | BP/PABAK | # Labels |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for col, m in sr["categorical"].items():
            md.append(f"| `{col}` | {m['n']} | {m['po']} | {m['pe']} | {m['kappa']} | {m['pabak_or_bp']} | {m['n_labels']} |")
        md.append("")
    (out_dir / "iaa_report.md").write_text("\n".join(md), encoding="utf-8")
    return results


def self_test() -> None:
    # 1. Perfect agreement
    m1 = cohens_kappa(["a", "b", "a", "c"], ["a", "b", "a", "c"])
    assert m1["kappa"] == 1.0 and m1["po"] == 1.0, m1
    # 2. Textbook Cohen's kappa ( Landis/Wikipedia example: 20+5 / 10+15 -> po=0.70, pe=0.50, kappa=0.40 )
    y1 = ["y"] * 25 + ["n"] * 25
    y2 = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    m2 = cohens_kappa(y1, y2)
    assert math.isclose(m2["po"], 0.70, abs_tol=1e-4), m2
    assert math.isclose(m2["pe"], 0.50, abs_tol=1e-4), m2
    assert math.isclose(m2["kappa"], 0.40, abs_tol=1e-4), m2
    assert math.isclose(m2["pabak_or_bp"], 0.40, abs_tol=1e-4), m2
    # 3. Kappa paradox (high agreement, skewed prevalence)
    y1s = ["no"] * 90 + ["yes"] * 10
    y2s = ["no"] * 88 + ["yes"] * 2 + ["no"] * 8 + ["yes"] * 2
    ms = cohens_kappa(y1s, y2s)
    assert ms["po"] == 0.90 and ms["kappa"] < 0.25 and ms["pabak_or_bp"] == 0.80, ms
    # 4. Quadratic weighted kappa
    q_perf = quadratic_weighted_kappa(["1", "2", "3", "4", "5"], ["1", "2", "3", "4", "5"])
    assert q_perf["qwk"] == 1.0 and q_perf["mae"] == 0.0, q_perf
    q_off = quadratic_weighted_kappa(["1", "2", "3", "4", "5"], ["2", "3", "4", "5", "4"])
    assert 0.5 < q_off["qwk"] < 1.0 and q_off["within_1"] == 1.0, q_off
    # 5. Empty values handled gracefully
    m_empty = cohens_kappa(["", ""], ["", ""])
    assert m_empty["n"] == 0 and m_empty["kappa"] is None, m_empty
    print("PASS: compute_iaa.py self-test succeeded (perfect, textbook k=0.40, skewed-prevalence paradox, QWK, empty-input).")


def main() -> None:
    ap = argparse.ArgumentParser(description="Compute inter-annotator agreement for Bhojpuri annotation CSVs.")
    ap.add_argument("--a1", type=Path, help="Completed annotator 1 CSV")
    ap.add_argument("--a2", type=Path, help="Completed annotator 2 CSV")
    ap.add_argument("--out-dir", type=Path, default=Path("data/iaa_results"), help="Output directory")
    ap.add_argument("--self-test", action="store_true", help="Run mathematical sanity tests")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.a1 or not args.a2:
        ap.error("Provide --a1 and --a2 CSV paths (or --self-test).")
    res = run_report(args.a1, args.a2, args.out_dir)
    print(f"Wrote IAA reports for n={res['n_common']} items to {args.out_dir}")


if __name__ == "__main__":
    main()
