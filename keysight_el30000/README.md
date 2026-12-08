# Keysight EL30000 electronic loads

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: EL33133A, EL34143A, EL34243A.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource. Select channel in the device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `measure_voltage` | V | Measured voltage |
| `measure_current` | A | Measured current |
| `measure_power` | W | Measured input power |
| `input_enabled` |  | Read-only input/output state |

## Limitations

Monitoring only. Configure output/input states, setpoints, coupling, ranges and protection at the instrument. No remote output or input activation, shutdown or setpoint writes. Values are independently sampled; not synchronized. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://www.keysight.com/et/en/assets/9923-02387/programming-guides/EL34243-90007-Programming-Guide.pdf
- https://www.keysight.com/zz/en/products/dc-electronic-loads/benchtop-dc-electronic-loads.html

## Tests

`python -m pytest -q tests`
