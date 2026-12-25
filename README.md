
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

Measurements were transmitted in batches over HTTPS using an
accelerated execution scheme with a configured synchronization
interval of 2 minutes. The original batch identifiers were
preserved during retransmission.

A total of 572 transmission attempts were recorded across
360 unique batches. Correspondence verification confirmed
6,280 matched records, with no missing or duplicated records
and no differences in the six monitored parameters.

## Experimental files

| File | Description |
| --- | --- |
| [local_readings.csv](local_readings.csv) | Measurements exported from the local SQLite database. Timestamps were shifted nine hours earlier for the synchronization experiment. |
| [remote_readings.csv](remote_readings.csv) | Measurements exported from the central database, including device and batch identifiers. |
| [readings_comparison.csv](readings_comparison.csv) | Correspondence verification between local and centralized records. The labels "sin cambios" and "con cambios" indicate unchanged and changed records, respectively. |
| [experimental_sync.csv](experimental_sync.csv) | Transmission attempts, synchronization outcomes, retransmissions, simulated communication failures, and measured HTTP latency. |
| [energy_experiment_measurements.csv](energy_experiment_measurements.csv) | Separate energy monitoring run: timestamps, elapsed time, output voltage and current, input voltage, power, interval and cumulative energy, and temperature fields. |
| [turbidity_voltage.csv](turbidity_voltage.csv) | Turbidity estimates in NTU and reconstructed sensor output voltages. Voltage estimates associated with zero readings include simulated values. |
| [Experimental summary](summary_20261223_103723_837056.json) | Summary of synchronization outcomes, communication latency, and recovery by scenario. |
| [Additional summary export](summary_20261223_103822_141537.json) | Additional export of the same experimental statistics. |

## Energy consumption experiment

The energy dataset contains 401 records from December 24, 2026,
12:28:00 to 19:08:00 (UTC-03:00), spanning 6 hours and 40 minutes.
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

The final cumulative energy is **27.7596 Wh**, consistent with the
sum of `energy_wh`. Dividing this energy by the recorded elapsed
duration gives an average power of approximately **4.164 W**.
Recorded power ranges from **3.1372 W** to **6.3756 W**.
These figures describe this monitoring run; they do not establish
battery runtime or energy consumption during the other experiments.
The CSV alone does not document instrument calibration, measurement
uncertainty, or the energy integration method.

## Timing considerations

The synchronization timestamps represent a virtual two-minute
schedule assigned after the accelerated transmission experiment.
They do not represent the actual elapsed execution time.

The `http_latency_ms` field contains the measured HTTP request
latency. Simulated failures and their associated retransmissions
were excluded from the latency analysis reported in the manuscript.
