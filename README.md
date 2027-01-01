
# Physical IoT Terminal — Water Quality, Synchronization, and Energy Consumption Experiments

The physical IoT terminal collected 6,280 water quality records
over a continuous 12-hour acquisition period. The monitored parameters
were pH, electrical conductivity, dissolved oxygen, turbidity,
total dissolved solids (TDS), and temperature.

A separate synchronization experiment was conducted using the
previously acquired measurements to evaluate data delivery,
synchronization recovery, duplicate prevention, communication
latency, and data integrity.

## Synchronization experiment

The experiment considered three communication scenarios:

- Normal operation.
- Simulated connectivity loss before data transmission.
- Simulated acknowledgment loss after successful data submission.

Acquisition and synchronization were separate experiments performed at
different times. Previously acquired measurements were subsequently
transmitted in batches over HTTPS using accelerated execution. Their original
acquisition timestamps were preserved in both SQLite and PostgreSQL; they
were not replaced by synchronization event times. The synchronization events
were represented on a virtual schedule with two-minute intervals, which does
not describe the actual elapsed execution time. The original batch identifiers
were preserved during retransmission.

A total of 572 transmission attempts were recorded across
360 unique batches. Correspondence verification confirmed
6,280 matched records, with no missing or duplicated records
and no differences in the six monitored parameters.

## Experimental files

| File | Description |
| --- | --- |
| [local_readings.csv](local_readings.csv) | Measurements exported from SQLite, retaining their original acquisition timestamps in `measured_at`. |
| [remote_readings.csv](remote_readings.csv) | Measurements exported from PostgreSQL, preserving the corresponding acquisition timestamps and including device and batch identifiers. |
| [readings_comparison.csv](readings_comparison.csv) | Correspondence verification between local and centralized records. The labels "sin cambios" and "con cambios" indicate unchanged and changed records, respectively. |
| [experimental_sync.csv](experimental_sync.csv) | Transmission attempts, outcomes, retransmissions, simulated communication failures and measured HTTP latency. Synchronization event timestamps follow a virtual two-minute schedule rather than actual elapsed execution time. |
| [energy_experiment_measurements.csv](energy_experiment_measurements.csv) | Separate energy monitoring run: timestamps, elapsed time, output voltage and current, input voltage, power, interval and cumulative energy, and temperature fields. |
| [turbidity_voltage.csv](turbidity_voltage.csv) | Sensor voltages recorded during acquisition and corresponding turbidity estimates in NTU calculated using the article's polynomial, with negative polynomial results recorded as 0 NTU. |
| [Experimental summary](summary_20261223_103723_837056.json) | Summary of synchronization outcomes, communication latency, and recovery by scenario. |
| [Additional summary export](summary_20261223_103822_141537.json) | Additional export of the same experimental statistics. |

## Turbidity acquisition and conversion

The voltages in `turbidity_voltage.csv` correspond to sensor readings obtained
during acquisition. Turbidity in NTU is calculated using the equation described
in the article, with a lower bound of zero:

$$
T = \max\left(0,\,-1120.4V^{2} + 5742.3V - 4352.9\right).
$$

Here, $V$ is the acquired sensor voltage in volts and $T$ is the estimated
turbidity in NTU. When the polynomial yields a negative result, the recorded
value is 0 NTU. A zero NTU value therefore does not imply a zero sensor voltage.

The confirmed provenance of the original acquisition data establishes that
the results presented in **Table 8 and Figure 8** were generated from the
sensor acquisition records. No simulated measurements or reconstructed
voltages were used to generate those results. The previous description of
these voltages as reconstructed or simulated was incorrect and is corrected
here; the CSV values and their existing timestamps have not been changed.
The independent synthetic QC validation in `quality_control/` is a separate,
subsequent software test and is not the source of Table 8 or Figure 8.

## Complementary acquisition evidence

The following evidence documents a **subsequent demonstration** of terminal
operation and measurement acquisition. It is not part of the original
experimental dataset and was not used to generate Table 8 or Figure 8.
It illustrates the acquisition process and does not replace the original
records or establish that the demonstration occurred during the original run.

| Evidence | Scope |
| --- | --- |
| [Terminal acquisition demonstration — rec1.mp4](rec1.mp4) | Video of the subsequent demonstration of terminal operation and acquisition. |

