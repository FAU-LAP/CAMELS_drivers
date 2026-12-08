# Keysight 34450A digital multimeter

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: 34450A.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `voltage_dc` | V | Voltage dc using instrument defaults |
| `voltage_ac` | V | Voltage ac using instrument defaults |
| `current_dc` | A | Current dc using instrument defaults |
| `current_ac` | A | Current ac using instrument defaults |
| `resistance` | ohm | Resistance using instrument defaults |
| `resistance_4wire` | ohm | Resistance 4wire using instrument defaults |

## Limitations

MEAS queries configure the meter and initiate a measurement using instrument defaults. Select only functions consistent with physical wiring; resistance injects test current. Current and resistance must not be used on incompatible circuits. No advanced trigger, integration-time or range settings. No dual display, digitizing or buffered acquisition. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/kr/ko/assets/9018-04842/service-manuals/9018-04842.pdf
- https://manualzz.com/doc/74368408/keysight-technologies-34450a-programmer-s-reference-manual

## Tests

`python -m pytest -q tests`
