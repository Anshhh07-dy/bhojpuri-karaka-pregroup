#!/usr/bin/env python3
"""
Repaired Inter-Annotator Agreement (IAA) calculator (v2) for blinded Bhojpuri sheets.

Key statistical repairs over v1 scripts/compute_iaa.py:
  1. NO Cohen's kappa on free-text argument spans (agent/patient/recipient).
     Reports: exact-span match, normalized token-overlap span F1 (macro & micro),
     and heuristic head-token agreement (head-final Indo-Aryan NP head).
  2. Excludes Part 1 and pair-a rows from paired-meaning agreement:
     evaluates `same_core_event_X_vs_Y` strictly on Pass 2 paired sheets (n=36),
     filtering out any 'na' values explicitly.
  3. Ordinal naturalness (1-5): BOTH quadratic AND linear weighted Cohen's kappa,
     plus exact match, within-+-1, and MAE.
  4. Closed categorical fields: unweighted Cohen's kappa, P_o, P_e, Brennan-Prediger/PABAK,
     and deterministic 95% bootstrap confidence intervals.
  5. Multi-label `ke_roles_list`: Jaccard similarity, micro F1, macro F1.
  6. Dialect metadata & post-hoc stratification (by source_type, v2_reclassified_category,
     and dialect_area_group pair), flagging low-n strata explicitly.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

CLOSED_CATEGORICAL_COLS = [
    "is_hindi_influenced_yes_no_unsure",
    "ke_function",
    "word_order_label",
    "annotator_confidence",
]
SPAN_COLS = [
    "agent_who_does_action",
    "patient_what_is_affected",
    "recipient_or_beneficiary",
]
MULTILABEL_COL = "ke_roles_list"
ORDINAL_COL = "is_natural_bhojpuri_1to5"
PASS2_CATEGORICAL_COLS = [
    "same_core_event_X_vs_Y",
    "more_natural_X_Y_equal_neither",
    "annotator_confidence",
]

SPECIAL_SPAN_TOKENS = {"pro_drop", "none", "unsure"}
TRAILING_POSTPOSITIONS = {
    "के", "का", "क", "की", "से", "खातिर", "बदे", "ला", "में", "पर", "प",
    "ने", "को", "ओर", "लगे", "सोंझा", "ले", "तक", "तकले",
}
PUNCT_RE = re.compile(r"[।,.;:?!\"'“”‘’()\[\]{}–—-]+")


def norm_label(val: str | None) -> str:
    if val is None:
        return ""
    s = unicodedata.normalize("NFC", val)
    return re.sub(r"\s+", " ", s.strip().lower())


def norm_span_tokens(val: str | None) -> list[str]:
    s = norm_label(val)
    if not s:
        return []
    if s in SPECIAL_SPAN_TOKENS:
        return [s]
    s = PUNCT_RE.sub(" ", s)
    return [tok for tok in s.split() if tok]


def extract_head_token(val: str | None) -> str:
    """
    Heuristic right-edge content head for head-final Bhojpuri/Indo-Aryan NPs.
    Strips trailing postpositions (e.g., 'सीता के' -> 'सीता', 'कुशल के बाबूजी' -> 'बाबूजी').
    """
    toks = norm_span_tokens(val)
    if not toks:
        return ""
    if len(toks) == 1:
        return toks[0]
    i = len(toks) - 1
    while i > 0 and toks[i] in TRAILING_POSTPOSITIONS:
        i -= 1
    return toks[i]


def _raw_kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    c1 = Counter(a for a, _ in pairs)
    c2 = Counter(b for _, b in pairs)
    labels = set(c1.keys()) | set(c2.keys())
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum((c1[l] / n) * (c2[l] / n) for l in labels)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return (po - pe) / (1.0 - pe)


def bootstrap_ci(pairs: list[tuple[str, str]], stat_fn, n_boot: int = 1000, seed: int = 42) -> list[float] | None:
    if len(pairs) < 5:
        return None
    rng = random.Random(seed)
    n = len(pairs)
    vals = []
    for _ in range(n_boot):
        sample = [pairs[rng.randrange(n)] for _ in range(n)]
        vals.append(stat_fn(sample))
    vals.sort()
    lo = vals[int(0.025 * (n_boot - 1))]
    hi = vals[int(0.975 * (n_boot - 1))]
    return [round(lo, 4), round(hi, 4)]


def cohens_kappa(y1: list[str], y2: list[str], exclude_vals: set[str] | None = None, n_boot: int = 1000) -> dict:
    assert len(y1) == len(y2)
    excl = exclude_vals or set()
    pairs = [(a, b) for a, b in zip(y1, y2) if a != "" and b != "" and a not in excl and b not in excl]
    n = len(pairs)
    if n == 0:
        return {"n": 0, "po": None, "pe": None, "kappa": None, "kappa_ci95": None, "pabak_or_bp": None, "n_labels": 0}
    c1 = Counter(a for a, _ in pairs)
    c2 = Counter(b for _, b in pairs)
    labels = sorted(set(c1.keys()) | set(c2.keys()))
    k = len(labels)
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum((c1[l] / n) * (c2[l] / n) for l in labels)
    kappa = _raw_kappa(pairs)
    pabak = ((k * po) - 1.0) / (k - 1.0) if k >= 2 else 1.0
    ci = bootstrap_ci(pairs, _raw_kappa, n_boot=n_boot)
    return {
        "n": n,
        "po": round(po, 4),
        "pe": round(pe, 4),
        "kappa": round(kappa, 4),
        "kappa_ci95": ci,
        "pabak_or_bp": round(pabak, 4),
        "n_labels": k,
        "low_n_warning": n < 10,
    }


def _weighted_kappa_raw(pairs: list[tuple[int, int]], min_val: int, max_val: int, power: int) -> float:
    n = len(pairs)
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
            w = (abs(i - j) ** power) / ((k - 1) ** power)
            exp_ij = (h1[i] * h2[j]) / n
            num += w * obs[i][j]
            den += w * exp_ij
    return 1.0 if abs(den) < 1e-12 else (1.0 - num / den)


def ordinal_agreement(y1: list[str], y2: list[str], min_val: int = 1, max_val: int = 5, n_boot: int = 1000) -> dict:
    pairs: list[tuple[int, int]] = []
    for a, b in zip(y1, y2):
        try:
            ia, ib = int(float(a)), int(float(b))
            if min_val <= ia <= max_val and min_val <= ib <= max_val:
                pairs.append((ia, ib))
        except (ValueError, TypeError):
            continue
    n = len(pairs)
    if n == 0:
        return {
            "n": 0, "exact_po": None, "within_1": None, "mae": None,
            "qwk": None, "qwk_ci95": None, "lwk": None, "lwk_ci95": None,
        }
    qwk = _weighted_kappa_raw(pairs, min_val, max_val, power=2)
    lwk = _weighted_kappa_raw(pairs, min_val, max_val, power=1)
    qwk_ci = bootstrap_ci(pairs, lambda s: _weighted_kappa_raw(s, min_val, max_val, 2), n_boot=n_boot, seed=42)
    lwk_ci = bootstrap_ci(pairs, lambda s: _weighted_kappa_raw(s, min_val, max_val, 1), n_boot=n_boot, seed=43)
    exact = sum(1 for a, b in pairs if a == b) / n
    within1 = sum(1 for a, b in pairs if abs(a - b) <= 1) / n
    mae = sum(abs(a - b) for a, b in pairs) / n
    return {
        "n": n,
        "exact_po": round(exact, 4),
        "within_1": round(within1, 4),
        "mae": round(mae, 4),
        "qwk": round(qwk, 4),
        "qwk_ci95": qwk_ci,
        "lwk": round(lwk, 4),
        "lwk_ci95": lwk_ci,
        "low_n_warning": n < 10,
    }


def _overlap_f1(t1: list[str], t2: list[str]) -> tuple[int, int, int, float]:
    c1, c2 = Counter(t1), Counter(t2)
    tp = sum((c1 & c2).values())
    n1, n2 = len(t1), len(t2)
    if n1 == 0 and n2 == 0:
        return 0, 0, 0, 1.0
    if tp == 0:
        return 0, n1, n2, 0.0
    f1 = (2.0 * tp) / (n1 + n2)
    return tp, n1 - tp, n2 - tp, f1


def span_agreement(y1: list[str], y2: list[str]) -> dict:
    """
    Proper free-text span IAA (NO Cohen's kappa!):
      - exact_span_match
      - token_overlap_macro_f1 (average per-item bag-of-tokens F1)
      - token_overlap_micro_f1 (pooled TP / FP / FN)
      - head_token_match (heuristic right-edge content noun match)
    """
    assert len(y1) == len(y2)
    exact_hits = 0
    head_hits = 0
    f1s: list[float] = []
    tot_tp = tot_fp = tot_fn = 0
    n = 0
    for a, b in zip(y1, y2):
        ta = norm_span_tokens(a)
        tb = norm_span_tokens(b)
        if not ta or not tb:
            continue
        n += 1
        if ta == tb:
            exact_hits += 1
        if extract_head_token(a) == extract_head_token(b):
            head_hits += 1
        tp, fp, fn, item_f1 = _overlap_f1(ta, tb)
        tot_tp += tp
        tot_fp += fp
        tot_fn += fn
        f1s.append(item_f1)
    if n == 0:
        return {
            "n": 0, "exact_span_match": None, "token_macro_f1": None,
            "token_micro_f1": None, "head_token_match": None,
        }
    micro_f1 = (2.0 * tot_tp) / (2.0 * tot_tp + tot_fp + tot_fn) if (tot_tp + tot_fp + tot_fn) else 0.0
    return {
        "n": n,
        "exact_span_match": round(exact_hits / n, 4),
        "token_macro_f1": round(sum(f1s) / n, 4),
        "token_micro_f1": round(micro_f1, 4),
        "head_token_match": round(head_hits / n, 4),
        "metric_note": "Cohen's kappa intentionally omitted for open-ended spans",
        "low_n_warning": n < 10,
    }


def _parse_multilabel(val: str | None) -> list[str]:
    s = norm_label(val)
    if not s:
        return []
    parts = [p.strip() for p in re.split(r"[;|,]", s) if p.strip()]
    return sorted(parts)


def multilabel_agreement(y1: list[str], y2: list[str]) -> dict:
    """Multiset-aware Jaccard similarity, macro F1, and micro F1 for `ke_roles_list`."""
    assert len(y1) == len(y2)
    jaccards: list[float] = []
    f1s: list[float] = []
    tot_tp = tot_fp = tot_fn = 0
    exact = 0
    n = 0
    for a, b in zip(y1, y2):
        la, lb = _parse_multilabel(a), _parse_multilabel(b)
        if not la or not lb:
            continue
        n += 1
        if la == lb:
            exact += 1
        c1, c2 = Counter(la), Counter(lb)
        inter = sum((c1 & c2).values())
        union = sum((c1 | c2).values())
        jaccards.append(inter / union if union else 1.0)
        tp, fp, fn, item_f1 = _overlap_f1(la, lb)
        tot_tp += tp
        tot_fp += fp
        tot_fn += fn
        f1s.append(item_f1)
    if n == 0:
        return {"n": 0, "exact_set_match": None, "mean_jaccard": None, "macro_f1": None, "micro_f1": None}
    micro_f1 = (2.0 * tot_tp) / (2.0 * tot_tp + tot_fp + tot_fn) if (tot_tp + tot_fp + tot_fn) else 0.0
    return {
        "n": n,
        "exact_set_match": round(exact / n, 4),
        "mean_jaccard": round(sum(jaccards) / n, 4),
        "macro_f1": round(sum(f1s) / n, 4),
        "micro_f1": round(micro_f1, 4),
        "low_n_warning": n < 10,
    }


def load_csv_by_id(path: Path, id_col: str) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if id_col not in (reader.fieldnames or []):
            # Graceful fallback for legacy v1 sheets
            fallback = "sentence_id" if id_col == "item_id" else id_col
            if fallback in (reader.fieldnames or []):
                id_col = fallback
            else:
                raise ValueError(f"ID column '{id_col}' missing in {path}; got {reader.fieldnames}")
        for r in reader:
            k = (r.get(id_col) or "").strip()
            if k:
                rows[k] = r
    return rows


def compute_stratum(r1: dict[str, dict], r2: dict[str, dict], ids: list[str], n_boot: int = 1000) -> dict:
    res: dict = {
        "n_rows": len(ids),
        "ordinal": {},
        "closed_categorical": {},
        "role_spans": {},
        "multilabel": {},
    }
    oy1 = [r1[i].get(ORDINAL_COL, "").strip() for i in ids]
    oy2 = [r2[i].get(ORDINAL_COL, "").strip() for i in ids]
    res["ordinal"][ORDINAL_COL] = ordinal_agreement(oy1, oy2, n_boot=n_boot)

    for col in CLOSED_CATEGORICAL_COLS:
        y1 = [norm_label(r1[i].get(col, "")) for i in ids]
        y2 = [norm_label(r2[i].get(col, "")) for i in ids]
        res["closed_categorical"][col] = cohens_kappa(y1, y2, n_boot=n_boot)

    for col in SPAN_COLS:
        y1 = [r1[i].get(col, "") for i in ids]
        y2 = [r2[i].get(col, "") for i in ids]
        res["role_spans"][col] = span_agreement(y1, y2)

    ml1 = [r1[i].get(MULTILABEL_COL, "") for i in ids]
    ml2 = [r2[i].get(MULTILABEL_COL, "") for i in ids]
    res["multilabel"][MULTILABEL_COL] = multilabel_agreement(ml1, ml2)
    return res


def load_dialect_meta(path: Path | None) -> dict:
    if not path or not path.exists():
        return {"status": "not_provided", "annotators": {}, "pair_label": "unspecified_dialect_pair"}
    ann: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            aid = (r.get("annotator_id") or "").strip()
            if aid:
                ann[aid] = r
    d1 = norm_label(ann.get("A1", {}).get("dialect_area_group", "")) or "unspecified"
    d2 = norm_label(ann.get("A2", {}).get("dialect_area_group", "")) or "unspecified"
    if d1 == "unspecified" or d2 == "unspecified":
        pair_label = f"unspecified ({d1} vs {d2})"
    elif d1 == d2:
        pair_label = f"same_dialect:{d1}"
    else:
        pair_label = f"cross_dialect:{' vs '.join(sorted([d1, d2]))}"
    return {"status": "loaded", "annotators": ann, "pair_label": pair_label, "a1_dialect": d1, "a2_dialect": d2}


def run_report(
    a1_path: Path,
    a2_path: Path,
    out_dir: Path,
    pass2_a1: Path | None = None,
    pass2_a2: Path | None = None,
    private_key_path: Path | None = None,
    dialect_meta_path: Path | None = None,
    n_boot: int = 1000,
) -> dict:
    r1 = load_csv_by_id(a1_path, "item_id")
    r2 = load_csv_by_id(a2_path, "item_id")
    common = sorted(set(r1.keys()) & set(r2.keys()))
    if not common:
        raise ValueError("No overlapping item IDs between A1 and A2 CSVs.")

    key_map = load_csv_by_id(private_key_path, "opaque_item_id") if private_key_path and private_key_path.exists() else {}
    dialect_info = load_dialect_meta(dialect_meta_path)

    strata: dict[str, list[str]] = {"ALL": common}
    if key_map:
        for st in ("iitbhu_corpus", "minimal_pair_proposed"):
            subset = [i for i in common if key_map.get(i, {}).get("source_type") == st]
            if subset:
                strata[f"source:{st}"] = subset
        for sec in ("part1_corpus_sentences", "part2_minimal_pairs"):
            subset = [i for i in common if key_map.get(i, {}).get("section") == sec]
            if subset:
                strata[f"section:{sec}"] = subset
        pilot_sub = [i for i in common if key_map.get(i, {}).get("in_pilot_28") == "yes"]
        if pilot_sub:
            strata["subset:pilot_28"] = pilot_sub
        # Reclassified phenomenon groups with n >= 5
        by_v2: dict[str, list[str]] = {}
        for i in common:
            cat = key_map.get(i, {}).get("v2_reclassified_category", "")
            if cat:
                by_v2.setdefault(cat, []).append(i)
        for cat, ids in sorted(by_v2.items()):
            if len(ids) >= 5:
                strata[f"v2_cat:{cat}"] = ids

    report: dict = {
        "n_common_pass1": len(common),
        "dialect_metadata": dialect_info,
        "pass1_strata": {name: compute_stratum(r1, r2, ids, n_boot=n_boot) for name, ids in strata.items()},
        "pass2_paired": None,
        "disagreement_count_pass1": 0,
    }

    # Pass 2 strictly evaluates paired items (excludes all Part 1 and pair-a rows!)
    if pass2_a1 and pass2_a2:
        p1 = load_csv_by_id(pass2_a1, "pair_item_id")
        p2 = load_csv_by_id(pass2_a2, "pair_item_id")
        pcommon = sorted(set(p1.keys()) & set(p2.keys()))
        p_res: dict = {"n_pairs": len(pcommon), "closed_categorical": {}}
        for col in PASS2_CATEGORICAL_COLS:
            y1 = [norm_label(p1[i].get(col, "")) for i in pcommon]
            y2 = [norm_label(p2[i].get(col, "")) for i in pcommon]
            # Explicitly exclude 'na' even if mistakenly written
            p_res["closed_categorical"][col] = cohens_kappa(y1, y2, exclude_vals={"na", "n/a"}, n_boot=n_boot)
        report["pass2_paired"] = p_res

    # Collect disagreements for adjudication
    disagreements = []
    for iid in common:
        diffs = []
        for col in [ORDINAL_COL] + CLOSED_CATEGORICAL_COLS:
            v1, v2 = norm_label(r1[iid].get(col, "")), norm_label(r2[iid].get(col, ""))
            if v1 and v2 and v1 != v2:
                diffs.append(f"{col}: A1={v1} vs A2={v2}")
        for col in SPAN_COLS:
            t1, t2 = norm_span_tokens(r1[iid].get(col, "")), norm_span_tokens(r2[iid].get(col, ""))
            if t1 and t2 and t1 != t2:
                _, _, _, f1 = _overlap_f1(t1, t2)
                diffs.append(f"{col}: A1='{' '.join(t1)}' vs A2='{' '.join(t2)}' (F1={f1:.2f})")
        ml1, ml2 = _parse_multilabel(r1[iid].get(MULTILABEL_COL, "")), _parse_multilabel(r2[iid].get(MULTILABEL_COL, ""))
        if ml1 and ml2 and ml1 != ml2:
            diffs.append(f"{MULTILABEL_COL}: A1={';'.join(ml1)} vs A2={';'.join(ml2)}")
        if diffs:
            disagreements.append({
                "item_id": iid,
                "original_sentence": r1[iid].get("original_sentence", ""),
                "n_disagreements": len(diffs),
                "details": " | ".join(diffs),
                "adjudicated_note": "",
            })
    report["disagreement_count_pass1"] = len(disagreements)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "iaa_v2_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out_dir / "disagreements_v2.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "original_sentence", "n_disagreements", "details", "adjudicated_note"])
        w.writeheader()
        w.writerows(disagreements)

    # Render concise Markdown report
    md = [
        "# Inter-Annotator Agreement Report (v2)",
        "",
        f"- **Pass 1 overlapping items:** {len(common)} | **Items with ≥1 disagreement:** {len(disagreements)}",
        f"- **Dialect pairing:** `{dialect_info['pair_label']}`",
        "",
        "> Cohen's κ is intentionally **omitted** for free-text role spans; exact-span match, token-overlap F1, and head-token match are reported instead. `same_core_event_X_vs_Y` is computed strictly on Pass 2 paired rows (never inflated by `na` rows).",
        "",
    ]
    for sname, sr in report["pass1_strata"].items():
        ord_m = sr["ordinal"][ORDINAL_COL]
        ml_m = sr["multilabel"][MULTILABEL_COL]
        warn = " *(low-n)*" if sr["n_rows"] < 10 else ""
        md += [
            f"## Stratum: `{sname}` (n={sr['n_rows']}){warn}",
            "",
            f"- **Ordinal `{ORDINAL_COL}`:** n={ord_m['n']}, QWK={ord_m['qwk']} (CI95={ord_m['qwk_ci95']}), LWK={ord_m['lwk']} (CI95={ord_m['lwk_ci95']}), exact={ord_m['exact_po']}, within±1={ord_m['within_1']}, MAE={ord_m['mae']}",
            f"- **Multi-label `{MULTILABEL_COL}`:** n={ml_m['n']}, exact={ml_m['exact_set_match']}, Jaccard={ml_m['mean_jaccard']}, macro-F1={ml_m['macro_f1']}, micro-F1={ml_m['micro_f1']}",
            "",
            "| Closed Categorical Field | n | P_o | P_e | Cohen's κ | 95% CI | BP/PABAK | # Labels |",
            "| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
        ]
        for col, m in sr["closed_categorical"].items():
            md.append(f"| `{col}` | {m['n']} | {m['po']} | {m['pe']} | {m['kappa']} | {m['kappa_ci95']} | {m['pabak_or_bp']} | {m['n_labels']} |")
        md += [
            "",
            "| Free-Text Role Span Field | n | Exact Span | Token Macro-F1 | Token Micro-F1 | Head Match |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for col, m in sr["role_spans"].items():
            md.append(f"| `{col}` | {m['n']} | {m['exact_span_match']} | {m['token_macro_f1']} | {m['token_micro_f1']} | {m['head_token_match']} |")
        md.append("")

    if report["pass2_paired"] is not None:
        pr = report["pass2_paired"]
        md += [
            f"## Pass 2 — Paired Event Comparisons (n={pr['n_pairs']})",
            "",
            "| Field | n | P_o | P_e | Cohen's κ | 95% CI | BP/PABAK | # Labels |",
            "| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
        ]
        for col, m in pr["closed_categorical"].items():
            md.append(f"| `{col}` | {m['n']} | {m['po']} | {m['pe']} | {m['kappa']} | {m['kappa_ci95']} | {m['pabak_or_bp']} | {m['n_labels']} |")
        md.append("")

    (out_dir / "iaa_v2_report.md").write_text("\n".join(md), encoding="utf-8")
    return report


def self_test() -> None:
    # 1. Closed categorical textbook kappa = 0.40
    y1 = ["y"] * 25 + ["n"] * 25
    y2 = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    mk = cohens_kappa(y1, y2, n_boot=200)
    assert math.isclose(mk["kappa"], 0.40, abs_tol=1e-4), mk
    assert mk["kappa_ci95"] is not None and mk["kappa_ci95"][0] < 0.40 < mk["kappa_ci95"][1], mk

    # 2. Exclude 'na' rows explicitly in paired meaning
    p_na = cohens_kappa(["yes", "no", "na", "na", "na"], ["yes", "yes", "na", "na", "na"], exclude_vals={"na"})
    assert p_na["n"] == 2 and p_na["po"] == 0.5, p_na

    # 3. Ordinal quadratic vs linear weighted kappa (1-step off vs 4-step off)
    o_close = ordinal_agreement(["1", "2", "3", "4", "5"], ["2", "3", "4", "5", "4"], n_boot=200)
    assert o_close["within_1"] == 1.0 and o_close["qwk"] > o_close["lwk"], o_close
    o_far = ordinal_agreement(["1", "1", "5", "5"], ["5", "1", "1", "5"], n_boot=200)
    assert o_far["qwk"] == 0.0 and o_far["lwk"] == 0.0 and o_far["mae"] == 2.0, o_far

    # 4. Free-text span metrics (partial overlap + head-token match)
    s1 = ["कुशल के बाबूजी", "सीता के", "PRO_DROP", "किताब"]
    s2 = ["बाबूजी", "सीता", "PRO_DROP", "राम के किताब"]
    sm = span_agreement(s1, s2)
    assert sm["n"] == 4
    assert math.isclose(sm["exact_span_match"], 0.25, abs_tol=1e-4), sm
    assert math.isclose(sm["head_token_match"], 1.0, abs_tol=1e-4), sm
    assert 0.5 < sm["token_macro_f1"] < 0.8, sm
    assert "kappa" not in sm

    # 5. Multi-label Jaccard & F1
    ml = multilabel_agreement(["possessive;recipient", "object_dom;participle", "none"], ["recipient;possessive", "object_dom", "none"])
    assert ml["n"] == 3 and math.isclose(ml["exact_set_match"], 2 / 3, abs_tol=1e-4), ml
    assert math.isclose(ml["mean_jaccard"], (1.0 + 0.5 + 1.0) / 3, abs_tol=1e-4), ml
    assert ml["micro_f1"] > 0.8, ml

    # 6. End-to-end synthetic CSV + Pass 2 + dialect stratification test (in /tmp)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td)
        a1 = tp / "a1.csv"
        a2 = tp / "a2.csv"
        p1 = tp / "p1.csv"
        p2 = tp / "p2.csv"
        dm = tp / "dm.csv"
        hdr1 = ["item_id", "original_sentence", "transliteration", ORDINAL_COL] + CLOSED_CATEGORICAL_COLS + SPAN_COLS + [MULTILABEL_COL]
        def write(path, hdr, rows):
            with path.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(hdr)
                w.writerows(rows)
        write(a1, hdr1, [["ITEM-001", "कुशल के बाबूजी सरिता के डंटनी ।", "", "5", "no", "multiple", "SOV", "high", "कुशल के बाबूजी", "सरिता के", "NONE", "possessive;object_dom"]])
        write(a2, hdr1, [["ITEM-001", "कुशल के बाबूजी सरिता के डंटनी ।", "", "4", "no", "multiple", "SOV", "high", "बाबूजी", "सरिता", "NONE", "object_dom;possessive"]])
        hdr2 = ["pair_item_id", "sentence_X", "sentence_Y"] + PASS2_CATEGORICAL_COLS
        write(p1, hdr2, [["PAIR-01", "A", "B", "yes", "X", "high"], ["PAIR-02", "C", "D", "na", "equal", "med"]])
        write(p2, hdr2, [["PAIR-01", "A", "B", "yes", "X", "high"], ["PAIR-02", "C", "D", "na", "equal", "med"]])
        write(dm, ["annotator_id", "dialect_area_group"], [["A1", "Saran"], ["A2", "Varanasi"]])
        out = tp / "out"
        rep = run_report(a1, a2, out, p1, p2, dialect_meta_path=dm, n_boot=100)
        assert rep["dialect_metadata"]["pair_label"] == "cross_dialect:saran vs varanasi"
        assert rep["pass2_paired"]["closed_categorical"]["same_core_event_X_vs_Y"]["n"] == 1  # 'na' excluded!
        assert rep["pass1_strata"]["ALL"]["role_spans"]["agent_who_does_action"]["head_token_match"] == 1.0
        assert (out / "iaa_v2_report.md").exists()

    print("PASS: compute_iaa_v2.py self-test succeeded (kappa+CI, na-exclusion, QWK+LWK, span F1/head, multi-label Jaccard/F1, dialect pair).")


def main() -> None:
    ap = argparse.ArgumentParser(description="Compute v2 IAA statistics for blinded Bhojpuri annotation CSVs.")
    ap.add_argument("--a1", type=Path, help="Completed Pass 1 annotator 1 CSV")
    ap.add_argument("--a2", type=Path, help="Completed Pass 1 annotator 2 CSV")
    ap.add_argument("--pass2-a1", type=Path, help="Optional completed Pass 2 paired annotator 1 CSV")
    ap.add_argument("--pass2-a2", type=Path, help="Optional completed Pass 2 paired annotator 2 CSV")
    ap.add_argument("--private-key", type=Path, help="Optional private key CSV for post-hoc source/category stratification")
    ap.add_argument("--dialect-meta", type=Path, help="Optional annotator_metadata_template.csv filled with dialect groups")
    ap.add_argument("--n-boot", type=int, default=1000, help="Bootstrap resamples for 95% CIs")
    ap.add_argument("--out-dir", type=Path, default=Path("data/v2_blinded/iaa_results"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.a1 or not args.a2:
        ap.error("Provide --a1 and --a2 CSV paths (or --self-test).")
    rep = run_report(
        args.a1, args.a2, args.out_dir,
        pass2_a1=args.pass2_a1, pass2_a2=args.pass2_a2,
        private_key_path=args.private_key, dialect_meta_path=args.dialect_meta,
        n_boot=args.n_boot,
    )
    print(f"Wrote v2 IAA report for n={rep['n_common_pass1']} Pass 1 items to {args.out_dir}")


if __name__ == "__main__":
    main()
