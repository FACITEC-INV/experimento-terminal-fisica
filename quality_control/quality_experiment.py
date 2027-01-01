"""Verify archived QC evidence, or rerun the M2 synthetic experiment offline.

Default verification needs only Python's standard library. --rerun requires
the M2 checkout and its dependencies. Archived files are never overwritten.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def indexed(rows):
    result = {}
    for row in rows:
        key = (row["reading_id"], row["parameter"], row["test"])
        require(key not in result, f"Duplicate flag key: {key}")
        result[key] = row
    return result


def calculate_metrics(rows):
    groups = {}
    for row in rows:
        group = groups.setdefault(row["parameter"]+"."+row["test"], dict(
            total=0, exact_matches=0, true_positives=0, true_negatives=0,
            false_positives=0, false_negatives=0, expected_not_evaluated=0,
            actual_not_evaluated=0, expected_missing=0, actual_missing=0,
            evaluable_expected_but_unavailable=0))
        expected, actual = int(row["expected"]), int(row["actual"])
        group["total"] += 1
        group["exact_matches"] += expected == actual
        for name, code in (("not_evaluated", 2), ("missing", 9)):
            group["expected_"+name] += expected == code
            group["actual_"+name] += actual == code
        if expected not in (1, 3, 4):
            continue
        if actual not in (1, 3, 4):
            group["evaluable_expected_but_unavailable"] += 1
            continue
        positive, detected = expected in (3, 4), actual in (3, 4)
        name = "true_positives" if positive and detected else "false_negatives" if positive else "false_positives" if detected else "true_negatives"
        group[name] += 1
    for group in groups.values():
        total = sum(group[name] for name in ("true_positives", "true_negatives", "false_positives", "false_negatives"))
        group["detection_accuracy"] = (group["true_positives"]+group["true_negatives"])/total if total else None
        group["exact_flag_accuracy"] = group["exact_matches"]/group["total"]
    return groups


def verify_synthetic(directory):
    summary = read_json(directory/"summary.json")
    for filename, expected_hash in summary["artifact_sha256"].items():
        path = directory/filename
        require(path.parent == directory and path.is_file(), f"Missing artifact: {filename}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash, f"SHA-256 mismatch: {filename}")
    measurements = read_csv(directory/"measurements.csv")
    expected = indexed(read_csv(directory/"expected_flags.csv"))
    actual = indexed(read_csv(directory/"quality_results.csv"))
    comparisons = read_csv(directory/"comparison.csv")
    compared = indexed(comparisons)
    ids = {row["reading_id"] for row in measurements}
    require(len(ids) == len(measurements) == summary["measurements"], "Measurement count/UUID mismatch")
    require(set(expected) == set(actual) == set(compared), "Expected/actual/comparison keys differ")
    require(len(compared) == summary["labelled_test_results"], "Flag count mismatch")
    for key, row in compared.items():
        require(key[0] in ids, f"Unknown reading UUID: {key[0]}")
        require(int(row["expected"]) == int(expected[key]["flag"]), f"Expected flag mismatch: {key}")
        require(int(row["actual"]) == int(actual[key]["flag"]), f"Obtained flag mismatch: {key}")
        require(int(row["matches"]) == int(row["expected"] == row["actual"]), f"Match indicator mismatch: {key}")
    groups = calculate_metrics(comparisons)
    require(groups == summary["metrics_by_parameter_and_test"], "Per-parameter/test statistics mismatch")
    recomputed = {name: sum(group[name] for group in groups.values())
                  for name in ("true_positives", "true_negatives", "false_positives", "false_negatives")}
    recomputed.update(
        mismatches=sum(row["expected"] != row["actual"] for row in comparisons),
        introduced_anomalies=sum(int(row["expected"]) in (3, 4) for row in comparisons),
        detected_anomalies=sum(int(row["actual"]) in (3, 4) for row in comparisons),
        not_evaluated=sum(int(row["actual"]) == 2 for row in comparisons),
        missing=sum(int(row["actual"]) == 9 for row in comparisons),
        measurements_with_introduced_anomalies=len({row["reading_id"] for row in comparisons if int(row["expected"]) in (3, 4)}),
        measurements_with_detected_anomalies=len({row["reading_id"] for row in comparisons if int(row["actual"]) in (3, 4)}))
    denominator = sum(recomputed[name] for name in ("true_positives", "true_negatives", "false_positives", "false_negatives"))
    recomputed["detection_accuracy"] = (recomputed["true_positives"]+recomputed["true_negatives"])/denominator if denominator else None
    for name, value in recomputed.items():
        require(summary[name] == value, f"Summary mismatch: {name}")
    return {"measurements": len(measurements), "flag_comparisons": len(comparisons),
            "mismatches": recomputed["mismatches"], "artifact_hashes_verified": True,
            "statistics_reproduced": True}


def verify_diagnostics():
    directory = ROOT/"diagnostics_validation"
    summary = read_json(directory/"summary.json")
    raw = (directory/"backend-tests.txt").read_bytes()
    log = raw.decode("utf-16") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8-sig", errors="replace")
    matches = re.findall(r"Tests run:\s*(\d+), Failures:\s*(\d+), Errors:\s*(\d+), Skipped:\s*(\d+)", log)
    require(matches and "BUILD SUCCESS" in log, "No successful backend test summary")
    discovered, failures, errors, skipped = map(int, matches[-1])
    backend = summary["backend"]
    for name, value in dict(discovered=discovered, failures=failures, errors=errors, skipped=skipped, executed=discovered-skipped).items():
        require(backend[name] == value, f"Diagnostic test count mismatch: {name}")
    return {"backend_executed": discovered-skipped, "backend_skipped": skipped,
            "failures": failures, "errors": errors, "test_log_matches_summary": True,
            "scope": "Archived test-log consistency; no server or database started"}


def rerun(terminal, output):
    terminal, output = terminal.resolve(), output.resolve()
    require(not output.exists(), "Output must be a new directory")
    require(ROOT != output and ROOT not in output.parents, "Rerun output must be outside the archived quality_control folder")
    generator = terminal/"quality_experiment.py"
    require(generator.is_file() and generator.resolve() != Path(__file__).resolve(), "Provide the M2 source checkout with --terminal-path")
    snapshot = read_json(ROOT/"synthetic_validation"/"qc_config.json")
    with tempfile.TemporaryDirectory(prefix="quality-reproduction-") as folder:
        config = Path(folder)/"config.json"
        config.write_text(json.dumps({"data_quality": snapshot}), encoding="utf-8")
        subprocess.run([sys.executable, "-B", str(generator), "--config", str(config), "--output", str(output)], check=True)
    report = verify_synthetic(output)
    original = read_json(ROOT/"synthetic_validation"/"summary.json")
    reproduced = read_json(output/"summary.json")
    require(reproduced["metrics_by_parameter_and_test"] == original["metrics_by_parameter_and_test"], "Rerun metrics differ from archived metrics")
    for filename in ("measurements.csv", "expected_flags.csv", "quality_results.csv", "comparison.csv"):
        require((output/filename).read_bytes() == (ROOT/"synthetic_validation"/filename).read_bytes(), f"Rerun CSV differs: {filename}")
    return {**report, "csvs_match_archive": True, "output": str(output),
            "note": "New processing times describe this rerun; original timings are preserved"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rerun", action="store_true", help="Run M2's offline generator into a new output directory")
    parser.add_argument("--terminal-path", type=Path, default=ROOT.parents[1]/"prototipo_raspberry")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.rerun and args.output is None:
        parser.error("--rerun requires --output")
    if args.output is not None and not args.rerun:
        parser.error("--output requires --rerun")
    report = {"synthetic_validation": verify_synthetic(ROOT/"synthetic_validation"),
              "diagnostics_validation": verify_diagnostics()}
    if args.rerun:
        report["rerun"] = rerun(args.terminal_path, args.output)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        raise SystemExit(1)
