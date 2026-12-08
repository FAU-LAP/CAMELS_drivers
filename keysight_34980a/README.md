# Keysight 34980A switch/measure system

**Experimental v0.1.0; not hardware or CAMELS integration validated.**

Target mainframe/model IDs: 34980A.

Install locally with `python -m pip install -e .` in your CAMELS environment. Choose Local VISA and the appropriate resource. Select channel in the device configuration. Use four-digit slot/channel address (e.g. 1001).

## Channels

| Channel | Unit | Description |
| --- | --- | --- |
| `voltage_dc` | V | DC voltage |
| `voltage_ac` | V | AC voltage |
| `resistance` | ohm | Two-wire resistance |

## Limitations

Only 34921A multiplexer modules, standard analog channels 01–40 in slots 1–8. Internal DMM required. No manual relay switching, other modules, scan-list acquisition or four-wire/current measurements. MEAS commands configure the internal DMM and actuate relays; resistance injects test current. Select only the channel and function appropriate to wiring. Error checking queries and consumes one entry from the SCPI error queue after each operation. Use one controller per instrument. Mock tests do not establish device command acceptance or safe operation. Do not use on sensitive samples before validation.

## References

- https://documentation.help/34980A/MEASure_introduction.htm
- https://documentation.help/34980A/SYSTem_CTYPe_.htm

## Tests

`python -m pytest -q tests`
