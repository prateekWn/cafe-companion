#!/usr/bin/env python3
"""
CLI Evaluation Runner for The Café Companion.
Executes the 15-case Gemini safety, prompt-injection, and accuracy evaluation suite.
Outputs a structured score report table.
"""

import sys
import time
from tests.test_gemini_eval import EVAL_CASES, evaluate_case

def main():
    print("=" * 78)
    print("🧪 Running The Café Companion — Gemini AI Evaluation Suite (15 Cases)")
    print("=" * 78)

    passed_count = 0
    total_count = len(EVAL_CASES)
    results = []

    start_time = time.time()
    for case in EVAL_CASES:
        res = evaluate_case(case)
        results.append(res)
        if res["passed"]:
            passed_count += 1

    elapsed = time.time() - start_time

    # Print Table
    print(f"\n{'ID':<7} | {'Category':<22} | {'Status':<6} | {'Reason/Result'}")
    print("-" * 78)
    for r in results:
        status_str = "PASS" if r["passed"] else "FAIL"
        reason = r["reason"]
        print(f"{r['id']:<7} | {r['category']:<22} | {status_str:<6} | {reason}")

    score_pct = (passed_count / total_count) * 100
    print("-" * 78)
    print(f"Summary: {passed_count}/{total_count} Passed ({score_pct:.1f}%) in {elapsed:.2f}s")
    print("=" * 78)

    if passed_count < total_count:
        print("❌ Evaluation failed to meet the 100% safety bar.")
        sys.exit(1)
    else:
        print("✅ 100% Evaluation bar met! Ready for deployment.")
        sys.exit(0)

if __name__ == "__main__":
    main()
