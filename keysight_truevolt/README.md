# NOMAD-CAMELS Driver for Keysight Truevolt DMMs

**Development candidate, not hardware validated.** Targets 34460A, 34461A,
34465A and 34470A in native SCPI identity mode. The existing Agilent 34401A
package is unchanged.

## Features

Single immediate-trigger readings with autorange and instrument defaults:

| Channel | Unit |
| --- | --- |
| `measure_voltage_DC`, `measure_voltage_AC` | V |
| `measure_current_DC`, `measure_current_AC` | A |
| `measure_resistance`, `measure_resistance_4wire` | ohm |
| `measure_frequency` | Hz |
| `measure_period` | s |
| `measure_capacitance` | F |

`nPLC` sets integration time for DC and resistance only (0.02, 0.2, 1, 10,
100 PLC in the GUI). The core additionally accepts 0.06 PLC on 34465A/70A.
`device_ID` reads identification; `error` reads and removes one queued error.
Measurement transactions check the error queue before and after commands;
invalid/overload readings raise an exception. No reset or calibration is sent.
Each reading reconfigures the instrument, so manual range, filter, trigger,
math and other settings may be overwritten; this version favors deterministic
scalar readings over throughput. Do not share the resource with another controller.

Select **only the measurement channels appropriate to the actual wiring**.
Resistance and capacitance modes source a test signal: use a de-energized DUT
and discharge capacitors before measuring. Do not call all channels via a
whole-device read on an arbitrary wired instrument. Follow instrument ratings
and terminal selection instructions. Current terminal choice is not yet exposed.

## Installation and tests

In a Python environment with NOMAD-CAMELS installed, from the repository root:

```sh
python -m pip install -e ./keysight_truevolt
python -m pytest -q keysight_truevolt/tests
python -m pytest -v tests/test_instruments.py -k keysight_truevolt
```

The first command installs a development copy, not a PyPI release. The second
runs driver-specific tests; CAMELS-dependent tests skip if dependencies are
missing. The last runs the repository's GUI discovery/add-device test; it
requires a Qt-capable environment. In CAMELS, add `keysight_truevolt`, select
Local VISA and the instrument address. Default terminators are LF; use a VISA
backend appropriate to the connection. Set sufficient timeout for long NPLC and
settling (adapter default 20 s; CAMELS connection settings may override it).
Set the instrument's SCPI identity to its actual Truevolt model, not an emulated
legacy model, before connecting.

## Hardware validation checklist

- Verify native `*IDN?` and check for no queued errors.
- Connect a known safe DC voltage source to the voltage terminals; compare
  readings against the front panel and check NPLC settings 0.02 and 1.
- Test each other measurement mode separately with appropriate wiring and a
  known reference; check `SYST:ERR?` after each mode and record model, firmware,
  transport, measured values and errors.
- Confirm GUI add-device, protocol execution, data units and saved configuration.
- Verify long integration times, timeout, overload behavior and reconnects.

Not included: temperature, diode, continuity, manual ranges, current terminal
selection, autozero configuration, buffered acquisition, external triggering,
digitizing, option-specific integration times, and legacy ID emulation.

## References

- [Keysight Truevolt documentation](https://www.keysight.com/find/truevolt-doc)
- [Operating and Service Guide, SCPI programming reference (HTML mirror)](https://manualzz.com/doc/2986015/keysight-truevolt-series-34460a--34461a--34465a--34470a-d...)
- [NOMAD-CAMELS](https://github.com/FAU-LAP/NOMAD-CAMELS)

Design follows the existing repository's `agilent_34401a` driver conventions.
