# Keysight 34420A nanovoltmeter

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: 34420A.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `voltage_dc` | V | Voltage dc using instrument defaults |
| `resistance` | ohm | Resistance using instrument defaults |
| `resistance_4wire` | ohm | Resistance 4wire using instrument defaults |

## Limitations

MEAS queries configure the meter and initiate a measurement using instrument defaults. Select only functions consistent with physical wiring; resistance injects test current. Current and resistance must not be used on incompatible circuits. No advanced trigger, integration-time or range settings. Default voltage input only; no second-input, ratio or temperature measurement. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/us/en/assets/9018-01535/user-manuals/9018-01535.pdf
- https://www.manualslib.com/manual/1449281/Keysight-34420a.html

## Tests

`python -m pytest -q tests`
