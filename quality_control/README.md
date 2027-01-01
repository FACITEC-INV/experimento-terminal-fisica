# QARTOD-based quality control: functional evidence

This folder supplements the article with **independent synthetic QC and local
diagnostics verification**. These additions were not active during the earlier
physical acquisition, synchronization replay or energy experiments in the
repository root. No historical physical records were modified or used to
generate this synthetic dataset.

## Included results

| Directory | Evidence |
| --- | --- |
| `synthetic_validation/` | 358 synthetic serial readings; 1847 expected/obtained flag comparisons; zero mismatches. |
| `diagnostics_validation/` | Verification summary and backend test log: 11 executed tests passed, 18 other integration tests skipped; real loopback M2–M3 delivery, recovery and duplicate prevention. |

The synthetic files contain the original values/serial frames, independent
expected labels, obtained flags, comparisons, exact fixture configuration and
summary statistics. Scenarios include normal trends, ranges, positive/negative
spikes, sustained steps, constant/near-constant signals, missing/invalid inputs,
gaps, insufficient history, 0/3000 NTU with varying/constant received voltage,
and EC-to-TDS flag inheritance/validity.

Flags are 1 Pass, 2 Not evaluated, 3 Suspect, 4 Fail, and 9 Missing.
Overall and inherited TDS flags are included in the 1847 comparisons and are
not independent measurements. Binary accuracy excludes 2/9; exact agreement
includes them. The original synthetic result has 246 anomalous flags across
101 readings, 973 true-negative flags, zero false positives/negatives, 590
Not evaluated and 38 Missing flags. Counts are reproducible from the CSVs.

Diagnostics use the existing `/api/sync/status` endpoint. The archived summary
also records 88 passing Python tests and a repeatable migration check. Those
Python/migration logs are in the development validation directory, not this
compact publication package; the included backend log supports the 11 backend
test results. The local exchange preserved four original readings and stored
two diagnostic events despite a retry, with no measurement upload invoked.
Automatic publication remains disabled on Windows and in experimental mode;
the integration test explicitly invoked a sender against loopback.

## Verify the archived evidence

From the repository root, using Python 3.11+:

```sh
python quality_control/quality_experiment.py
```

This standard-library command checks artifact SHA-256 values, reading UUIDs,
expected/actual/comparison consistency, per-parameter/test metrics and summary
totals. It also checks the backend log against the diagnostic summary. It
performs no network operation, changes no artifact and starts no database.
It verifies statistical consistency, not a new execution of the QC detector
or backend integration tests.

## Repeat the synthetic detector experiment

The supplied script delegates detector execution to the M2 implementation,
keeping production QC algorithms out of this data repository. The tested local
M2 revision is `7bef5c6` in `FACITEC-INV/prototipo_raspberry`. Obtain that revision
from the source repository (it must be available there; this package does not
publish source commits), create its virtual environment and install
`requirements.txt` (`ioos_qc==3.1.1`). Use that environment's Python:

```sh
python quality_control/quality_experiment.py --rerun --terminal-path /path/to/prototipo_raspberry --output /path/to/new_qc_run
```

`--output` must be new and outside this archived folder. The runner uses the
included QC configuration, executes M2's offline serial experiment, recalculates
metrics, and compares the four regenerated CSVs byte for byte with the archive.
M2 creates an isolated synthetic SQLite database and logs in the new output
directory. No app, physical reader or HTTP sender is started. Each rerun has
its own processing-time measurements; original results are never replaced.

The archive's `summary.json` retains original source hashes and software/host
versions. The later diagnostics extension changed persistence/service code;
the source revision above is for reproduction of detector outputs, not a claim
that its full source hashes or timings match the earlier archived run. The
publication runner is a verification/reproduction entry point, not a byte copy
of the originally hashed M2 generator.

## Interpretation for the article

Describe this as **QARTOD-based functional verification**. The implementation
uses ioos_qc gross-range and differential spike tests plus a temporal flat-line
adaptation; thresholds are provisional. It annotates original measurements,
stores individual flags locally and can report selected anomaly/recovery
transitions through diagnostics. The measurement-sync contract is unchanged.

This evidence does not establish metrological validity, sensor accuracy, full
QARTOD compliance, Raspberry Pi performance, or a physical 12-hour QC run.
Archived processing times were measured on Windows and include detector work,
SQLite result writes and logging; they exclude acquisition/enqueue. The timing
figures predate the diagnostics extension and must not be presented as its
overhead. No diagnostic backend is launched by this package; reproducing those
integration tests requires the matching backend source, isolated PostgreSQL,
and its contract test profile.
