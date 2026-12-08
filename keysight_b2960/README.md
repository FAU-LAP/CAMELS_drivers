# Keysight B2960 low-noise source

**Experimental development candidate — not hardware or CAMELS integration validated. Do not use on a connected DUT before review and validation.**

Target model IDs (not verified compatibility): B2961A, B2961B, B2961C, B2962A, B2962B, B2962C

## Scope

Select channel 1 or 2 in CAMELS; one physical channel per device instance. Do not configure multiple instances of the same VISA resource simultaneously.
Explicit sequence: with output OFF, set source_mode (VOLT or CURR), matching source level, opposite compliance, then output=1. Use output=0 at the end; no automatic enable or shutdown is implemented. No pulse/sweep features. Read voltage/current separately. Instrument-specific ranges and safe DUT limits must be set by the operator.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/us/en/assets/9018-01984/programming-guides/9018-01984.pdf
- https://www.manualslib.com/manual/3194416/Keysight-Technologies-B2961b.html

Commands are based on the referenced family guides; newer model firmware compatibility remains unverified. The driver consumes one SCPI error after each transaction; existing queued errors will be surfaced rather than silently cleared. No instrument reset on connection.

**Output safety:** software checks are not a safety interlock. Output state may persist across communication errors, protocol cancellation, or application exit. Plan an explicit output-off end step, and verify physical output state independently. Do not rely on this experimental driver to protect a DUT.
