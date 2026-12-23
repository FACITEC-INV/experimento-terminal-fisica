
# Physical IoT Terminal — Water Quality and Synchronization Experiment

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
| [turbidity_voltage.csv](turbidity_voltage.csv) | Turbidity estimates in NTU and reconstructed sensor output voltages. Voltage estimates associated with zero readings include simulated values. |
| [Experimental summary](summary_20261223_103723_837056.json) | Summary of synchronization outcomes, communication latency, and recovery by scenario. |
| [Additional summary export](summary_20261223_103822_141537.json) | Additional export of the same experimental statistics. |

## Timing considerations

The synchronization timestamps represent a virtual two-minute
schedule assigned after the accelerated transmission experiment.
They do not represent the actual elapsed execution time.

The `http_latency_ms` field contains the measured HTTP request
latency. Simulated failures and their associated retransmissions
were excluded from the latency analysis reported in the manuscript.
