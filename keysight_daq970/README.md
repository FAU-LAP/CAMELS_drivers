# Keysight DAQ970A / DAQ973A data acquisition

**Experimental development candidate — not CAMELS integration or hardware validated. Do not connect a DUT before review and validation.**

Target model IDs: DAQ970A, DAQ973A

## Scope and usage

Select channel in the CAMELS configuration (101–120, 201–220, 301–320). Only DAQM901A and DAQM902A voltage/resistance multiplexer channels are accepted; AC voltage is restricted to DAQM901A according to the programming guide; current terminals, other modules, scan lists, thermocouples and switching-only operations are deferred. Each read is a separate single-channel MEAS query and may replace the configured scan list. Use only a dedicated DAQ, stop any ongoing scan, and verify wiring and allowable voltage before use. Resistance measurements apply a test current.

## Install / test

```bash
python -m pip install -e .
python -m pytest -q tests
```

## Programming references

- https://www.keysight.com/gb/en/assets/9018-04756/programming-guides/9018-04756.pdf
- https://manualzz.com/doc/71476002/keysight-technologies-daq970a-programming-manual
- https://www.manualslib.com/manual/1716399/Keysight-Technologies-Daq970a.html

No reset on connection. The command layer checks and consumes one SCPI error after each transaction; existing queued errors are surfaced. Tests use synthetic responses and do not establish firmware compatibility.