The video is retained in its original form and is managed with Git LFS.
Clones using Git LFS can retrieve its content with `git lfs pull`.

## Energy consumption experiment

The current energy dataset contains 561 records from December 28, 2026,
07:32:17 to 16:52:17 (UTC-03:00), spanning 9 hours and 20 minutes.
The recorded timestamps are spaced one minute apart. This is a
separate monitoring run from the 12-hour water quality acquisition
and the synchronization replay described above.

The CSV contains the following fields:

| Field | Description |
| --- | --- |
| `id` | Record identifier. |
| `timestamp` | Recorded date and time, including the UTC offset. |
| `elapsed_s` | Elapsed time in seconds from the monitoring run's origin. |
| `vout` | Output voltage in volts. |
| `iout` | Output current in amperes. |
| `vin` | Input voltage in volts. |
| `power` | Output power in watts; the values equal `vout * iout`. |
| `energy_wh` | Energy for the recorded interval in watt-hours; the initial record is zero. |
| `energy_total_wh` | Cumulative energy in watt-hours. |
| `wit_temp`, `cpu_temp` | Temperature fields retained under their original logger names. |

The final cumulative energy is **37.9912 Wh**, consistent with the
sum of `energy_wh`. Dividing this energy by the recorded elapsed
duration gives an average power of approximately **4.0705 W**.
Recorded power ranges from **3.1000 W** to **6.1628 W**.
These figures describe this monitoring run; they do not establish
battery runtime or energy consumption during the other experiments.
The CSV alone does not document instrument calibration, measurement
uncertainty, or the energy integration method.

## Timing considerations

Acquisition timestamps identify when the original measurements were obtained.
They are retained in the local SQLite and remote PostgreSQL exports. All
6,280 acquisition timestamps correspond between `local_readings.csv` and
`remote_readings.csv`, without missing or duplicate timestamp keys. All 6,280
rows in `turbidity_voltage.csv` also match their local reading UUID and
acquisition timestamp.

Synchronization was evaluated later through accelerated transmission of those
existing records. Event timestamps in `experimental_sync.csv` describe a
separate virtual schedule using two-minute intervals; they are not acquisition
timestamps and do not represent the real time elapsed during execution.
The article's measurement time-series figures use the original acquisition
timestamps, not the virtual synchronization schedule.

These correspondence checks use the available CSV exports. Original
acquisition logs were not available for an independent cross-check; subsequent
demonstration evidence is not treated as a log of the original experiment.

The `http_latency_ms` field contains the measured HTTP request
latency. Simulated failures and their associated retransmissions
were excluded from the latency analysis reported in the manuscript.


## Additional quality-control verification

[quality_control/](quality_control/README.md) contains a separate synthetic QC
dataset, reproducibility runner and local diagnostics test evidence supporting
the article's QARTOD-based service description. These additions were evaluated
after the physical experiments above and do not change their data or results.
The package documents 358 synthetic readings, 1847 matching flag comparisons,
and 11 passing backend tests. See its README for scope, limitations and commands.

## CSV header language

All CSV column headers use English. The water-quality abbreviations are `ph`,
`do`, `ec`, `tds`, `turb`, `temp`; local delivery fields use `batch_id` and
`is_sent`, and acquisition timestamps use `measured_at`. The comparison export
uses `local_measured_at`, `remote_measured_at`, `status`, `changed_fields`,
`local_id`, `remote_id`, `remote_batch_id`, `device_id`, and parameter columns
with `_local`/`_remote` suffixes. The turbidity export retains its semicolon
delimiter and uses `reading_id`, `measured_at`, `turb_ntu`, `voltage`.

The turbidity timestamp column is named `measured_at` to identify original
acquisition time. This header correction changes no stored date or time. The
semicolon delimiter, record order, UUIDs, numeric precision and all data-row
bytes are preserved.

Only headers were renamed in previously generated water-quality CSVs. Data rows,
numeric precision, timestamps, identifiers, ordering and historical status labels
were preserved byte for byte. Synchronization headers were already English.
The current 561-record energy file was included exactly as provided, including
its existing English header and all original data bytes. Historical JSON summary
exports were preserved as originally recorded.
