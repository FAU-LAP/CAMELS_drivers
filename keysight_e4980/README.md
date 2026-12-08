# Keysight E4980 precision LCR meter

**Experimental development candidate — not hardware or CAMELS integration validated. Do not use on a connected DUT before review and validation.**

Target model IDs (not verified compatibility): E4980A, E4980AL

## Scope

DC bias must be off. Select a safe AC test voltage before measurement; each scalar reading triggers a separate acquisition, so paired values are not simultaneous. Advanced calibration, bias, list sweep and optional ranges are not implemented.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/de/de/assets/9018-05655/user-manuals/9018-05655.pdf
- https://www.manualzz.com/doc/21289762/keysight-e4980a--l-precision-lcr-meter-user%E2%80%99s-guide

Commands are based on the referenced family guides; newer model firmware compatibility remains unverified. The driver consumes one SCPI error after each transaction; existing queued errors will be surfaced rather than silently cleared. No instrument reset on connection.
