import json
import sys
from datetime import datetime
from pathlib import Path

from agent import MODEL, run_test_case
from metrics import compute_metrics

DATA_DIR = Path(__file__).parent / "data"
RESULTS_DIR = Path(__file__).parent / "results"
MODES = [("baseline", False), ("context_aware", True)]


def run_experiment(case_ids=None, client=None):
    cases = json.loads((DATA_DIR / "test_cases.json").read_text())
    if case_ids:
        cases = [c for c in cases if c["test_id"] in case_ids]

    records = []
    total = len(cases) * len(MODES)
    done = 0

    for case in cases:
        for mode_name, use_context in MODES:
            done += 1
            try:
                answer = run_test_case(case, use_context=use_context, client=client)
            except Exception as exc:
                answer = {"result": "UNKNOWN", "reason": f"Run failed: {type(exc).__name__}: {exc}",
                          "turns": 0, "trace": []}

            tools_used = [step["tool"] for step in answer.get("trace", [])]
            records.append({
                "test_id": case["test_id"],
                "mode": mode_name,
                "category": case["category"],
                "policy_id": case["policy_id"],
                "expected": case["expected"],
                "predicted": answer["result"],
                "correct": answer["result"] == case["expected"],
                "reason": answer.get("reason"),
                "evidence": answer.get("evidence"),
                "turns": answer.get("turns"),
                "tools_used": tools_used,
                "read_context": "read_business_context" in tools_used,
                "trace": answer.get("trace", []),
            })
            mark = "ok" if answer["result"] == case["expected"] else "MISS"
            print(f"[{done}/{total}] {case['test_id']} {mode_name}: "
                  f"{answer['result']} (expected {case['expected']}) {mark}")

    return records


def summarize(records):
    summary = {}
    for mode_name, _ in MODES:
        mode_records = [r for r in records if r["mode"] == mode_name]
        summary[mode_name] = {
            "all": compute_metrics(mode_records),
            "context_dependent": compute_metrics(
                [r for r in mode_records if r["category"] == "context_dependent"]),
            "universal": compute_metrics(
                [r for r in mode_records if r["category"] == "universal"]),
        }
    return summary


def print_summary(summary):
    keys = ["accuracy", "decision_coverage", "precision", "recall", "f1"]
    for subset in ["all", "context_dependent", "universal"]:
        print(f"\n=== {subset} ===")
        print(f"{'metric':<20}{'baseline':>12}{'context':>12}{'change':>10}")
        for k in keys:
            b = summary["baseline"][subset][k]
            c = summary["context_aware"][subset][k]
            print(f"{k:<20}{b:>12.3f}{c:>12.3f}{c - b:>+10.3f}")
        for mode_name, _ in MODES:
            cm = summary[mode_name][subset]["confusion_matrix"]
            unknown = summary[mode_name][subset]["unknown"]
            print(f"  {mode_name}: TP={cm['TP']} FP={cm['FP']} TN={cm['TN']} "
                  f"FN={cm['FN']} UNKNOWN={unknown}")


def save(records, summary):
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RESULTS_DIR / f"run_{stamp}.json"
    path.write_text(json.dumps(
        {"model": MODEL, "timestamp": stamp, "summary": summary, "records": records},
        indent=2, default=str))
    return path


if __name__ == "__main__":
    case_ids = sys.argv[1:] or None
    records = run_experiment(case_ids)
    summary = summarize(records)
    print_summary(summary)
    print(f"\nModel: {MODEL}")
    print(f"Saved to {save(records, summary)}")