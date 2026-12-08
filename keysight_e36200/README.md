# Keysight E36200 autoranging power supplies

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: E36231A, E36232A, E36233A, E36234A.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource. Select channel in the device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `measure_voltage` | V | Measured voltage |
| `measure_current` | A | Measured current |
| `voltage_setpoint` | V | Read-only voltage setpoint |
| `current_setpoint` | A | Read-only current setpoint |
| `output_enabled` |  | Read-only input/output state |

## Limitations

Monitoring only. Configure output/input states, setpoints, coupling, ranges and protection at the instrument. No remote output or input activation, shutdown or setpoint writes. Values are independently sampled; not synchronized. Configure single/dual/series/parallel operation manually; only independent-channel use is targeted. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://www.keysight.com/ga/en/assets/9018-04839/programming-guides/9018-04839.pdf
- https://www.keysight.com/zz/en/product/E36231A/200w-autoranging-power-supply-30v-20a.html

## Tests

`python -m pytest -q tests`
