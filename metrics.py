"""
metrics.py: scoring for CloudAudit AI experiments.

Rules:
  * FAIL is the positive class (a real policy violation the agent should catch).
  * UNKNOWN predictions are excluded from the confusion matrix,
    but they count as wrong for accuracy and lower decision coverage.

Input: a list of results, one per test case, like
    {"case_id": "case04", "expected": "FAIL", "predicted": "UNKNOWN"}
"""

VALID_EXPECTED = {"PASS", "FAIL"}
VALID_PREDICTED = {"PASS", "FAIL", "UNKNOWN"}


def _normalize(label):
    """Uppercase and strip a label so 'fail ' and 'FAIL' match."""
    return str(label).strip().upper()


def _safe_divide(numerator, denominator):
    """Return 0.0 instead of crashing when the denominator is zero."""
    return numerator / denominator if denominator else 0.0


def compute_metrics(results):
    """Compute confusion matrix and summary metrics for one run."""
    tp = fp = tn = fn = 0
    unknown = 0
    correct = 0

    for r in results:
        expected = _normalize(r["expected"])
        predicted = _normalize(r["predicted"])

        if expected not in VALID_EXPECTED:
            raise ValueError(f"{r.get('case_id')}: expected must be PASS or FAIL, got {expected}")
        if predicted not in VALID_PREDICTED:
            raise ValueError(f"{r.get('case_id')}: unexpected prediction {predicted}")

        if predicted == "UNKNOWN":
            unknown += 1
            continue  # not in the confusion matrix, and not counted as correct

        if predicted == expected:
            correct += 1

        if expected == "FAIL" and predicted == "FAIL":
            tp += 1
        elif expected == "PASS" and predicted == "FAIL":
            fp += 1
        elif expected == "PASS" and predicted == "PASS":
            tn += 1
        else:  # expected FAIL, predicted PASS
            fn += 1

    total = len(results)
    decided = total - unknown
    precision = _safe_divide(tp, tp + fp)
    recall = _safe_divide(tp, tp + fn)

    return {
        "total_cases": total,
        "decided": decided,
        "unknown": unknown,
        "confusion_matrix": {"TP": tp, "FP": fp, "TN": tn, "FN": fn},
        "accuracy": _safe_divide(correct, total),          # UNKNOWN counts as wrong
        "decision_coverage": _safe_divide(decided, total),
        "precision": precision,                            # over decided cases only
        "recall": recall,                                  # over decided cases only
        "f1": _safe_divide(2 * precision * recall, precision + recall),
    }


def compare_runs(baseline_results, context_results):
    """Score both modes and report the change (context minus baseline)."""
    base = compute_metrics(baseline_results)
    ctx = compute_metrics(context_results)
    keys = ["accuracy", "decision_coverage", "precision", "recall", "f1"]
    return {
        "baseline": base,
        "context_aware": ctx,
        "delta": {k: round(ctx[k] - base[k], 4) for k in keys},
    }