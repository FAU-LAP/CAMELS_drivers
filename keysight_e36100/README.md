# Keysight E36100 bench power supplies

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: E36102A, E36102B, E36103A, E36103B, E36104A, E36104B, E36105A, E36105B, E36106A, E36106B.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `measure_voltage` | V | Measured voltage |
| `measure_current` | A | Measured current |
| `voltage_setpoint` | V | Read-only voltage setpoint |
| `current_setpoint` | A | Read-only current setpoint |
| `output_enabled` |  | Read-only input/output state |

## Limitations

Monitoring only. Configure output/input states, setpoints, coupling, ranges and protection at the instrument. No remote output or input activation, shutdown or setpoint writes. Values are independently sampled; not synchronized. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://www.manualslib.com/manual/1276818/Keysight-Technologies-E36100-Series.html
- https://www.manualslib.com/manual/2354318/Keysight-Technologies-E36100b-Series.html

## Tests

`python -m pytest -q tests`
