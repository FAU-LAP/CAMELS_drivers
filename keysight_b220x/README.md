# Keysight B2200A / B2201A low-leakage switch matrices

**Experimental v0.1.0; no hardware or CAMELS integration validation.**

Target model IDs: B2200A, B2201A.

Install with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA. Set the local crosspoint in device configuration.

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `relay_closed` |  | Read relay state (normal configuration, selected crosspoint) |

## Limitations

Readback only. Normal configuration mode, manually configured cards. Crosspoint address is card/input/output (e.g. 10101). No open/close, bias, ground or coupling changes. No installed-card detection; the instrument must reject missing cards. Error checking consumes one error entry after each query; use one controller per instrument. Mock tests do not establish device command acceptance.

## References

- https://www.keysight.com/zz/en/assets/9018-01853/user-manuals/9018-01853.pdf
- https://www.manualslib.com/manual/2834640/Keysight-Technologies-B2200.html

## Tests

`python -m pytest -q tests`
