# Keysight N6700 modular power systems

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: N6700A, N6700B, N6700C, N6701A, N6701C, N6702A, N6702C.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource. Select channel in the device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `measure_voltage` | V | Measured voltage |
| `measure_current` | A | Measured current |
| `voltage_setpoint` | V | Read-only voltage setpoint |
| `current_setpoint` | A | Read-only current setpoint |
| `output_enabled` |  | Read-only input/output state |
| `module_ID` |  | Installed power module identifier |

## Limitations

Monitoring only. Configure output/input states, setpoints, coupling, ranges and protection at the instrument. No remote output or input activation, shutdown or setpoint writes. Values are independently sampled; not synchronized. Module identity is checked before each selected-channel query; no module-specific capability certification. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://www.manualslib.com/manual/2722729/Keysight-Technologies-N6700c-Series.html?page=129
- https://www.manualslib.com/manual/2722729/Keysight-Technologies-N6700c-Series.html?page=157

## Tests

`python -m pytest -q tests`
