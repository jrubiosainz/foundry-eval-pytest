"""pytest plugin: --eval-report flag for detailed scoring output."""

import json
from datetime import datetime, timezone


def pytest_addoption(parser):
    parser.addoption("--eval-report", action="store_true", default=False, help="Generate detailed evaluation report")


def pytest_configure(config):
    config._eval_results = []


def pytest_runtest_logreport(report):
    if report.when == "call":
        config = report.config  # noqa: F841 (used below)
        result = {
            "test": report.nodeid,
            "outcome": report.outcome,
            "duration_s": round(report.duration, 3),
        }
        if report.failed and report.longreprtext:
            result["detail"] = report.longreprtext[:500]
        report.config._eval_results.append(result)


def pytest_sessionfinish(session, exitstatus):
    if not session.config.getoption("--eval-report"):
        return

    results = session.config._eval_results
    passed = sum(1 for r in results if r["outcome"] == "passed")
    failed = sum(1 for r in results if r["outcome"] == "failed")
    total = len(results)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "summary": {"total": total, "passed": passed, "failed": failed, "pass_rate": round(passed / total, 3) if total else 0},
        "results": results,
    }

    report_path = "eval_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n{'='*60}")
    print(f"EVALUATION REPORT: {passed}/{total} passed ({report['summary']['pass_rate']*100:.1f}%)")
    print(f"Report saved to: {report_path}")
    print(f"{'='*60}")
