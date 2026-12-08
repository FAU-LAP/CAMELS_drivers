# Keysight B1500A semiconductor device analyzer

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: B1500A.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `module_inventory` |  | Raw module inventory from UNT? 0; semicolon-delimited response |

## Limitations

Diagnostics-only scaffold. Uses the B1500 command language and ERR? instead of SYST:ERR?. No SMU sourcing, enabling channels, triggering or measurement data retrieval. The installed-module response is retained raw, not interpreted as certified module capability. Do not count as a measurement-capable driver. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/zz/en/assets/9018-01851/programming-guides/9018-01851.pdf
- https://microsoft.github.io/Qcodes/_modules/qcodes/instrument_drivers/Keysight/keysightb1500/KeysightB1500_base.html

## Tests

`python -m pytest -q tests`
