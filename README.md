# M2 Physical IoT Terminal — Water Quality and Synchronization Experiment

The physical IoT terminal collected 6,280 water quality readings over 12 hours. This folder contains those readings and the results of a separate synchronization test that replayed them over HTTPS at an accelerated pace with simulated communication failures.

| File | Contents |
| --- | --- |
| [local_readings.csv](local_readings.csv) | Readings exported from the local SQLite database. Timestamps were shifted nine hours earlier for the replay. |
| [remote_readings.csv](remote_readings.csv) | Server records with batch and device identifiers. |
| [readings_comparison.csv](readings_comparison.csv) | Local and remote readings paired by timestamp. All 6,280 pairs matched across the six sensor values. In the status column, “sin cambios” means unchanged and “con cambios” means changed. |
| [experimental_sync.csv](experimental_sync.csv) | 572 transmission attempts across 360 batches, including retries, simulated failures and measured HTTP latency. |
| [turbidity_voltage.csv](turbidity_voltage.csv) | Turbidity in NTU and estimated voltage in volts. Voltage estimates for zero readings use simulated values. This file uses semicolons as separators. |
| [First summary](summary_20261223_103723_837056.json) and [second summary](summary_20261223_103822_141537.json) | Identical exports of the same statistics, including outcomes, latency and recovery by scenario. |

**Timing note.** The synchronization timestamps follow a virtual two-minute schedule assigned after the replay. The delay fields retain their earlier calculations. Use `http_latency_ms` for measured request latency.
