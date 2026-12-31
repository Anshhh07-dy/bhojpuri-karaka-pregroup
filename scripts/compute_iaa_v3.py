#!/usr/bin/env python3
"""
Inter-Annotator Agreement calculator (v3) with strict separation of:
  - missing  (blank cell "")
  - UNSURE   (annotator attempted item but could not decide)
  - NA       (genuinely not applicable, e.g., ke_primary_function when ke absent)
  - PRO_DROP (linguistically omitted/implied argument in span fields)
  - substantive ratings (only these enter label kappa / QWK / LWK / span F1 / Jaccard!)

Additional repairs over compute_iaa_v2.py:
  1. Raises ValueError on duplicate IDs instead of silently overwriting rows.
  2. Reports exact 5-way accounting counts for every column (never silently dropping cells).
  3. Computes separate `applicability_kappa` (NA vs. applicable) so NA agreement is
     measured independently from label agreement.
  4. Never scores UNSURE/UNSURE or NA/NA as exact_span_match=1.0!
  5. Disagreement CSV captures missingness asymmetry, NA mismatches, UNSURE flags,
     and PRO_DROP mismatches (not just non-empty label diffs).
  6. Deterministic SHA-256 bootstrap RNG seeding (independent of PYTHONHASHSEED).
  7. Flags `is_researcher_self_yes_no=yes` so researcher self-annotations are NOT
     counted as independent native-speaker validation.

Zero external dependencies (Python 3.12 stdlib only).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

ORDINAL_COL = "is_natural_bhojpuri_1to5_or_UNSURE"
CLOSED_CATEGORICAL_COLS = [
    "is_hindi_influenced",
    "ke_present",
    "ke_primary_function",
    "clause_order_label",
    "confidence",
]
SPAN_COLS = [
    "agent_span",
    "patient_span",
    "recipient_or_experiencer_span",
]
MULTILABEL_COL = "ke_all_roles_list"
PASS2_COLS = [
    "same_core_event",
    "preferred_phrasing",
    "confidence",
]

NA_TOKENS = {"na", "n/a", "not_applicable", "none_na"}
UNSURE_TOKENS = {"unsure", "uncertain", "idk", "?"}
PRO_DROP_TOKENS = {"pro_drop", "prodrop", "omitted"}
TRAILING_POSTPOSITIONS = {
    "के", "का", "क", "की", "से", "खातिर", "बदे", "ला", "में", "पर", "प",
    "ने", "को", "ओर", "लगे", "सोझा", "सोंझा", "ले", "तक", "तकले",
}
PUNCT_RE = re.compile(r"[।,.;:?!\"'“”‘’()\[\]{}–—-]+")


def det_seed(key: str) -> int:
    return int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big")


def norm_text(val: str | None) -> str:
    if val is None:
        return ""
    s = unicodedata.normalize("NFC", val)
    return re.sub(r"\s+", " ", s.strip().lower())


def classify_cell(val: str | None, allow_pro_drop: bool = False) -> tuple[str, str]:
    """
    Return (status, normalized_value) where status is one of:
      'missing' | 'na' | 'unsure' | 'pro_drop' | 'value'
    """
    s = norm_text(val)
    if s == "":
        return ("missing", "")
    if s in NA_TOKENS:
        return ("na", "na")
    if s in UNSURE_TOKENS:
        return ("unsure", "unsure")
    if allow_pro_drop and s in PRO_DROP_TOKENS:
        return ("pro_drop", "pro_drop")
    return ("value", s)


def norm_span_tokens(val: str | None) -> list[str]:
    status, s = classify_cell(val, allow_pro_drop=False)
    if status != "value":
        return []
    s = PUNCT_RE.sub(" ", s)
    return [tok for tok in s.split() if tok]


def extract_head_token(tokens: list[str]) -> str:
    if not tokens:
        return ""
    if len(tokens) == 1:
        return tokens[0]
    i = len(tokens) - 1
    while i > 0 and tokens[i] in TRAILING_POSTPOSITIONS:
        i -= 1
    return tokens[i]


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


def bootstrap_ci(pairs: list, stat_fn, n_boot: int = 1000, seed_key: str = "boot:42") -> list[float] | None:
    if len(pairs) < 5:
        return None
    rng = random.Random(det_seed(seed_key))
    n = len(pairs)
    vals = [stat_fn([pairs[rng.randrange(n)] for _ in range(n)]) for _ in range(n_boot)]
    vals.sort()
    return [round(vals[int(0.025 * (n_boot - 1))], 4), round(vals[int(0.975 * (n_boot - 1))], 4)]


def accounting_summary(
    raw1: list[str], raw2: list[str], allow_pro_drop: bool = False
) -> tuple[dict, list[tuple[str, str]], list[tuple[str, str]]]:
    """
    Partition every row strictly into missing / na / unsure / pro_drop / value.
    Returns (counts_dict, app_pairs_for_na_kappa, value_pairs).
    """
    counts = Counter()
    app_pairs: list[tuple[str, str]] = []
    val_pairs: list[tuple[str, str]] = []
    for a, b in zip(raw1, raw2):
        sa, va = classify_cell(a, allow_pro_drop=allow_pro_drop)
        sb, vb = classify_cell(b, allow_pro_drop=allow_pro_drop)
        if sa == "missing" and sb == "missing":
            counts["both_missing"] += 1
        elif sa == "missing":
            counts["a1_missing_only"] += 1
        elif sb == "missing":
            counts["a2_missing_only"] += 1
        else:
            # Both cells non-missing: track applicability (NA vs non-NA)
            app_pairs.append(("na" if sa == "na" else "app", "na" if sb == "na" else "app"))
            if sa == "na" and sb == "na":
                counts["both_na"] += 1
            elif sa == "na" or sb == "na":
                counts["na_disagree"] += 1
            elif sa == "unsure" and sb == "unsure":
                counts["both_unsure"] += 1
            elif sa == "unsure":
                counts["a1_unsure_only"] += 1
            elif sb == "unsure":
                counts["a2_unsure_only"] += 1
            elif sa == "pro_drop" and sb == "pro_drop":
                counts["both_pro_drop"] += 1
            elif sa == "pro_drop" or sb == "pro_drop":
                counts["pro_drop_disagree"] += 1
            else:
                counts["both_value"] += 1
                val_pairs.append((va, vb))

    app_kappa = None
    if app_pairs:
        app_agree = sum(1 for x, y in app_pairs if x == y) / len(app_pairs)
        app_kappa = {"n": len(app_pairs), "po": round(app_agree, 4), "kappa": round(_raw_kappa(app_pairs), 4)}
    info = {
        "n_total_items": len(raw1),
        "both_value": counts["both_value"],
        "both_na": counts["both_na"],
        "na_disagree": counts["na_disagree"],
        "both_unsure": counts["both_unsure"],
        "a1_unsure_only": counts["a1_unsure_only"],
        "a2_unsure_only": counts["a2_unsure_only"],
        "both_missing": counts["both_missing"],
        "a1_missing_only": counts["a1_missing_only"],
        "a2_missing_only": counts["a2_missing_only"],
        "applicability": app_kappa,
    }
    if allow_pro_drop:
        info["both_pro_drop"] = counts["both_pro_drop"]
        info["pro_drop_disagree"] = counts["pro_drop_disagree"]
    return info, app_pairs, val_pairs


def closed_categorical_metrics(raw1: list[str], raw2: list[str], col: str, n_boot: int = 1000) -> dict:
    assert len(raw1) == len(raw2)
    acct, _, val_pairs = accounting_summary(raw1, raw2, allow_pro_drop=False)
    n = len(val_pairs)
    if n == 0:
        return {"accounting": acct, "n": 0, "po": None, "pe": None, "kappa": None, "kappa_ci95": None, "pabak_or_bp": None, "n_labels": 0}
    c1 = Counter(a for a, _ in val_pairs)
    c2 = Counter(b for _, b in val_pairs)
    labels = sorted(set(c1.keys()) | set(c2.keys()))
    k = len(labels)
    po = sum(1 for a, b in val_pairs if a == b) / n
    pe = sum((c1[l] / n) * (c2[l] / n) for l in labels)
    kappa = _raw_kappa(val_pairs)
    pabak = ((k * po) - 1.0) / (k - 1.0) if k >= 2 else 1.0
    ci = bootstrap_ci(val_pairs, _raw_kappa, n_boot=n_boot, seed_key=f"cat:{col}")
    return {
        "accounting": acct,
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
    num = sum(((abs(i - j) ** power) / ((k - 1) ** power)) * obs[i][j] for i in range(k) for j in range(k))
    den = sum(((abs(i - j) ** power) / ((k - 1) ** power)) * ((h1[i] * h2[j]) / n) for i in range(k) for j in range(k))
    return 1.0 if abs(den) < 1e-12 else (1.0 - num / den)


def ordinal_metrics(raw1: list[str], raw2: list[str], min_val: int = 1, max_val: int = 5, n_boot: int = 1000) -> dict:
    assert len(raw1) == len(raw2)
    acct, _, val_pairs = accounting_summary(raw1, raw2, allow_pro_drop=False)
    int_pairs: list[tuple[int, int]] = []
    invalid_count = 0
    for a, b in val_pairs:
        try:
            ia, ib = int(float(a)), int(float(b))
            if min_val <= ia <= max_val and min_val <= ib <= max_val:
                int_pairs.append((ia, ib))
            else:
                invalid_count += 1
        except (ValueError, TypeError):
            invalid_count += 1
    acct["invalid_non_numeric"] = invalid_count
    n = len(int_pairs)
    if n == 0:
        return {"accounting": acct, "n": 0, "exact_po": None, "within_1": None, "mae": None, "qwk": None, "qwk_ci95": None, "lwk": None, "lwk_ci95": None}
    qwk = _weighted_kappa_raw(int_pairs, min_val, max_val, 2)
    lwk = _weighted_kappa_raw(int_pairs, min_val, max_val, 1)
    qwk_ci = bootstrap_ci(int_pairs, lambda s: _weighted_kappa_raw(s, min_val, max_val, 2), n_boot=n_boot, seed_key="ord:qwk")
    lwk_ci = bootstrap_ci(int_pairs, lambda s: _weighted_kappa_raw(s, min_val, max_val, 1), n_boot=n_boot, seed_key="ord:lwk")
    return {
        "accounting": acct,
        "n": n,
        "exact_po": round(sum(1 for a, b in int_pairs if a == b) / n, 4),
        "within_1": round(sum(1 for a, b in int_pairs if abs(a - b) <= 1) / n, 4),
        "mae": round(sum(abs(a - b) for a, b in int_pairs) / n, 4),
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
    return tp, n1 - tp, n2 - tp, (2.0 * tp) / (n1 + n2)


def span_metrics(raw1: list[str], raw2: list[str]) -> dict:
    """
    Content-span IAA computed ONLY over substantive non-empty phrase spans!
    missing / NA / UNSURE / PRO_DROP are strictly separated into `accounting`
    (never scored as exact_span_match=1.0!).
    """
    assert len(raw1) == len(raw2)
    acct, _, val_pairs = accounting_summary(raw1, raw2, allow_pro_drop=True)
    exact_hits = head_hits = tot_tp = tot_fp = tot_fn = 0
    f1s: list[float] = []
    n = 0
    for a, b in val_pairs:
        ta, tb = norm_span_tokens(a), norm_span_tokens(b)
        if not ta or not tb:
            continue
        n += 1
        if ta == tb:
            exact_hits += 1
        if extract_head_token(ta) == extract_head_token(tb):
            head_hits += 1
        tp, fp, fn, f1 = _overlap_f1(ta, tb)
        tot_tp += tp
        tot_fp += fp
        tot_fn += fn
        f1s.append(f1)
    if n == 0:
        return {"accounting": acct, "n": 0, "exact_span_match": None, "token_macro_f1": None, "token_micro_f1": None, "head_token_match": None}
    micro = (2.0 * tot_tp) / (2.0 * tot_tp + tot_fp + tot_fn) if (tot_tp + tot_fp + tot_fn) else 0.0
    return {
        "accounting": acct,
        "n": n,
        "exact_span_match": round(exact_hits / n, 4),
        "token_macro_f1": round(sum(f1s) / n, 4),
        "token_micro_f1": round(micro, 4),
        "head_token_match": round(head_hits / n, 4),
        "metric_note": "Cohen's kappa omitted; missing/NA/UNSURE/PRO_DROP excluded from content-span metrics",
        "low_n_warning": n < 10,
    }


def _parse_multilabel(val: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"[;|,]", val) if p.strip()]
    return sorted(p for p in parts if p not in NA_TOKENS and p not in UNSURE_TOKENS)


def multilabel_metrics(raw1: list[str], raw2: list[str]) -> dict:
    assert len(raw1) == len(raw2)
    acct, _, val_pairs = accounting_summary(raw1, raw2, allow_pro_drop=False)
    jaccards: list[float] = []
    f1s: list[float] = []
    tot_tp = tot_fp = tot_fn = exact = n = 0
    for a, b in val_pairs:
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
        tp, fp, fn, f1 = _overlap_f1(la, lb)
        tot_tp += tp
        tot_fp += fp
        tot_fn += fn
        f1s.append(f1)
    if n == 0:
        return {"accounting": acct, "n": 0, "exact_set_match": None, "mean_jaccard": None, "macro_f1": None, "micro_f1": None}
    micro = (2.0 * tot_tp) / (2.0 * tot_tp + tot_fp + tot_fn) if (tot_tp + tot_fp + tot_fn) else 0.0
    return {
        "accounting": acct,
        "n": n,
        "exact_set_match": round(exact / n, 4),
        "mean_jaccard": round(sum(jaccards) / n, 4),
        "macro_f1": round(sum(f1s) / n, 4),
        "micro_f1": round(micro, 4),
        "low_n_warning": n < 10,
    }


def load_csv_strict(path: Path, id_col: str) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if id_col not in (reader.fieldnames or []):
            raise ValueError(f"Required ID column '{id_col}' missing in {path}; got {reader.fieldnames}")
        for idx, r in enumerate(reader, start=2):
            k = (r.get(id_col) or "").strip()
            if not k:
                raise ValueError(f"Blank ID in {path} line {idx}")
            if k in rows:
                raise ValueError(f"Duplicate ID '{k}' in {path} line {idx}")
            rows[k] = r
    return rows


def load_meta(path: Path | None) -> dict:
    if not path or not path.exists():
        return {"status": "not_provided", "pair_label": "unspecified", "includes_researcher_self": None}
    rows = load_csv_strict(path, "annotator_id")
    d1 = norm_text(rows.get("A1", {}).get("dialect_area_group", "")) or "unspecified"
    d2 = norm_text(rows.get("A2", {}).get("dialect_area_group", "")) or "unspecified"
    s1 = norm_text(rows.get("A1", {}).get("is_researcher_self_yes_no", "")) == "yes"
    s2 = norm_text(rows.get("A2", {}).get("is_researcher_self_yes_no", "")) == "yes"
    if d1 == "unspecified" or d2 == "unspecified":
        pair_label = f"unspecified ({d1} vs {d2})"
    elif d1 == d2:
        pair_label = f"same_dialect:{d1}"
    else:
        pair_label = f"cross_dialect:{' vs '.join(sorted([d1, d2]))}"
    return {
        "status": "loaded",
        "pair_label": pair_label,
        "a1_dialect": d1,
        "a2_dialect": d2,
        "a1_is_researcher_self": s1,
        "a2_is_researcher_self": s2,
        "includes_researcher_self": (s1 or s2),
        "independent_validation_eligible": not (s1 or s2),
    }


def collect_disagreements(r1: dict[str, dict], r2: dict[str, dict], common: list[str]) -> list[dict]:
    out: list[dict] = []
    checks = (
        [(ORDINAL_COL, False, "ordinal")]
        + [(c, False, "closed") for c in CLOSED_CATEGORICAL_COLS]
        + [(c, True, "span") for c in SPAN_COLS]
        + [(MULTILABEL_COL, False, "multilabel")]
    )
    for iid in common:
        for col, allow_pd, kind in checks:
            v1_raw, v2_raw = r1[iid].get(col, ""), r2[iid].get(col, "")
            s1, v1 = classify_cell(v1_raw, allow_pro_drop=allow_pd)
            s2, v2 = classify_cell(v2_raw, allow_pro_drop=allow_pd)
            dtype = ""
            if s1 == "missing" and s2 == "missing":
                continue
            elif s1 == "missing" or s2 == "missing":
                dtype = "missing_asymmetry"
            elif s1 == "na" and s2 == "na":
                continue
            elif s1 == "na" or s2 == "na":
                dtype = "na_mismatch"
            elif s1 == "unsure" and s2 == "unsure":
                continue
            elif s1 == "unsure" or s2 == "unsure":
                dtype = "unsure_flag"
            elif s1 == "pro_drop" and s2 == "pro_drop":
                continue
            elif s1 == "pro_drop" or s2 == "pro_drop":
                dtype = "pro_drop_mismatch"
            elif kind == "span":
                t1, t2 = norm_span_tokens(v1), norm_span_tokens(v2)
                if t1 != t2:
                    dtype = "span_diff"
            elif kind == "multilabel":
                if _parse_multilabel(v1) != _parse_multilabel(v2):
                    dtype = "multilabel_diff"
            elif v1 != v2:
                dtype = "label_diff"
            if dtype:
                out.append({
                    "item_id": iid,
                    "column": col,
                    "disagreement_type": dtype,
                    "a1_status": s1,
                    "a1_value": v1_raw.strip(),
                    "a2_status": s2,
                    "a2_value": v2_raw.strip(),
                    "utterance": r1[iid].get("utterance", ""),
                    "adjudicated_note": "",
                })
    return out


def run_report(
    a1_path: Path,
    a2_path: Path,
    out_dir: Path,
    pass2_a1: Path | None = None,
    pass2_a2: Path | None = None,
    dialect_meta_path: Path | None = None,
    n_boot: int = 1000,
) -> dict:
    r1 = load_csv_strict(a1_path, "item_id")
    r2 = load_csv_strict(a2_path, "item_id")
    common = sorted(set(r1.keys()) & set(r2.keys()))
    only_a1 = sorted(set(r1.keys()) - set(r2.keys()))
    only_a2 = sorted(set(r2.keys()) - set(r1.keys()))
    if not common:
        raise ValueError("No overlapping item_id values found.")

    meta = load_meta(dialect_meta_path)
    report: dict = {
        "n_common_pass1": len(common),
        "only_in_a1": only_a1,
        "only_in_a2": only_a2,
        "dialect_and_independence": meta,
        "ordinal": {ORDINAL_COL: ordinal_metrics([r1[i].get(ORDINAL_COL, "") for i in common], [r2[i].get(ORDINAL_COL, "") for i in common], n_boot=n_boot)},
        "closed_categorical": {c: closed_categorical_metrics([r1[i].get(c, "") for i in common], [r2[i].get(c, "") for i in common], c, n_boot=n_boot) for c in CLOSED_CATEGORICAL_COLS},
        "role_spans": {c: span_metrics([r1[i].get(c, "") for i in common], [r2[i].get(c, "") for i in common]) for c in SPAN_COLS},
        "multilabel": {MULTILABEL_COL: multilabel_metrics([r1[i].get(MULTILABEL_COL, "") for i in common], [r2[i].get(MULTILABEL_COL, "") for i in common])},
        "pass2_paired": None,
    }

    if pass2_a1 and pass2_a2:
        p1 = load_csv_strict(pass2_a1, "pair_id")
        p2 = load_csv_strict(pass2_a2, "pair_id")
        pcommon = sorted(set(p1.keys()) & set(p2.keys()))
        report["pass2_paired"] = {
            "n_pairs": len(pcommon),
            "closed_categorical": {
                c: closed_categorical_metrics([p1[i].get(c, "") for i in pcommon], [p2[i].get(c, "") for i in pcommon], f"p2:{c}", n_boot=n_boot)
                for c in PASS2_COLS
            },
        }

    disagreements = collect_disagreements(r1, r2, common)
    report["disagreement_rows"] = len(disagreements)
    report["disagreement_types"] = dict(Counter(d["disagreement_type"] for d in disagreements))

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "iaa_v3_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out_dir / "disagreements_v3.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "column", "disagreement_type", "a1_status", "a1_value", "a2_status", "a2_value", "utterance", "adjudicated_note"])
        w.writeheader()
        w.writerows(disagreements)

    warn_ind = " *(NOT independent validation — includes researcher self-annotation!)*" if meta.get("includes_researcher_self") else ""
    md = [
        "# Inter-Annotator Agreement Report (v3)",
        "",
        f"- **Overlapping Pass 1 items:** {len(common)} | **Disagreement cells:** {len(disagreements)}",
        f"- **Dialect pairing:** `{meta['pair_label']}`{warn_ind}",
        "",
        "> `missing` (blank), `NA` (not applicable), `UNSURE`, and `PRO_DROP` are reported **separately** and excluded from substantive κ / QWK / LWK / span-F1 / Jaccard scores.",
        "",
        "| Column | Both Value | Both NA | NA Disag. | Any UNSURE | Any Missing | Score |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    om = report["ordinal"][ORDINAL_COL]
    oa = om["accounting"]
    md.append(f"| `{ORDINAL_COL}` | {oa['both_value']} | {oa['both_na']} | {oa['na_disagree']} | {oa['both_unsure']+oa['a1_unsure_only']+oa['a2_unsure_only']} | {oa['both_missing']+oa['a1_missing_only']+oa['a2_missing_only']} | QWK={om['qwk']}, LWK={om['lwk']}, MAE={om['mae']} |")
    for col, m in report["closed_categorical"].items():
        a = m["accounting"]
        md.append(f"| `{col}` | {a['both_value']} | {a['both_na']} | {a['na_disagree']} | {a['both_unsure']+a['a1_unsure_only']+a['a2_unsure_only']} | {a['both_missing']+a['a1_missing_only']+a['a2_missing_only']} | κ={m['kappa']} (CI={m['kappa_ci95']}), app_κ={m['accounting']['applicability']['kappa'] if m['accounting']['applicability'] else None} |")
    for col, m in report["role_spans"].items():
        a = m["accounting"]
        md.append(f"| `{col}` | {a['both_value']} | {a['both_na']} | {a['na_disagree']} | {a['both_unsure']+a['a1_unsure_only']+a['a2_unsure_only']} | {a['both_missing']+a['a1_missing_only']+a['a2_missing_only']} | exact={m['exact_span_match']}, macroF1={m['token_macro_f1']}, head={m['head_token_match']} |")
    mm = report["multilabel"][MULTILABEL_COL]
    ma = mm["accounting"]
    md.append(f"| `{MULTILABEL_COL}` | {ma['both_value']} | {ma['both_na']} | {ma['na_disagree']} | {ma['both_unsure']+ma['a1_unsure_only']+ma['a2_unsure_only']} | {ma['both_missing']+ma['a1_missing_only']+ma['a2_missing_only']} | Jaccard={mm['mean_jaccard']}, macroF1={mm['macro_f1']} |")
    (out_dir / "iaa_v3_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return report


def self_test() -> None:
    # 1. Textbook kappa on values only, separating NA, UNSURE, and missing
    y1 = ["y"] * 25 + ["n"] * 25 + ["NA", "NA", "UNSURE", "", "y"]
    y2 = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15 + ["NA", "y", "UNSURE", "n", ""]
    mk = closed_categorical_metrics(y1, y2, "test", n_boot=200)
    assert mk["n"] == 50 and math.isclose(mk["kappa"], 0.40, abs_tol=1e-4), mk
    assert mk["accounting"]["both_na"] == 1 and mk["accounting"]["na_disagree"] == 1
    assert mk["accounting"]["both_unsure"] == 1
    assert mk["accounting"]["a1_missing_only"] == 1 and mk["accounting"]["a2_missing_only"] == 1

    # 2. UNSURE/UNSURE, NA/NA, PRO_DROP/PRO_DROP NEVER inflate content span match!
    s1 = ["UNSURE", "NA", "PRO_DROP", "", "राम", "कुशल के बाबूजी"]
    s2 = ["UNSURE", "NA", "PRO_DROP", "सीता", "मोहन", "बाबूजी"]
    sm = span_metrics(s1, s2)
    assert sm["n"] == 2, sm
    assert sm["exact_span_match"] == 0.0, sm
    assert sm["head_token_match"] == 0.5, sm
    assert sm["accounting"]["both_unsure"] == 1 and sm["accounting"]["both_na"] == 1
    assert sm["accounting"]["both_pro_drop"] == 1 and sm["accounting"]["a1_missing_only"] == 1
    assert "kappa" not in sm

    # 3. Ordinal excludes UNSURE / NA / blank cleanly
    om = ordinal_metrics(["5", "4", "UNSURE", "NA", "", "1"], ["5", "3", "UNSURE", "NA", "2", "1"], n_boot=100)
    assert om["n"] == 3 and om["accounting"]["both_unsure"] == 1 and om["accounting"]["both_na"] == 1 and om["accounting"]["a1_missing_only"] == 1

    print("PASS: compute_iaa_v3.py self-test succeeded (strict missing/NA/UNSURE/PRO_DROP separation, zero span inflation, kappa=0.40).")


def main() -> None:
    ap = argparse.ArgumentParser(description="Compute v3 IAA statistics with strict missing/NA/UNSURE separation.")
    ap.add_argument("--a1", type=Path)
    ap.add_argument("--a2", type=Path)
    ap.add_argument("--pass2-a1", type=Path)
    ap.add_argument("--pass2-a2", type=Path)
    ap.add_argument("--dialect-meta", type=Path)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--out-dir", type=Path, default=Path("data/v3_pilot_blinded/iaa_results"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.a1 or not args.a2:
        ap.error("Provide --a1 and --a2 CSV paths (or --self-test).")
    rep = run_report(args.a1, args.a2, args.out_dir, args.pass2_a1, args.pass2_a2, args.dialect_meta, args.n_boot)
    print(f"Wrote v3 IAA report for n={rep['n_common_pass1']} Pass 1 items to {args.out_dir}")


if __name__ == "__main__":
    main()
