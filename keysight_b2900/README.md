# Keysight B2900 precision SMU

**Experimental development candidate — not hardware or CAMELS integration validated. Do not use on a connected DUT before review and validation.**

Target model IDs (not verified compatibility): B2901A, B2901B, B2901C, B2902A, B2902B, B2902C, B2911A, B2911B, B2911C, B2912A, B2912B, B2912C, B2901BL, B2901CL, B2910BL, B2910CL

## Scope

Select channel 1 or 2 in CAMELS; one physical channel per device instance. Do not configure multiple instances of the same VISA resource simultaneously.
Explicit sequence: with output OFF, set source_mode (VOLT or CURR), matching source level, opposite compliance, then output=1. Use output=0 at the end; no automatic enable or shutdown is implemented. No pulse/sweep features. Read voltage/current separately. Instrument-specific ranges and safe DUT limits must be set by the operator.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/us/en/assets/9018-01707/programming-guides/9018-01707.pdf
- https://www.keysight.com/pa/en/assets/9921-01285/programming-guides/B2900B-BL-Series-Precision-Source-Measure-Unit-SCPI-Command-Reference.pdf
- https://www.keysight.com/gb/en/assets/9925-01426/programming-guides/B2900C-CL-Series-Precision-Source-Measure-Unit-SCPI-Command-Reference.pdf

Commands are based on the referenced family guides; newer model firmware compatibility remains unverified. The driver consumes one SCPI error after each transaction; existing queued errors will be surfaced rather than silently cleared. No instrument reset on connection.

**Output safety:** software checks are not a safety interlock. Output state may persist across communication errors, protocol cancellation, or application exit. Plan an explicit output-off end step, and verify physical output state independently. Do not rely on this experimental driver to protect a DUT.
