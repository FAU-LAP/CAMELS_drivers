# Keysight B2980 electrometer / picoammeter

**Experimental development candidate — not hardware or CAMELS integration validated. Do not use on a connected DUT before review and validation.**

Target model IDs (not verified compatibility): B2981A, B2981B, B2981C, B2983A, B2983B, B2983C, B2985A, B2985B, B2985C, B2987A, B2987B, B2987C

## Scope

Enable measurement input explicitly for current/charge. Charge and voltage are restricted to B2985/B2987. Resistance and built-in high-voltage source control are intentionally omitted. Disable any pre-existing source output manually.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/us/en/assets/9018-04128/programming-guides/9018-04128.pdf
- https://www.keysight.com/us/en/assets/9921-01475/programming-guides/B2980B-Femto-Picoammeter-and-Electrometer-High-Resistance-Meter-SCPI-Command-Reference.pdf
- https://www.keysight.com/se/en/assets/9925-01437/programming-guides/B2980C-Series-Femto-Picoammeter-Electrometer-High-Resistance-Meter-Programming-Guide.pdf

Commands are based on the referenced family guides; newer model firmware compatibility remains unverified. The driver consumes one SCPI error after each transaction; existing queued errors will be surfaced rather than silently cleared. No instrument reset on connection.
