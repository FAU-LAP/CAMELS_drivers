# Keysight E4981 capacitance meter

**Experimental development candidate — not CAMELS integration or hardware validated. Do not connect a DUT before review and validation.**

Target model IDs: E4981A

## Scope and usage

Set the safe AC excitation and fixture compensation on the instrument before use. 1 MHz availability depends on installed options. Each scalar acquisition is separate. Comparator is disabled, trigger mode and measurement parameters are changed by the driver. No excitation-level or bias control.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.manualslib.com/manual/1944149/Keysight-E4981a.html?page=221
- https://www.manualslib.com/manual/1944149/Keysight-E4981a.html?page=140
- https://www.manualslib.com/manual/1944149/Keysight-E4981a.html?page=116

No reset on connection. The command layer checks and consumes one SCPI error after each transaction; existing queued errors are surfaced. Tests use synthetic responses and do not establish firmware compatibility.
