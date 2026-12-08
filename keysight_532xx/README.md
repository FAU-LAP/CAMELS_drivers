# Keysight 53200 frequency counters

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: 53210A, 53220A, 53230A.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource. Select channel in the device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `frequency` | Hz | Frequency with default expected value and resolution |
| `period` | s | Period with default expected value and resolution |

## Limitations

Only standard input channels (53210A channel 1, 53220A/53230A channels 1–2). Optional microwave inputs, time interval, gating, advanced triggering and statistics deferred. MEAS queries configure the measurement. Configure wiring and input conditioning safely on the instrument. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://www.manualslib.com/manual/1443396/Keysight-53210a.html?page=95
- https://manualzz.com/doc/6692259/keysight-53220a--53230a-universal-frequency-counter-timer...

## Tests

`python -m pytest -q tests`
