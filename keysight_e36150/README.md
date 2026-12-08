# Keysight E36150 autoranging power supplies

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: E36154A, E36155A.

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

- https://www.keysight.com/us/en/assets/9922-02325/programming-guides/E36150-Series-Programming-Guide.pdf
- https://www.manualslib.com/manual/2901532/Datatec-Keysight-E36150-Series.html

## Tests

`python -m pytest -q tests`
